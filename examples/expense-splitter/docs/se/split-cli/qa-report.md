# QA report: split-cli at 4124464

**Verdict: PASS.** All scenarios ran; no blocker or major defect. Five minor or trivial findings are open.
The existing unit suite was not run by QA (the command needed approval).

## Environment
Linux, 12 CPUs, Python 3.14.4. Real CLI in subprocesses (`python3 -P -m split_cli`), `PYTHONPATH` set to the project,
temporary data directories. Harness (`h.py`, `s.py`, `l.py`, `r.py`) is in
`<temp>/qa/`, which is temporary. No tests were added to the project.

## Scenarios
| Story | Result |
|---|---|
| Happy: three flatmates add, list, settle; record each repayment as `add DEBTOR AMT CREDITOR`; settle | Pass: ends `Nothing to settle.` |
| Mistake: unquoted `Mary Ann`, `1,200`, `Ben,`, `Ben ben`, then corrected input; typo `Bne` | Pass: rejected with clear errors; typo shown in `New names:` |
| Hand edit: BOM, float amount, untrimmed name, trailing comma, huge integer, deep nesting | Pass on exit 1; messages weak (D2) |
| Failure: real file-size limit during save; read-only directory; `/dev/full`; broken pipe; closed stdout | Pass: data unchanged, no temp file left; `add` exits 0 after saving |
| Break: 300 `kill()` at random points during `add` on 3000 or more expenses | Pass: 0 corrupt, 0 reported-but-lost, 0 temp files left |
| Interrupt: SIGINT three times | Data unchanged; traceback (D4) |
| Interfaces: usage errors, `--help`, default file, FIFO, `/dev/null`, directory, `""`, symlink with mode 0640, ASCII locale | Pass |
| Concurrent: 20 simultaneous `add` | All exit 0, only 15 recorded. Out of scope (A1), documented in README |

## Defects
**D1, minor: `add` overwrites a read-only data file** (2/2). No requirement ID; a user expectation.
Steps: `add A 1 B`; `chmod 400` the file; `add A 2 B`; `list`.
Expected: refusal, since the user write-protected the ledger. Actual: exit 0, two expenses listed (mode is kept).
Cause: `os.replace` in `store._replace` needs only directory write permission.

**D2, minor: invalid-file errors do not locate the problem** (2/2). R8 is met; this is usability.
Steps: 1000 expenses with entry 501 having `"amount_paise": 100.5`; `settle`.
Actual: `error: invalid data file 'e.json': amount_paise out of range`. No expense number, and "out of range" is wrong for a float.
`save` writes the whole file on one line, while the README tells users to fix mistakes by editing it.
Related, seen once each: BOM, long-integer and deep-nesting errors show Python internals (`utf-8-sig`, `sys.set_int_max_str_digits()`).

**D3, trivial: some bad amounts are not shown in the error** (2/2, R3).
Steps: `add Asha -abc Ben` (also `--5`).
Expected: error showing `-abc`. Actual: usage text `the following arguments are required: SHARER`, exit 2.

**D4, trivial: Ctrl-C prints a Python traceback** (3/3, no requirement ID).
Steps: 3000 or more expenses; `add A 1 B`; send SIGINT after 40 to 80 ms.

**D5, trivial: with stderr closed, the error goes to stdout** (2/2, Common rules, Rejection).
Steps: `python3 -m split_cli add A x B 2>&-`.
Actual: exit 2, stdout `error: invalid amount 'x': ...`.

## Observation for the product owner
Names containing a zero-width joiner (some Indic spellings such as क्‍ष, and composite emoji) are rejected.
This follows R4 (`isprintable`), but may exclude a real flatmate's name.

## Measurements (R11 target: 19 of 20 runs at 1.0 s or less)
| Ledger (expenses, people, sharers) | list | settle | add |
|---|---|---|---|
| 1000, 12, random | 0.097 s | 0.094 s | 0.093 s |
| 1000, 12, 12 | 0.092 s | 0.108 s | 0.105 s |
| 1000, 20, 20 | 0.106 s | 0.107 s | 0.107 s |
| 10000, 12, random (3 runs) | 0.19 s | 0.20 s | 0.22 s |
| 100000, 20, random (3 runs) | 1.83 s | 1.97 s | 2.21 s |

The 1000 rows give the 19th of 20 runs; the others give the second-slowest of 3. R11 is met. Beyond target it slows
without corrupting data, and payments still zeroed every balance in all five ledgers.

## Not tested
- Existing unit suite and `test-lock.json` hashes.
- Power loss (not claimed, A4), non-Linux systems.
- AC-7.1 to AC-7.3 minimality, not checked independently here.
- WCAG: not applicable (no web UI). Plain text output judged by eye; no screen reader or narrow-terminal run.
