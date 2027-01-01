# Code review: split-cli

**Verdict: PASS** (0 blockers, 0 majors). Reviewed the uncommitted change on top of dca6e52.

## Findings

### Minor 1: no test guards `backslashreplace` output (`split_cli/cli.py:25`)
The code is correct. With the `reconfigure` line replaced by `pass`, all 49 tests still pass, but
`PYTHONIOENCODING=ascii ... add José 1 Ben` saves the expense, then prints a `UnicodeEncodeError` traceback and
exits 1. A user would retry and record it twice (AC-9.7). The tests force `PYTHONUTF8=1`.
Fix: add a CLI test with `PYTHONIOENCODING=ascii` and a non-ASCII name; expect exit 0 and empty stderr.

### Minor 2: `--file ""` is treated as a missing file by `list` and `settle` (`split_cli/store.py:18-26`)
`--file "" list` prints `No expenses recorded.` and exits 0; `settle` takes the same path. With an unset shell
variable (`--file "$LEDGER" settle`) the user would be told there is nothing to settle. `add` rejects it (AC-9.5),
and the requirements allow a missing file, so no criterion is broken.
Fix: reject an empty path with `DataError` in `load` or `cli`.

### Nit: `--help` with failing stdout (`split_cli/cli.py:23`)
`--help >/dev/full` exits 120 with `Exception ignored ... OSError`, because argparse runs outside the `try`.

## Checked and run
- `python3 -m unittest discover -s tests` (Python 3.14.4): exit 0, 49 tests, OK.
- SHA-256 of the five test files matches `test-lock.json`.
- Read all of `split_cli/`, `tests/`, the README and `.gitignore` diffs, requirements, design and security review.
- Independent minimum-payment search against `settle`, 1000 random cases with k = 8 to 12 (the suite's brute force
  stops at 7): 0 non-minimal, all balances cleared, direction correct.
- CLI probes: ASCII stdout, `--` handling, `--file` empty, trailing slash and dangling symlink into a missing directory.
- No fault found in amount parsing, share allocation, load validation, save cleanup or S1 to S3.
- Design fits: small modules, I/O confined to `store.py`, no duplication or debug code.

## Not checked
- No linter or type checker run (`lint` is empty in `status.json`).
- Power loss, concurrent writers (out of scope), non-Linux systems, very large files.
- The brief asks for local commits; the change is still uncommitted.

## Follow-up: system-test fixes (`4124464..23a2ad3`)

**Verdict: PASS** (0 blockers, 0 majors). AC-1.3, 1.4, 3.5, 8.5 and 9.8 are met.

### Minor: no test guards the position of a duplicate-key entry (`tests/test_store.py:77`, `split_cli/store.py:54`)
The code is correct: a duplicate key in the second entry gives `expense 2: ... each once`. The AC-8.5 test has no
duplicate-key case, so by reading it, going back to raising in `_unique_keys` would lose `expense N` without failing
that test. Fix: add such a case (as raw JSON text) to `bad_entries`.

### Nit: interrupt outside `args.run` is not caught (`split_cli/cli.py:36`)
Ctrl-C during imports or `parse_args` would still print a traceback. The window is very small. Not reproduced.

### Checked and run
- `python3 -B -m unittest discover -s tests` (Python 3.14.4): 57 tests, OK.
- SHA-256 of the five test files matches `test-lock.json`.
- Probes: dash values as payer, amount and sharer, `--file=x` after `add`, `--`, duplicate-key and bad-name entries,
  one SIGINT while `list` was blocked on a full pipe (exit 130, empty stderr).
- `-h=1` as an amount still gives an argparse usage error (exit 2); accepted as an option form.

### Not checked
- Linter or type checker; mutation runs; closed stderr under a non-UTF-8 locale.
