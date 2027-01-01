# Requirements: fine calculator

## Problem and goal
The college library needs one consistent way to compute late-return fines. The repository at fe291b8 holds only `README.md`, so no fine calculation or tests exist today. Success: `fine(days_late, member_type)` returns the amount below for every valid input and raises `ValueError` for every invalid one.

Feasibility: feasible with Python 3.14.4 and the standard library.

## Stakeholders
| Stakeholder | Interest |
|---|---|
| Developer calling the function | Uses it; needs a predictable return value and error |
| College library | Owns the fine rules |
| Library staff running the tool | Operates it; needs correct amounts |
| Students and staff members | Pay the fines; affected by any error |

No conflicts are stated in the brief. Who funds the work is not stated and does not change the function.

## Scope
In: the function `fine` and its input validation.
Out: computing days late from dates, holidays or grace periods, other member types, storing or collecting fines, currency formatting, command line or UI.

## Glossary
- **Days late:** whole calendar days past the due date, supplied by the caller.
- **Student amount:** the student fine after the Rs 100 cap.
- **Integer:** a Python `int` that is not a `bool`.

## Decisions
| ID | Decision | Reason |
|---|---|---|
| D1 | `bool` days (`True`, `False`) raise `ValueError`. | Python treats `bool` as `int`, but a boolean is not a day count. |
| D2 | Floats raise `ValueError`, including `3.0`. | The request says non-integer values raise; rejecting by type gives one rule. |
| D3 | Every other non-`int` value of `days_late` (`"3"`, `None`) raises `ValueError`, not `TypeError`. | One error type for bad days. |
| D4 | Member types are exactly `"student"` and `"staff"`. No case folding or trimming. | Strict input is predictable and can be relaxed later without breaking callers. |
| D5 | The cap applies before halving, so the staff maximum is Rs 50. | "Staff pay half the student amount", and the student amount is capped. |
| D6 | Student results are `int`. Staff results are always `float`, unrounded (`9.5`, `7.0`, `0.0`). | Keeps half rupees exact and gives one type per member type. |
| D7 | The function is importable as `from fines import fine` from the repository root, with parameter names `days_late` and `member_type`. | Tests need one fixed interface. |

## Functional requirements
All are priority **must**. "Brief" means `brief.md`, "Request". Amounts are in rupees.

No requirement is event-triggered. Invalid input is covered by R4 and R5.

### R1 Student fine
The function shall, for `member_type` `"student"` and an integer `days_late` of 0 or more, return as an `int` the smaller of 100 and the sum of 2 for each of the first 7 days late and 5 for each later day.
Source: Brief; D6.

| ID | Given `member_type="student"` | When | Then |
|---|---|---|---|
| AC-1.1 | 0 days late | `fine(0, "student")` is called | it returns `0` |
| AC-1.2 | 1 day late | `fine(1, "student")` is called | it returns `2` |
| AC-1.3 | last day of the first rate | `fine(7, "student")` is called | it returns `14` |
| AC-1.4 | first day of the second rate | `fine(8, "student")` is called | it returns `19` |
| AC-1.5 | last day below the cap | `fine(24, "student")` is called | it returns `99` |
| AC-1.6 | first day the cap applies | `fine(25, "student")` is called | it returns `100` |
| AC-1.7 | far beyond the cap | `fine(1000, "student")` is called | it returns `100` |
| AC-1.8 | any valid student call | the type of `fine(8, "student")` is checked | it is `int` |

### R2 Staff fine
The function shall, for `member_type` `"staff"` and an integer `days_late` of 0 or more, return as a `float` half of the student amount for the same `days_late`.
Source: Brief; D5, D6.

