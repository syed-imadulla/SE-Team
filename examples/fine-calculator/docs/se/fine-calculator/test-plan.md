# Test plan: fine calculator

Framework: stdlib `unittest`. File: `tests/test_fines.py`.

Run the new tests and the whole suite (the same command, as these are the only tests):

    python3 -m unittest discover -s tests

Each test fails now because `fines.py` does not exist (`ModuleNotFoundError`).
AC-6.1 and AC-7.1 fail on the child process exit code, with that error in its stderr.

| Criterion | Test name | Level |
|---|---|---|
| AC-1.1 to AC-1.8 | `test_AC_1_1_*` to `test_AC_1_8_*` | unit |
| R1 (days 0 to 40) | `test_R1_every_day_from_0_to_40` | unit |
| AC-2.1 to AC-2.8 | `test_AC_2_1_*` to `test_AC_2_8_*` | unit |
| R2 (days 0 to 40) | `test_R2_every_day_from_0_to_40` | unit |
| AC-3.1 | `test_AC_3_1_keyword_arguments` | unit |
| AC-4.1 to AC-4.8 | `test_AC_4_1_*` to `test_AC_4_8_*` | unit |
| R4 (other values, both member types) | `test_R4_other_invalid_days_for_both_member_types` | unit |
| AC-5.1 to AC-5.7 | `test_AC_5_1_*` to `test_AC_5_7_*` | unit |
| AC-6.1 | `test_AC_6_1_huge_days_late_returns_within_1_second` | child process |
| AC-7.1 | `test_AC_7_1_imports_with_standard_library_only` | child process |

Not automated: nothing. Assumptions A5 and A6 specify no behaviour to test.
