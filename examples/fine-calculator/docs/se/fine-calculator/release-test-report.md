# Release test: fine calculator 1.0

## 1. Recommendation: GO WITH CONDITIONS

All seven requirements are met at commit 3acc729. Before sending, the untried handover steps must be run and the missing licence settled.

Conditions (neither is a requirement):

1. On the archive you will send, run `gzip -dc fine-calculator-1.0.tar.gz | git get-tar-commit-id`, extract it, and run both `python3` checks from the extracted folder. Do not send it if any step fails or differs.
2. Settle the licence: the college has no stated permission to use or change the code (`release.md`, "Missing for a handover").

## 2. Version tested

Commit `3acc72949c5db743d71f5f383609105968f51899`, in a fresh `git clone --no-local`. Python 3.14.4, Git 2.53.0, Linux.

## 3. Requirements

Expected values were worked out from `requirements.md`, independently of the project's tests.

| ID | Check | Evidence | Result |
|---|---|---|---|
| R1 (AC-1.1 to 1.8) | Boundaries, and every day 0 to 2000 against a day-by-day sum | 0, 2, 14, 19, 99, 100, 100, all `int`; 0 mismatches | MET |
| R2 (AC-2.1 to 2.8) | Same, halved | 0.0, 1.0, 7.0, 9.5, 49.5, 50.0, 50.0, all `float`; 0 mismatches | MET |
| R3 (AC-3.1) | Keyword call and signature | 19 and 9.5; `(days_late, member_type)` | MET |
| R4 (AC-4.1 to 4.8) | -1, -10**12, 2.5, 3.0, -0.0, nan, inf, True, False, "3", None, [], 3j, for both types | All `ValueError` | MET |
| R5 (AC-5.1 to 5.7) | Unknown name, case, spaces, newline, empty, None, [], {}, 1, bytes, at 3 and 0 days | All `ValueError` | MET |
| R6 (AC-6.1) | `perf_counter` at 10**12 and 10**100 days | About 2 microseconds or less; target under 1 s | MET |
| R7 (AC-7.1) | `python3 -B -I -S -c` import and call | Succeeded | MET |

**README:** the test command (with `-B` added) gave `Ran 37 tests`, `OK`, with none skipped. Both examples gave 19 and 9.5. It does not say how to use `fines.py` from another project, or state the caps or input rules; the runbook in `release.md` covers these, so send it.

## 4. Scenario

A returns desk computed days from dates for an early return, an on-time return, and 8-day and 31-day returns by students and staff. The early return (-2 days) was refused, and gave 0 after clamping with `max(0, days)`. Form text `"8"` and `"Staff"` were refused, and worked after conversion. Total 178.5, as expected.

## Handover steps in `release.md`

| Step | Result |
|---|---|
| `git archive` (run with `git -C` on the clone) | Ran; SHA-256 `412f31bb...d0b0`, the same as the rehearsed value |
| Write the `.sha256` file | The combined command was refused by permissions; I wrote the file with the same hash and name by hand, so the sender's redirect is **not run** |
| `sha256sum -c` | `fine-calculator-1.0.tar.gz: OK` |
| Read the commit ID from the archive | **Not run** (refused by permissions) |
| Extract | **Not run** (refused by permissions) |
| Both checks from the extracted copy | **Not run**; both passed in the clean clone (37 OK; `19 9.5 100`) |
| Rollback | **Not run**; there is no receiving program here |

## 5. Readiness

| Item | Status |
|---|---|
| Version and change notes | No tag, `__version__` or changelog; "1.0" is only in the archive name and `release.md` |
| Upgrade | Not applicable because this is the first version |
| Backup and restore | Not applicable because the function stores no data |
| Rollback | Written (remove the import and file), not tried |
| Who notices a failure | The receiving developer, by spot-checking fines; no maintainer is named |

The QA, security and code review reports list no blocking finding.

## 6. Known problems, for the sender and the receiving developer to accept

- No licence, named contact or declared Python versions; only 3.14.4 was tested.
- The archive holds all of `docs/se/`, including `test-plan.md` and `test-lock.json`, which the list in `release.md` leaves out. Check these may be shared.
- The security report (two low findings, and advice to the caller) is not in the archive. Its main advice: take `member_type` and `days_late` from library records, not from the borrower, and do not show raw `ValueError` text to users.
- Staff fines are `float` and student fines `int`. Code that keeps money in `Decimal` must convert staff fines (reported by QA, not rerun here).

## 7. Your own acceptance test

1. Follow the "Verify" steps in `release.md` on the two files you received. Stop if anything differs.
2. In the extracted folder, try a few returns you have worked out by hand: a student 8 days late should pay Rs 19, staff Rs 9.50, and nobody more than Rs 100 (students) or Rs 50 (staff).
3. Try an early return and a misspelt member type. Both should be rejected with an error.
4. Confirm with the library that these rates and caps are the current rules.
