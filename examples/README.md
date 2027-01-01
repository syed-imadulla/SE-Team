# Worked example: a library fine calculator

Real output from two trial runs on 1 January 2027, with Claude Code 2.1.355 and Claude Sonnet. Nothing was edited afterwards.

**The request:** *"Add a fine calculator: a Python function fine(days_late, member_type) for a college library. Students pay Rs 2 per day for the first 7 days late and Rs 5 per day after that, capped at Rs 100. Staff pay half the student amount…"*

## What each agent left behind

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

## What it cost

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