| ID | Given `member_type="staff"` | When | Then |
|---|---|---|---|
| AC-2.1 | 0 days late | `fine(0, "staff")` is called | it returns `0.0` |
| AC-2.2 | 1 day late | `fine(1, "staff")` is called | it returns `1.0` |
| AC-2.3 | last day of the first rate | `fine(7, "staff")` is called | it returns `7.0` |
| AC-2.4 | an odd student amount | `fine(8, "staff")` is called | it returns `9.5` |
| AC-2.5 | last day below the cap | `fine(24, "staff")` is called | it returns `49.5` |
| AC-2.6 | first day the cap applies | `fine(25, "staff")` is called | it returns `50.0` |
| AC-2.7 | far beyond the cap | `fine(1000, "staff")` is called | it returns `50.0` |
| AC-2.8 | a whole-number result | the type of `fine(7, "staff")` is checked | it is `float` |

### R3 Interface
The function shall accept `days_late` and `member_type` by those names.
Source: Brief; D7.

| ID | Given | When | Then |
|---|---|---|---|
| AC-3.1 | `from fines import fine` run at the repository root | `fine(member_type="student", days_late=8)` is called | it returns `19` |

### R4 Invalid days
If `days_late` is negative or is not an integer, then the function shall raise `ValueError`.
Source: Brief; D1, D2, D3.

| ID | Given `member_type="student"` unless shown | When | Then |
|---|---|---|---|
| AC-4.1 | the negative boundary | `fine(-1, "student")` is called | `ValueError` is raised |
| AC-4.2 | a negative value for staff | `fine(-1, "staff")` is called | `ValueError` is raised |
| AC-4.3 | a fractional float | `fine(2.5, "student")` is called | `ValueError` is raised |
| AC-4.4 | a whole float | `fine(3.0, "student")` is called | `ValueError` is raised |
| AC-4.5 | `True` | `fine(True, "student")` is called | `ValueError` is raised |
| AC-4.6 | `False` | `fine(False, "student")` is called | `ValueError` is raised |
| AC-4.7 | a numeric string | `fine("3", "student")` is called | `ValueError` is raised |
| AC-4.8 | `None` | `fine(None, "student")` is called | `ValueError` is raised |

### R5 Unknown member type
If `member_type` is not exactly `"student"` or `"staff"`, then the function shall raise `ValueError`.
Source: Brief; D4.

| ID | Given | When | Then |
|---|---|---|---|
| AC-5.1 | an unknown name | `fine(3, "faculty")` is called | `ValueError` is raised |
| AC-5.2 | different case | `fine(3, "Student")` is called | `ValueError` is raised |
| AC-5.3 | surrounding space | `fine(3, " staff")` is called | `ValueError` is raised |
| AC-5.4 | an empty string | `fine(3, "")` is called | `ValueError` is raised |
| AC-5.5 | `None` | `fine(3, None)` is called | `ValueError` is raised |
| AC-5.6 | not late, unknown type | `fine(0, "faculty")` is called | `ValueError` is raised |
| AC-5.7 | an unhashable value | `fine(3, [])` is called | `ValueError` is raised |

## Non-functional requirements

### R6 Response time (must)
The function shall return within 1 second for one call with `days_late` up to 10**12.
Source: assumption A3. Metric: wall-clock time of one call. Target: under 1 s. Measure: time the call with `time.perf_counter`.

- AC-6.1: Given `days_late=10**12`, when `fine(10**12, "student")` is timed, then the elapsed time is under 1 s.

### R7 Dependencies (must)
The function shall require only the Python standard library.
Source: assumption A4. Metric: third-party packages needed. Target: 0. Measure: import in an isolated interpreter.

- AC-7.1: Given the repository root, when `python3 -I -S -c "import sys; sys.path.insert(0, '.'); from fines import fine; fine(8, 'staff')"` is run, then it exits with code 0.

Not applicable: security, privacy and external law (no personal data, storage or network); accessibility and usability (no user interface); reliability and availability (no running service). No organisational rules are stated beyond the test command in `README.md`.

## Assumptions
- A1: The caller computes `days_late`.
- A2: The wording of `ValueError` messages is free.
- A3: The 1 s limit is a loose bound chosen here, not a library figure.
- A4: No third-party dependency is wanted.
- A5: Omitted or extra arguments keep Python's normal `TypeError`.
- A6: Subclasses of `int` or `str` other than `bool` need no specified behaviour.

## Open questions
None. D1 to D7 settle them under the advance approval in the brief.
