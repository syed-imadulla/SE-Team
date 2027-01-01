# Requirements: split-cli

## Problem and goal
Flatmates need to record shared expenses and know who should pay whom. Success: balances computed from any recorded set of expenses sum to exactly zero paise, and following the printed payments clears every balance.

**Today:** the project has only a README (per brief). There is no behaviour to preserve.
**Feasibility:** feasible with the Python 3.14 standard library.

## Stakeholders
- Flatmate at the keyboard: uses and operates the tool, and owns the data file.
- Other flatmates: affected by the results without using it. Payers and sharers both want shares to be exact and explainable.
- Conflict: quick entry of new names against protection from typos (see Q5).

## Scope
**In:** `add`, `list`, `settle`; equal split; one local JSON file.
**Out:** editing or deleting expenses; recording repayments; unequal splits; dates, notes or categories; a member roster or renaming; other currencies; concurrent use; network, login, GUI.

## Common rules
- **Invocation:** `python3 -m split_cli [--file PATH] <command>`, run from the project root, or with it on `PYTHONPATH`.
  - `add PAYER AMOUNT SHARER [SHARER ...]`
  - `list`
  - `settle`
- **Outside the project root** (security S3): the README shall give `PYTHONPATH=<project> python3 -P -m split_cli`, so code in the current directory is not run.
- **Amount output:** rupees with exactly two decimals, no symbol or thousands separator (`1234.50`, `0.05`).
- **Success:** exit 0, results on stdout, nothing on stderr.
- **Rejection:** nothing on stdout, no traceback, data file not created or changed. Exit **2** for bad command line, amount or name. Exit **1** for data file or I/O problems. Except for usage errors, stderr is one line starting `error: `.
- Arguments are checked before the data file is read.
- **Match key:** a normalised name (R4) in Unicode NFC, then casefolded. Two names are the same person if their keys are equal.
- **Balance:** total a person paid minus the total of that person's shares. Positive means they are owed.

## Functional requirements
All are **must**. Source "brief" means `brief.md`; "Qn" means a decision below.

### R1 Command line (brief, Q1)
The tool shall accept the commands and syntax under Common rules.
- AC-1.1 Given no command, an unknown command, `add` with fewer than three arguments, or extra arguments to `list` or `settle`, when run, then it is rejected with exit 2 and a usage message on stderr.
- AC-1.2 Given `--help`, when run, then exit 0 and stdout names `add`, `list` and `settle`.

### R2 Record an expense (brief, Q2, Q5)
When `add` is run with valid arguments, the tool shall append one expense to the data file and print what it recorded.

The data file is `--file PATH`, or `./expenses.json` if omitted. Its content is UTF-8 JSON of exactly this shape (whitespace is free; sharers stay in typed order):
`{"version": 1, "expenses": [{"payer": "Asha", "amount_paise": 10000, "sharers": ["Asha", "Ben", "Chitra"]}]}`

- AC-2.1 Given no data file, when `add Asha 100 Asha Ben Chitra` runs, then the file holds exactly the content shown above.
- AC-2.2 Given the same run, then stdout is exactly:
  ```
  Added expense 1: Asha paid 100.00, shared by Asha, Ben, Chitra
  Shares: Asha 33.34, Ben 33.33, Chitra 33.33
  New names: Asha, Ben, Chitra
  ```
- AC-2.3 Given that file, when `add Ben 30 asha Dev` runs, then the expense is numbered 2, the earlier expense is unchanged, and the last line is `New names: Dev`.
- AC-2.4 Given every name is already recorded, when `add` runs, then no `New names:` line is printed.
- AC-2.5 Given `--file other.json`, when `add` runs, then `other.json` is written and `./expenses.json` is not touched.
- AC-2.6 Given `--file` points into a directory that does not exist, when `add` runs, then it is rejected with exit 1 and the directory is not created.

Failures: R3, R4, R8, R9.

### R3 Amount validation (brief, Q3)
If `AMOUNT` is not ASCII digits with an optional `.` followed by one or two digits, with a value from 0.01 to 10000000.00 inclusive, then the tool shall reject it (exit 2) and show the given text in the error.

The conversion to paise is exact.
- AC-3.1 Given `100`, `100.5`, `100.05`, `007` or `0.29`, when added, then `amount_paise` is 10000, 10050, 10005, 700 and 29 respectively.
- AC-3.2 Given `0.01` or `10000000.00`, when added, then it is accepted.
- AC-3.3 Given `0`, `0.00` or `10000000.01`, when added, then it is rejected.
- AC-3.4 Given `-5`, `+5`, `1.005`, `1.000`, `.5`, `5.`, `1,000`, `1e3`, `NaN`, `inf`, `abc`, an empty string, ` 5` or `५`, when added, then it is rejected with exit 2.

