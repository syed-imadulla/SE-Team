# Worked examples

Two real projects, built by the agents. Each has its requirements, tests, code and reports.

1. [A library fine calculator](#1-a-library-fine-calculator), Standard route
2. [An expense splitter](#2-an-expense-splitter), Full route

## 1. A library fine calculator

Real output from two trial runs on 1 January 2027, with Claude Code 2.1.355 and Claude Sonnet. Nothing was edited afterwards.

**The request:** *"Add a fine calculator: a Python function fine(days_late, member_type) for a college library. Students pay Rs 2 per day for the first 7 days late and Rs 5 per day after that, capped at Rs 100. Staff pay half the student amount…"*

### What each agent left behind

| Step | File | Worth noticing |
|---|---|---|
| Requirements | [`requirements.md`](fine-calculator/docs/se/fine-calculator/requirements.md) | It spotted something the request didn't settle, whether the cap applies before or after halving, and recorded its choice |
| Failing tests | [`test-plan.md`](fine-calculator/docs/se/fine-calculator/test-plan.md), [`test_fines.py`](fine-calculator/tests/test_fines.py) | 37 tests, written before the code existed |
| Code | [`fines.py`](fine-calculator/fines.py) | One short function |
| Code review | [`review.md`](fine-calculator/docs/se/fine-calculator/review.md) | The reviewer made nine deliberate mistakes in a copy. The tests caught all nine |
| System test | [`qa-report.md`](fine-calculator/docs/se/fine-calculator/qa-report.md) | Two gaps in the README |
| Security | [`security-report.md`](fine-calculator/docs/se/fine-calculator/security-report.md) | Low findings only |
| Operations | [`release.md`](fine-calculator/docs/se/fine-calculator/release.md) | Release steps and rollback |
| Release test | [`release-test-report.md`](fine-calculator/docs/se/fine-calculator/release-test-report.md) | **Go with conditions**: no licence, and some handover steps not run |

### What it cost

| Run | Agents | Time | Cost shown by Claude Code |
|---|---|---|---|
| Build, Standard route | 4 | about 4 minutes | $0.77 |
| Release check | 4 | about 3 minutes | $0.91 |

This is a tiny feature, so a real one will cost more. It also shows when *not* to use the team: one person could write this function in a few minutes. It was chosen because every result is easy to check.

These runs used version 0.1.0. Some report names have changed since, and `status.json` is simpler than the current one.

```bash
cd examples/fine-calculator
python3 -m unittest discover -s tests
```

## 2. An expense splitter

Output from a Full run on 1 January 2027, with the same Claude Code version and model. The only edit afterwards was replacing local folder paths in `qa-report.md`.

**The request:** *"A Python command-line tool for flatmates to split shared expenses. … Money must never be lost to rounding. Use the Full route, in one increment."*

| Step | File | Worth noticing |
|---|---|---|
| Requirements | [`requirements.md`](expense-splitter/docs/se/split-cli/requirements.md) | 11 requirements, including what happens if the program is killed while saving |
| Plan | [`plan.md`](expense-splitter/docs/se/split-cli/plan.md) | Business case, risks and what was left out |
| Design | [`design.md`](expense-splitter/docs/se/split-cli/design.md) | The options behind each costly decision |
| Security | [`security.md`](expense-splitter/docs/se/split-cli/reviews/security.md) | Reviewed twice: the design, then the code |
| Tests | [`test-plan.md`](expense-splitter/docs/se/split-cli/test-plan.md), [`tests/`](expense-splitter/tests) | 57 tests by the end |
| Code review | [`code.md`](expense-splitter/docs/se/split-cli/reviews/code.md) | No blockers, and small findings fixed |
| System test | [`qa-report.md`](expense-splitter/docs/se/split-cli/qa-report.md) | Five small defects the earlier tests had missed |
| Operations | [`runbook.md`](expense-splitter/docs/se/split-cli/runbook.md) | Backup, restore and rollback |
| Release test | [`release-report.md`](expense-splitter/docs/se/split-cli/release-report.md) | **Go**, with a list of known problems and a six-step test for you |

It took 16 agent runs, 28 minutes and $4.01, as shown by Claude Code. We also checked it separately: 12 random sets of expenses all settled to exactly zero.

**What it got wrong:** the release tester noticed that `status.json` was out of date, and the log showed agents writing files through the shell. Version 0.3.0 changes the instructions for both, and the next trial showed neither problem.

```bash
cd examples/expense-splitter
python3 -m unittest discover -s tests
```

These tests need **Python 3.14** and were only run on Linux. The agents chose 3.14 because it was on the machine, and nobody asked whether older versions mattered. From version 0.3.1, the requirements engineer must settle that first.
