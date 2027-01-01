#!/usr/bin/env python3
"""Check that every acceptance criterion in requirements.md is named in a test file.

  trace.py <docs/se/slug>     exit 0 when all are covered, exit 1 otherwise

Criteria look like AC-1.2. Tests may write AC-1.2 or AC_1_2. A criterion line containing
[manual] is listed separately, because a person has to check it.
This proves that a test mentions the criterion, not that the test is good.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import find_test_files, project_root  # noqa: E402

AC = re.compile(r"AC[-_](\d+)[._](\d+)(?!\d)", re.IGNORECASE)


def ids(text):
    return {(int(a), int(b)) for a, b in AC.findall(text)}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(os.path.join(sys.argv[1], "requirements.md"), encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    wanted = set().union(*(ids(line) for line in lines)) if lines else set()
    manual = set().union(*(ids(line) for line in lines if "[manual]" in line.lower())) if lines else set()
    if not wanted:
        sys.exit("FAIL: no acceptance criteria (AC-1.1 style) found in requirements.md")
    root, seen = project_root(os.getcwd()), {}
    for rel in find_test_files(root):
        with open(os.path.join(root, rel), encoding="utf-8", errors="ignore") as handle:
            for key in ids(handle.read()):
                seen.setdefault(key, []).append(rel)
    missing = []
    for key in sorted(wanted):
        name = "AC-%d.%d" % key
        if key in seen:
            print(f"{name}  {', '.join(seen[key])}")
        elif key in manual:
            print(f"{name}  MANUAL CHECK")
        else:
            print(f"{name}  MISSING")
            missing.append(name)
    unknown = sorted(seen.keys() - wanted)
    if unknown:
        print("Note: tests name criteria not in this file: " + ", ".join("AC-%d.%d" % k for k in unknown))
    if missing:
        sys.exit("FAIL: no test for " + ", ".join(missing))
    print("OK: every criterion has a test or a manual check.")


if __name__ == "__main__":
    main()
