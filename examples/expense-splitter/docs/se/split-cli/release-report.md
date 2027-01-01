# Release report: split-cli

## 1. Recommendation: GO
Every must-have criterion (R1-R11) passed my own black-box checks, and the suite is green on this commit.
I found no blocker, critical or high problem; the items in section 6 are limits for you to accept.

## 2. Version tested
Commit `5ba5ac97450d376b0eb5a433b37e49461f7ea9d9` (tree `4fa286b865acf91949faff8d120ba6bf9f6be91d`), fresh clone,
Python 3.14.4, Linux.

## 3. Requirements
| Requirement | Check and evidence | Result |
|---|---|---|
| R1: AC-1.1, 1.2 | 7 bad command lines exit 2 with usage; `--help` names all three commands | MET |
| AC-1.3 | SIGINT at 0.1, 0.3, 0.6 s into `add`, `list`, `settle` on 300,000 entries: exit 130, no traceback, file unchanged | MET |
| AC-1.4 | 3 rejections with stderr closed: stdout empty | MET |
| R2: AC-2.1-2.6 | Exact file content and stdout compared; numbering, new names, `--file`, missing directory | MET |
| R3: AC-3.1-3.5 | All listed values plus trailing space, newline and 5000 digits; exact paise; rejects leave file unchanged | MET |
| R4: AC-4.1-4.7 | Case, spacing, Unicode form, 30/31 length, comma, escape, `-x`, duplicate sharer | MET |
| R5: AC-5.1-5.4 | Exact shares; 120 random cases with 1-20 sharers | MET |
| R6: AC-6.1, 6.2 | Exact output; missing and empty ledger create nothing | MET |
| R7: AC-7.1, 7.4, 7.5 | Exact output; 3 nothing-to-settle cases; 8 hash seeds give identical bytes | MET |
| AC-7.2, 7.3 | 150 cases k<=7 and 60 cases k=8-12 match my own minimum search; 85 more with k up to 20 clear all balances, at most k-1 payments, direction and order right | MET |
| R8: AC-8.1-8.5 | 31 kinds of bad file x 3 commands: exit 1, one `error:` line naming the file, unchanged; directory, mode 000, `--file ""`; `expense 2` named | MET |
| R9: AC-9.1 | Real file-size limit (3 sizes) and injected ENOSPC at open, fdopen, fsync, fchmod, replace: exit 1, unchanged, no temp file | MET |
| AC-9.2 | SIGKILL at those 5 steps and 60 random times: always complete old or new | MET |
| AC-9.3-9.8 | Mode 0640 kept; symlink kept; S1 paths refused; temp file 0600 under umask 0; `/dev/full` and broken pipe exit 0 with one entry saved; 0400 file refused | MET |
| Common rules, S3 | Arguments checked before the file; planted `split_cli/` and `json.py` not run with `-P` | MET |
| R10: AC-10.1 | AST scan of imports: all standard library, none network; no dynamic import, `eval` or `exec` | MET |
| R11: AC-11.1 | 1000 expenses, 12 open balances, 20 runs per command, two ledger shapes | MET |

**Regression:** `python3 -m unittest discover -s tests` ran 57 tests, OK, no skips. Test file hashes match `test-lock.json`.

## 4. Scenario and measurements
Followed the runbook from a fresh HOME: clone, six expenses by five flatmates with mixed-case names, `list`, `settle`.
A deliberate typo (`Asah`) showed under `New names:`; I fixed it by hand edit and `settle` was then right
(Ben 2034.66 and Chitra 3150.17 to Asha; Dev 2949.99 to Asha and 100.00 to Esha). The README example output matches.

| Target: 19 of 20 runs <= 1.0 s | add | list | settle |
|---|---|---|---|
| 19th fastest of 20, worse of two ledgers | 0.097 s | 0.094 s | 0.102 s |

## 5. Readiness
| Item | State |
|---|---|
| Version number, change notes | **None.** No version string, tag or changelog; identify the release by commit |
| Install and start | README and runbook work. README assumes you already have the folder; cloning is only in the runbook. No remote; `master` holds only the start commit, so the branch must be named |
| Upgrade from previous version | Not applicable: first release. Same data format as `4124464` |
| Backup and restore | Rehearsed: backup, damage file (exit 1, unchanged), restore, byte-identical. Restore with the live file missing: skip the runbook's "before-restore" copy, which fails |
| Rollback | Rehearsed: switch to `4124464`, read and add, switch back; entry kept. It brings back D1-D5 as the runbook says |
| Off-disk backup copy | Not rehearsed: no second disk in this test |
| Who notices failure | The person typing the command; there is no monitoring |
| Earlier findings | D1-D5, S1-S3 and the `--file ""` finding are closed (AC rows above) |
| Process records | `status.json` still says phase `requirements`, all gates `pending` |

## 6. Known problems (you, the user, accept these)
None breaks a requirement.
- Names containing a zero-width joiner (some Indic spellings, e.g. क्‍ष) are refused, as R4 requires.
- Invisible characters are accepted: `Ben` plus U+FE0F, or U+3164 alone, becomes a separate person who looks like `Ben` or blank.
- A name containing ` pays ` (e.g. `A pays B`) makes `settle` lines confusing.
- A file with a BOM, a huge number or very deep nesting is refused, but the message shows Python internals.
- `--help` into a full disk exits 120 with a Python warning.
- By design: no edit, delete or repayment command; two simultaneous `add`s can lose one; no protection against power loss; owner and ACLs are not kept on save.
- The security review's "proposed accept" risks (very large file, symlink following, forged entries by anyone who can write the file, lost ownership) are still awaiting your acceptance.

**Unproven:** power loss; non-Linux systems; Python other than 3.14.4; Ctrl-C during the first moments of start-up
(the code review says it may still print a traceback); minimum payments for every possible ledger (sampled only).

## 7. Your own acceptance test
Run these in the project folder. `trial.json` is a scratch file; delete it afterwards.
1. `python3 -m split_cli --file trial.json add Asha 100 Asha Ben Chitra`. Asha's share is 33.34, the others 33.33.
2. `python3 -m split_cli --file trial.json add ben 30 asha Dev`. Only Dev is listed as a new name.
3. `python3 -m split_cli --file trial.json list`. Both expenses appear.
4. `python3 -m split_cli --file trial.json settle`. Check the payments against your own arithmetic.
5. `python3 -m split_cli --file trial.json add Asha 1,000 Ben`. It is refused, and `list` is unchanged.
6. Copy `trial.json`, delete its last character, run `list` (it should refuse), then copy the backup back.
