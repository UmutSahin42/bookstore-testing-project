"""Run the requested mutant catalogue against its pytest suites."""

import argparse
from collections import Counter
import csv
from html import escape
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from time import perf_counter
import xml.etree.ElementTree as ET

from mutants import MUTANTS, ROUND_TWO_MUTANTS


PROJECT_ROOT = Path(__file__).resolve().parent.parent
STARTER = ("tests/test_starter.py",)
EXPANDED_R1 = STARTER + (
    "tests/test_pricing_discount.py",
    "tests/test_pricing_shipping.py",
    "tests/test_pricing_total.py",
    "tests/test_orders_place.py",
    "tests/test_orders_lifecycle.py",
)
SUITES_BY_ROUND = {
    1: {"starter": STARTER, "expanded": EXPANDED_R1},
    2: {"starter": STARTER, "expanded_r1": EXPANDED_R1, "expanded_r2": ("tests",)},
}
OUTCOMES = ("killed", "survived", "equivalent", "invalid", "timeout")
CSV_FIELDS = (
    "id", "file", "line", "operator", "original", "mutant", "suite",
    "outcome", "exit_code", "duration_s", "killing_tests",
)
IGNORED_PATHS = shutil.ignore_patterns(
    ".git", ".venv", ".project-memory", "__pycache__", ".pytest_cache",
    ".hypothesis", "mutants",
)


def copy_project(destination):
    return shutil.copytree(PROJECT_ROOT, destination, ignore=IGNORED_PATHS)


def apply_mutant(project, mutant):
    path = project / mutant["file"]
    with path.open(encoding="utf-8", newline="") as source:
        lines = source.readlines()

    index = mutant["line"] - 1
    original = mutant["original"]
    if index >= len(lines) or lines[index].count(original) != 1:
        return False

    lines[index] = lines[index].replace(original, mutant["mutant"], 1)
    with path.open("w", encoding="utf-8", newline="") as source:
        source.writelines(lines)
    return True


def read_killing_tests(report):
    cases = ET.parse(report).iter("testcase")
    return sorted({
        "::".join(filter(None, (case.get("classname"), case.attrib["name"])))
        for case in cases
        if case.find("failure") is not None or case.find("error") is not None
    })


def run_suite(project, suite, paths):
    report = project / f"{suite}.xml"
    report.unlink(missing_ok=True)
    command = [
        sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
        "-p", "no:randomly", *paths, f"--junitxml={report}",
    ]
    started = perf_counter()
    killing_tests = []
    try:
        result = subprocess.run(
            command, cwd=project, timeout=60, capture_output=True,
            text=True, errors="replace",
        )
    except subprocess.TimeoutExpired:
        return "timeout", None, perf_counter() - started, killing_tests, "Timed out at 60 s"

    duration = perf_counter() - started
    outcome = {0: "survived", 1: "killed"}.get(result.returncode, "invalid")
    if outcome == "killed":
        killing_tests = read_killing_tests(report)
    return outcome, result.returncode, duration, killing_tests, result.stdout + result.stderr


def verify_baseline(suites):
    with tempfile.TemporaryDirectory(prefix="bookstore-baseline-") as directory:
        project = copy_project(Path(directory) / "project")
        for suite, paths in suites.items():
            outcome, exit_code, _, _, output = run_suite(project, suite, paths)
            print(f"Baseline ({suite})\n{output.rstrip()}", flush=True)
            if outcome != "survived":
                raise RuntimeError(f"{suite} baseline is not green (exit code {exit_code})")


def evaluate_mutant(mutant, suites):
    with tempfile.TemporaryDirectory(prefix=f"bookstore-{mutant['id']}-") as directory:
        project = copy_project(Path(directory) / "project")
        try:
            applied = apply_mutant(project, mutant)
        except FileNotFoundError:
            applied = False

        if not applied:
            print(f"{mutant['id']}: expected one match at {mutant['file']}:{mutant['line']}")
        for suite, paths in suites.items():
            outcome, exit_code, duration, tests, output = (
                run_suite(project, suite, paths) if applied else ("invalid", None, None, [], "")
            )
            print(f"{mutant['id']} {suite}: {outcome}", flush=True)
            if outcome in ("invalid", "timeout") and output:
                print(output.rstrip(), flush=True)
            yield {
                **mutant,
                "suite": suite,
                "outcome": outcome,
                "exit_code": exit_code,
                "duration_s": None if duration is None else f"{duration:.3f}",
                "killing_tests": ";".join(tests),
            }


def markdown_code(value):
    return f"<code>{escape(value).replace('|', '&#124;')}</code>"


def write_results(rows, round_number, mutants, suites):
    output = PROJECT_ROOT / "mutation"
    csv_path = output / f"results_round{round_number}.csv"
    md_path = output / f"results_round{round_number}.md"
    with csv_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    results = {(row["id"], row["suite"]): row for row in rows}
    columns = ["ID", "File:line", "Original → mutant", "Operator"]
    for suite in suites:
        columns.extend((f"{suite.capitalize()} outcome", f"{suite.capitalize()} killing tests"))
    lines = [
        f"# Mutation results — round {round_number}",
        "",
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join(["---"] * len(columns)) + " |",
    ]
    for mutant in mutants:
        cells = [
            mutant["id"],
            markdown_code(f"{mutant['file']}:{mutant['line']}"),
            f"{markdown_code(mutant['original'])} → {markdown_code(mutant['mutant'])}",
            mutant["operator"],
        ]
        for suite in suites:
            result = results[mutant["id"], suite]
            tests = "; ".join(
                markdown_code(test) for test in result["killing_tests"].split(";") if test
            )
            cells.extend([result["outcome"], tests or "—"])
        lines.append("| " + " | ".join(cells) + " |")

    for suite in suites:
        counts = Counter(row["outcome"] for row in rows if row["suite"] == suite)
        denominator = counts["killed"] + counts["survived"]
        score = f"{100 * counts['killed'] / denominator:.1f}%" if denominator else "N/A"
        lines.extend(["", f"## {suite.capitalize()} suite", ""])
        lines.extend(f"- {outcome.capitalize()}: {counts[outcome]}" for outcome in OUTCOMES)
        lines.append(f"- Mutation score: {score}")

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote mutation/{csv_path.name} and mutation/{md_path.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--round", type=int, choices=SUITES_BY_ROUND, required=True)
    round_number = parser.parse_args().round
    suites = SUITES_BY_ROUND[round_number]
    mutants = MUTANTS if round_number == 1 else MUTANTS + ROUND_TWO_MUTANTS
    try:
        verify_baseline(suites)
        rows = [row for mutant in mutants for row in evaluate_mutant(mutant, suites)]
        write_results(rows, round_number, mutants, suites)
    except (OSError, RuntimeError, ET.ParseError) as error:
        parser.exit(1, f"Mutation experiment aborted: {error}\n")


if __name__ == "__main__":
    main()
