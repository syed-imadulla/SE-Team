# Plan: split-cli

## Business case
Flatmates get exact shares and a short list of who pays whom, with no rounding loss. The cost is a small stdlib tool inside a tight session budget. Worth doing as a requested tool; no claim that it beats existing apps.
Limit on the benefit: repayments, edits and deletes are out of scope, so after people pay, `settle` still shows the debt.

## Objectives (by the end of this session)
- Any recorded set of expenses gives balances summing to 0 paise, and following `settle` clears every one.
- A flatmate can add, list and settle from the command line without losing or corrupting saved data.

## Process
One plan-driven increment on the full route (user's decision): requirements are fixed and gates pre-approved. The riskiest parts are built and tested first.

## Increment 1: R1-R11
**Done when** every AC of R1-R11 has a passing test or recorded measurement (definition of done below).

| Task (each half a day or less) | Covers | Needs |
|---|---|---|
| T1 Amounts, names, equal split | R3, R4, R5 | - |
| T2 Settlement: exact minimum up to 12, at most k-1 above | R7 | - |
| T3 Load, validate, atomic save | R8, R9 | T1 name rules |
| T4 CLI: add, list, settle, errors | R1, R2, R6 | T1-T3 |
| T5 Import check and timing | R10, R11 | T4 |

T1 and T2 can run in parallel if kept in separate files. Tests are written with each task.
**Estimate:** 20-50 minutes of agent wall-clock, assuming about one rework round after review. Resources: agents only, Python 3.14, local machine; cost must fit the session budget.

## Top risks
| Risk (likelihood / impact) | Mitigation now | Sign | Then |
|---|---|---|---|
| Minimum-payment search wrong (medium / high) | Partition into most zero-sum groups; independent brute-force oracle (AC-7.2) | AC-7.1 or 7.2 fails | Fix before T4; do not fall back to greedy |
| Save loses or damages data (medium / high) | Same-directory temp, fsync, atomic replace; resolve symlink, keep mode; inject faults at each step and kill | Leftover or changed file in AC-9.x | Block release |
| Bad file accepted or causes traceback (medium / high) | Test bool-as-int, duplicate keys, huge integers, deep nesting, bad UTF-8 | Traceback or rewritten file | Reject at load; add the case as a test |
| Typo cannot be undone (high / medium) | `New names:` line exposes name typos; state in README how to repair JSON by hand. Wrong amounts are not flagged | Wrong entry reported | Hand edit; edit/delete is a later request |
| Settled debts keep showing (high / medium) | State the limit in README | Users settle twice | Propose repayment recording as a later request |
| Concurrent `add` loses an expense (low / medium) | Accepted (A1); state in README | Missing expense | Re-add; locking is a later request |
| `argparse` mishandles `-5`, `--`, error text (medium / low) | Test AC-3.4 and AC-4.6 through a real process | Wrong exit code or message | Adjust parsing |
| Budget runs out (low / high) | Short documents, core first | Core tasks unfinished at half budget | Ask the user; do not cut tests |

## Definition of done
- `python3 -m unittest discover -s tests` exits 0, with every AC of R1-R9 traceable to a test.
- AC-10.1: no third-party or network imports. AC-11.1: at least 19 of 20 timed runs at 1.0 s or less for each command, measured with 1000 expenses and k = 12.
- Code review has no open high-severity findings.
- README states usage, data file location, and the limits in the risk table.
- Committed on `feature/split-cli`; nothing pushed.

## Why, what, when, who, where, how, how much
Why and what: above. When: this session. Who: the agent team for flatmates. Where: this repository, local only. How: tasks T1-T5. How much: the estimate above.

## Deliberately left out
Edit/delete, repayments, unequal splits, dates and categories, roster, other currencies, concurrent use, backups, power-loss protection, network, login, GUI.
