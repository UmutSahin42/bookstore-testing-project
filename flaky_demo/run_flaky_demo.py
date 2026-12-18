"""Run isolated flaky demo processes and record their actual outcomes."""

from collections import Counter
import csv
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent.parent
DEMO_FILES = (
    ("demo_shared_state_before.py", True, True),
    ("demo_shared_state_after.py", True, False),
    ("demo_random_before.py", False, True),
    ("demo_random_after.py", False, False),
)
FIELDS = ("file", "run", "seed", "outcome", "failing_test")


def run_once(filename, run, randomized_order, report):
    seed = run if randomized_order else None
    plugin_args = (
        ["-p", "randomly", f"--randomly-seed={seed}"]
        if randomized_order else ["-p", "no:randomly"]
    )
    report.unlink(missing_ok=True)
    result = subprocess.run(
        [
            sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
            *plugin_args, str(Path("flaky_demo") / filename), f"--junitxml={report}",
        ],
        cwd=ROOT, capture_output=True, text=True, timeout=60,
    )
    if result.returncode not in (0, 1):
        raise RuntimeError(f"{filename} exited {result.returncode}\n{result.stdout}{result.stderr}")
    failures = [
        f"{case.attrib['classname']}::{case.attrib['name']}"
        for case in ET.parse(report).iter("testcase")
        if case.find("failure") is not None or case.find("error") is not None
    ]
    return {
        "file": filename, "run": run, "seed": seed,
        "outcome": "pass" if result.returncode == 0 else "fail",
        "failing_test": "; ".join(failures),
    }


def write_evidence(results):
    output = ROOT / "evidence" / "07_flaky"
    output.mkdir(parents=True, exist_ok=True)
    with (output / "runs.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(row for rows in results.values() for row in rows)
    lines = ["# Flaky-test demo runs", "", "| File | Pass | Fail |", "| --- | ---: | ---: |"]
    for filename, rows in results.items():
        counts = Counter(row["outcome"] for row in rows)
        lines.append(f"| `{filename}` | {counts['pass']} | {counts['fail']} |")
    for filename, rows in results.items():
        lines.extend([
            "", f"## `{filename}`", "", "| Run | Order seed | Outcome | Failing test |",
            "| ---: | --- | --- | --- |",
        ])
        for row in rows:
            seed = row["seed"] if row["seed"] is not None else "—"
            failing = f"`{row['failing_test']}`" if row["failing_test"] else "—"
            lines.append(f"| {row['run']} | {seed} | {row['outcome']} | {failing} |")
    (output / "runs.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    results = {}
    with tempfile.TemporaryDirectory(prefix="bookstore-flaky-") as directory:
        report = Path(directory) / "report.xml"
        for filename, randomized_order, before_repair in DEMO_FILES:
            rows = [run_once(filename, run, randomized_order, report) for run in range(1, 11)]
            if before_repair and not randomized_order:
                while len({row["outcome"] for row in rows}) == 1 and len(rows) < 50:
                    rows.append(run_once(filename, len(rows) + 1, randomized_order, report))
            results[filename] = rows

    write_evidence(results)
    for filename, _, before_repair in DEMO_FILES:
        outcomes = {row["outcome"] for row in results[filename]}
        expected = {"pass", "fail"} if before_repair else {"pass"}
        if outcomes != expected:
            raise SystemExit(f"{filename}: observed {sorted(outcomes)}, expected {sorted(expected)}")
    print("Wrote evidence/07_flaky/runs.csv and runs.md")


if __name__ == "__main__":
    main()
