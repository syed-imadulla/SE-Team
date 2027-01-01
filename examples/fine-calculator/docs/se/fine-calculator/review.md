# Code review: fine calculator (base fe291b8, uncommitted)

## Verdict: PASS

No blockers, majors or wrong results found. The test run was my own: 37 tests, OK.

## Findings

### Minor
1. `tests/test_fines.py`, `test_AC_7_1_imports_with_standard_library_only`: running the suite with the documented command writes `__pycache__/fines.cpython-314.pyc` into the repository root, even with `PYTHONDONTWRITEBYTECODE=1`. The child runs with `-I`, which ignores `PYTHON*` variables, and unlike AC-6.1 it does not pass `-B`. The repository has no `.gitignore`, so `git add -A` would pick up the file.
   Fix: add `"-B"` to that `run_python` call (a locked test, so this goes through whoever owns the lock), or add a `.gitignore` containing `__pycache__/`.

### Nit
1. `tests/test_fines.py:15-16`: the comment explains the per-call import by "while fines.py does not exist", which is no longer true now that it does.

## Requirements
| ID | Result |
|---|---|
| R1, R2 | Met. Days 0 to 4999 match an independent running-total oracle in value and type, for both member types. `10**400` returns `100` and `50.0`. |
| R3 | Met (AC-3.1). |
| R4, R5 | Met (criteria tests pass; code read). `-10**5000` still raises `ValueError`, though the message is Python's digit-limit error rather than the intended one. A2 leaves messages free. |
| R6, R7 | Met (AC-6.1 and AC-7.1 pass). |

## Tests
- `tests/test_fines.py` matches the SHA-256 recorded in `test-lock.json`.
- The 0-to-40 sweeps for R1 and R2 are the most useful tests. They catch a moved rate boundary, a changed cap, and floor or rounded staff halving.
- AC-5.7 catches changing the member-type tuple to a set (`TypeError` instead of `ValueError`).
- Nine in-memory mutants of `fines.py` were all detected: rate boundary, cap, negative check, bool check, `//`, `round`, extra member type, set, and case or space folding. This run covered the five in-process test classes, not the two subprocess tests.
- Expected values are not special-cased in `fines.py`.

## Design and maintainability
The code is small, uses named constants, and has accurate docstring and comments. The README examples (`19`, `9.5`) are correct. I saw no debug code or unrelated edits.

## Run
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests`: `Ran 37 tests`, `OK`.
- An inline `python3 -B` script for the oracle sweep, large inputs and mutants.
- My test run created `__pycache__/` (finding 1). I removed it afterwards.

## Not checked
- No linter or type checker was run.
- Python versions other than the one installed.
- The `test_lock_digest` value in `status.json`: I do not know how it is computed.
