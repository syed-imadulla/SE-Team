# QA report: fine calculator 1.0 (commit 3acc729)

## Verdict: PASS
No blocker or major defect. Two minor documentation gaps for the receiving developer.

## Environment
Linux, Python 3.14.4. Fresh `git clone` of commit 3acc729 in a scratch folder.

## Scenarios
| Story | Steps | Result |
|---|---|---|
| Happy | From the clone root, run the README test command and both examples | 37 tests OK; `19` and `9.5` (examples run from a script with the clone on `sys.path`) |
| Mistake | Pass raw data: a date difference for an early return, a form string, a role `"Staff\n"`; then clamp, convert or normalise | `ValueError` naming the bad value; corrected calls return `0`, `19`, `9.5` |
| Failure | Import from a directory outside the clone | `ModuleNotFoundError` (defect 1) |
| Break | The function keeps no state: rerun the script in a new process; also 4000 calls on 16 threads | Same results (apart from an object address); threaded results match sequential ones |

Also: `python3 -B -m unittest discover -s <clone>/tests` run from outside the clone passes 37 tests.

## Defects (minor)
**1. README does not say how to use the module from your own project** (R3, D7 promise import only from the repository root).
- Steps: clone; from another directory run `python3 -B -c 'from fines import fine'`.
- Actual: `ModuleNotFoundError: No module named 'fines'`. Reproduced twice.
- The tracked files include no packaging file. Suggestion: one README line, such as "copy `fines.py` into your project".

**2. README leaves out facts a caller needs** (R1, R2, R4; D5, D6).
- It does not mention the caps (Rs 100 student, Rs 50 staff), that `days_late` must be a non-negative `int`, or that students get `int` and staff get `float`.
- Effects seen, each in two runs: returning early gives `(returned - due).days == -2` and a `ValueError`, so the caller must use `max(0, ...)`. `Decimal(0) + fine(8, "staff")` raises `TypeError`, while the student result adds without error. A caller keeping money in `Decimal` would see this only on staff fines.
- This behaviour meets the requirements; only the documentation is short.

## Notes, not defects
- An integer-like object that is not an `int` subclass is rejected. This matches the requirements' definition of integer. NumPy or pandas integers may be affected (not run); convert with `int()`.
- `git tag` lists no tag, and the files read show no version number. Consider marking 3acc729 as 1.0 when handing it over.

## Measurements
No load test: R6 is covered by the existing suite and review.

## Not tested
- Other Python versions. The README states no minimum.
- Installation with `pip` (there is no packaging file), other operating systems, NumPy or pandas.
- Accessibility and small screens: there is no user interface.
- No automated journey was added: the brief limited writing to this report.
