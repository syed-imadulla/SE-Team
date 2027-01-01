# Test plan: split-cli

Framework: stdlib `unittest` (the project had no tests). Run from the project root.

- Whole suite (all tests are new): `python3 -m unittest discover -s tests`
- One file: `python3 -m unittest discover -s tests -p test_store.py`

Current result: exit 1, 49 tests, all 49 fail. Causes: `split_cli` does not exist, and for `test_S3_readme_gives_safe_invocation` the README lacks the command.

Test names carry the IDs (`test_AC_2_1_...`). Files are in `tests/`; shared fixtures are in `helpers.py`.

| Criteria | File and class | Level |
|---|---|---|
| AC-1.1, 1.2 | test_cli.CommandLine | subprocess |
| AC-2.1 to 2.6, 9.5 | test_cli.Record | subprocess |
| AC-3.1 to 3.4 | test_cli.Amounts | subprocess |
| AC-4.1 to 4.7 | test_cli.Names, Listing | subprocess |
| AC-5.1, 5.2, 5.4 | test_cli.Shares | subprocess |
| AC-5.3 | test_core_settle.SplitShares | unit |
| AC-6.1, 6.2 | test_cli.Listing | subprocess |
| AC-7.2, 7.3 | test_core_settle.Settle (own brute force) | unit |
| AC-7.1, 7.4, 7.5 | test_core_settle.SettleCommand | subprocess |
| AC-8.1 to 8.3 | test_store.BadFile | subprocess; permission error in process |
| AC-9.1 to 9.4, 9.6, 9.7 | test_store.SafeWrite | in process and subprocess |
| AC-10.1 | test_nonfunctional.SelfContained | static import scan |
| AC-11.1 | test_nonfunctional.ResponseTime | 20 timed subprocesses per command |
| Security S3 | test_nonfunctional.Readme | README text |

## Coupling to the design
- AC-9.1, 9.2, 9.6 inject faults at `os.open`, `os.fchmod`, `os.fdopen`, `os.fsync`, `os.replace`. `store` must call these through the `os` module. Each test fails if its fault is never reached.
- AC-8.3 patches `open` in `split_cli.store`. `load` must use the built-in `open`.
- `test_R8_list_and_settle_exit_1_when_stdout_fails` comes from design.md, not from an acceptance criterion.

## Limits of the automation
- AC-9.2: processes are killed before and after each `os` step, not at every instruction or inside a write.
- AC-10.1: a static scan; dynamic imports are not detected.
- AC-11.1: valid only for the machine that runs it.
- Power loss is not claimed (A4); concurrent use is out of scope (A1).
