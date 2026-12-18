"""Print a Markdown test and coverage summary for the GitHub Actions job page.

Usage (from the project root, after pytest wrote junit.xml and coverage.xml):
    python tools/ci_summary.py >> "$GITHUB_STEP_SUMMARY"

Statement and branch coverage are reported separately, computed from the
counts in coverage.xml (lines-covered/lines-valid, branches-covered/branches-valid).
"""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def pct(covered, total):
    return f"{100 * covered / total:.1f} %" if total else "n/a"


def main():
    print(f"## Bookstore tests – Python {sys.version.split()[0]}")
    junit = Path("junit.xml")
    if junit.exists():
        root = ET.parse(junit).getroot()
        suite = root if root.tag == "testsuite" else root.find("testsuite")
        tests, failures, errors, skipped = (int(suite.get(k, 0)) for k in ("tests", "failures", "errors", "skipped"))
        passed = tests - failures - errors - skipped
        print()
        print("| Tests | Passed | Failed | Errors | Skipped | Time (s) |")
        print("|---:|---:|---:|---:|---:|---:|")
        print(f"| {tests} | {passed} | {failures} | {errors} | {skipped} | {float(suite.get('time', 0)):.2f} |")
        failed = [f"{c.get('classname')}::{c.get('name')}" for c in suite.iter("testcase")
                  if c.find("failure") is not None or c.find("error") is not None]
        if failed:
            print("\n**Failing tests**\n")
            for name in failed:
                print(f"- `{name}`")
    else:
        print("\njunit.xml not found (pytest did not finish).")
    cov = Path("coverage.xml")
    if cov.exists():
        r = ET.parse(cov).getroot()
        lv, lc, bv, bc = (int(r.get(k)) for k in ("lines-valid", "lines-covered", "branches-valid", "branches-covered"))
        print()
        print("| Statement coverage | Branch coverage |")
        print("|---:|---:|")
        print(f"| {lc}/{lv} = {pct(lc, lv)} | {bc}/{bv} = {pct(bc, bv)} |")
    else:
        print("\ncoverage.xml not found.")


if __name__ == "__main__":
    main()