### R4 Names (Q4)
The tool shall normalise each name by trimming it and collapsing internal whitespace runs to one space, and shall identify people by match key.

A normalised name has 1 to 30 code points, all printable (`str.isprintable`), contains no comma and does not start with `-`. A person is always displayed and stored with the spelling first recorded; within one command the payer comes before the sharers.
- AC-4.1 Given `Asha` is recorded, when `add "  ASHA " 10 asha` runs, then output and file use `Asha` and there is no `New names:` line.
- AC-4.2 Given `Mary  Ann` (two spaces) and later `mary ann`, when both are added, then they are one person shown as `Mary Ann`.
- AC-4.3 Given `José` typed precomposed and then decomposed, when both are added, then they are one person.
- AC-4.4 Given `Sam` and `Sammy`, when added, then they are two people.
- AC-4.5 Given a 30-code-point name, when added, then it is accepted.
- AC-4.6 Given an empty or whitespace-only name, a 31-code-point name, a name with a comma or an escape character, or a sharer `-x` passed after `--`, when added, then it is rejected with exit 2.
- AC-4.7 Given the sharers `Ben ben`, when added, then it is rejected with exit 2 and the error names the duplicate.

### R5 Equal shares (brief, Q6, Q7)
The tool shall split each amount of `T` paise among `n` sharers as `T // n` paise each, plus one paisa to each of the first `T % n` sharers in ascending match-key order.

The payer need not be a sharer. A payer who is not listed has no share and is owed the whole amount.
- AC-5.1 Given `add Asha 100 Chitra Asha Ben`, then the shares line is `Shares: Chitra 33.33, Asha 33.34, Ben 33.33` (typed order; the extra paisa goes by name).
- AC-5.2 Given `add Asha 0.02 Chitra Ben Asha`, then the shares are Chitra 0.00, Ben 0.01, Asha 0.01.
- AC-5.3 Given any valid amount and 1 to 20 sharers (boundaries and seeded random cases), then the shares sum exactly to the amount, differ by at most 1 paisa, and do not depend on argument order.
- AC-5.4 Given an empty file and `add Asha 90 Ben Chitra`, when `settle` runs, then Ben and Chitra each pay Asha 45.00.

### R6 List expenses (brief)
When `list` is run, the tool shall print one line per expense in the order recorded, as `N. PAYER paid AMOUNT, shared by NAME, NAME`.
- AC-6.1 Given the two expenses of AC-2.1 and AC-2.3, then stdout is exactly `1. Asha paid 100.00, shared by Asha, Ben, Chitra` and `2. Ben paid 30.00, shared by Asha, Dev`, on two lines.
- AC-6.2 Given a missing data file or `"expenses": []`, then stdout is `No expenses recorded.`, exit 0, and no file is created or changed.

Failures: R8.

### R7 Settle up (brief, Q8)
When `settle` is run, the tool shall print payments, one per line as `DEBTOR pays CREDITOR AMOUNT`, that bring every balance to exactly zero.

Let `k` be the number of people with a non-zero balance. The plan has at most `k - 1` payments. When `k <= 12`, it has the **minimum possible** number of payments. Every payment is positive, from a person with a negative balance to one with a positive balance. Lines are ordered by the debtor's match key, then the creditor's.
- AC-7.1 Given `add Asha 3 Dev`, `add Asha 3 Esha`, `add Bala 4 Chitra`, then stdout is exactly `Chitra pays Bala 4.00`, `Dev pays Asha 3.00`, `Esha pays Asha 3.00` (3 payments; largest-first matching would give 4).
- AC-7.2 Given seeded random ledgers with `k <= 7`, then the number of payments equals that found by an independent brute-force search.
- AC-7.3 Given seeded random ledgers with up to 20 people (including `k` = 12 and 13), then applying the payments zeroes every balance, there are at most `k - 1`, and the direction and order rules hold.
- AC-7.4 Given a missing file, no expenses, or expenses whose balances are all zero, then stdout is `Nothing to settle.`, exit 0, and no file is created or changed.
- AC-7.5 Given an unchanged file, when `settle` runs twice in separate processes with different `PYTHONHASHSEED` values, then the output is byte-identical.

Failures: R8.

### R8 Unusable data file (brief "one local JSON file", Q9)
If the data file exists but cannot be read or is not valid, then the tool shall reject the command (exit 1), naming the path in the error, and leave the file byte-for-byte unchanged.

Valid means the R2 shape with no other or duplicate keys; `version` is the integer 1; `amount_paise` is an integer from 1 to 1000000000; `sharers` is non-empty; names are already normalised and satisfy R4; no expense repeats a sharer's match key. A missing file is not an error (R2, AC-6.2, AC-7.4).
- AC-8.1 Given an empty file, truncated JSON or non-UTF-8 bytes, when `add`, `list` or `settle` runs, then it is rejected as above.
- AC-8.2 Given valid JSON that breaks any one validity rule (including a float or boolean amount, `version` 2, or an extra key), when any command runs, then it is rejected as above.
- AC-8.3 Given the path is a directory or reading it raises a permission error, when any command runs, then it is rejected as above.

### R9 Safe writing (brief, Q10)
If saving is interrupted or fails, then the data file shall hold either its complete previous content or its complete new content.
- AC-9.1 Given an existing file, when a write error (such as disk full) is injected at any save step before the new content takes effect, then `add` exits 1 with an `error: ` line, the file is byte-for-byte unchanged and no extra file remains.
- AC-9.2 Given an existing file, when the process is killed at any point during a save, then the file is the complete old or complete new content (a leftover temporary file is allowed).
- AC-9.3 Given an existing file with mode 0640, when `add` succeeds, then the mode is still 0640.
- AC-9.4 Given `--file` is a symlink to a valid data file, when `add` succeeds, then it is still a symlink and its target holds the new expense.
- AC-9.5 (security S1) Given an existing `expenses.json`, when `add` runs with `--file nodir/../expenses.json` (`nodir` absent) or `--file ""`, then it exits 1, the existing file is byte-for-byte unchanged and no file is created.
- AC-9.6 (security S2) Given an existing data file, when `add` saves, then the temporary file is created with mode 0600 (never wider than that before the old mode is applied).
- AC-9.7 (design gap 1) Given the data was saved but writing to stdout then fails, then `add` still exits 0, so that the user does not retry and record it twice.

- AC-8.4 (code review) Given `--file ""`, when `list` or `settle` runs, then it is rejected with exit 1.

- AC-9.8 (QA D1) Given the data file has no write permission bit for the user (mode 0400), when `add` runs, then it exits 1 and the file is unchanged.
- AC-8.5 (QA D2) Given one invalid expense entry, when rejected, then the error names its position (`expense 2`). A saved file is indented, with more than one line.
- AC-3.5 (QA D3) Given `add Asha -abc Ben`, then it exits 2 and stderr shows `-abc`.
- AC-1.3 (QA D4) Given an interrupt (SIGINT / KeyboardInterrupt) during a command, then there is no traceback and the exit status is 130.
- AC-1.4 (QA D5) Given stderr is closed, when a command is rejected, then nothing is written to stdout.

## Non-functional requirements (both must)

### R10 Self-contained (brief)
The tool shall run on Python 3.14 using only the standard library, with no network access.
- AC-10.1 Metric: third-party or network imports. Target: 0. Measure: inspect the imports of all source files against `sys.stdlib_module_names`, excluding `socket`, `ssl`, `urllib.request`, `http` and other network modules.

### R11 Response time (assumption A3)
With 1000 expenses and 12 people with non-zero balances, each command shall finish within 1 second.
- AC-11.1 Metric: wall-clock time including start-up. Target: 19 of 20 runs at 1.0 s or less for each command. Measure: timed subprocesses on the development machine.

**Not applicable:** login and access control (excluded by the brief; file access is left to the OS); legal or regulatory duties (names and amounts stay on the user's machine); uptime (no service). Accessibility and usability are covered by plain-text output with no colour or interactive prompts.

## Assumptions
- A1 One process uses the data file at a time; concurrent `add` may lose an expense.
- A2 Linux or another POSIX system. AC-9.3 and AC-9.4 are POSIX-specific.
- A3 A household has at most 20 people and about 1000 expenses. Larger files still work but have no time target.
- A4 Protection against power loss is not claimed; R9 covers errors and process death.

## Open questions (all decided with the recommendation, under the brief's advance approval)
None blocks the must-haves.

| ID | Question and options | Decision |
|---|---|---|
| Q1 | Syntax: positional arguments, or named flags | Positional: shortest to type |
| Q2 | Data file: current directory, or home directory | `./expenses.json`, with `--file` override |
| Q3 | Amounts: strict, or lenient (commas, `₹`, rounding); limit | Strict, never round; limit 1 crore rupees |
| Q4 | Names: exact, or ignoring case and spacing | Ignore case, spacing and Unicode form; no prefix or fuzzy matching |
| Q5 | Unknown names: accept, or require registration | Accept, and report them as `New names:` to expose typos |
| Q6 | Leftover paise: by name, typed order, payer, or rotation | By name: independent of typing order. The same people can get the extra paisa repeatedly |
| Q7 | Payer not sharing: allow, or reject | Allow |
| Q8 | "Fewest reasonably possible": greedy (at most `k-1`), or exact minimum | Exact up to 12 people, `k-1` bound above |
| Q9 | Bad file: refuse, or back up and start afresh | Refuse; the user repairs it |
| Q10 | Keep a backup copy as well as safe writing | No backup |
