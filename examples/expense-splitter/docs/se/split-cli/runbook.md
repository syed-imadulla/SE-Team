# Runbook: split-cli

Local single-user CLI run from source. Nothing to start, stop or deploy. Needs Python 3.14
(tried with 3.14.4) on Linux, and Git. Run from the project root; usage is in `README.md`.
Rehearsed: clone, tests, `add`, hand repair. **Not rehearsed: backup, restore, roll back.**
## Get and run
There is no remote. Clone the local repository, naming the branch (`master` is only the start commit):

    git clone -b feature/split-cli <repo> split && cd split
    mkdir -p ~/split-data
    python3 -m split_cli --file ~/split-data/expenses.json list

Always pass the same `--file`: the default `./expenses.json` depends on the current folder.
## Test
    python3 -m unittest discover -s tests
## Back up (before every hand edit or version change)

    cp -p ~/split-data/expenses.json ~/split-data/expenses.$(date +%Y%m%d-%H%M%S).json

Git ignores `expenses.json`, and `git clean -x` deletes one kept in the project. Keep a copy off this disk.
## Restore (replace <stamp>)

    python3 -m split_cli --file ~/split-data/expenses.<stamp>.json list    # check it first
    cp ~/split-data/expenses.json ~/split-data/expenses.before-restore.json
    cp ~/split-data/expenses.<stamp>.json ~/split-data/expenses.json
    python3 -m split_cli --file ~/split-data/expenses.json list
## Repair a bad entry
1. Back up. Run `list` and note the entry number.
2. Edit the file: entries are in `list` order. `amount_paise` is a whole number (12.50 is `1250`).
   Names need single spaces, none at either end; sharers must not repeat. Remove commas left over
   after deleting an entry.
3. Run `list` and `settle`. An invalid file exits 1, usually naming the expense or line, and is not
   changed. A valid but wrong value is not detected, so read the output.
## When something looks wrong
1. Entries missing: check the `--file` path and current folder.
2. Exit 1: read the message; check file permissions (read-only blocks `add`), then restore.
3. Wrong totals: read `list` for duplicates and misspelt names. After Ctrl-C an entry may already
   be saved; two people running `add` at once can lose one.

No monitoring or logging: errors show on the terminal.
## Roll back a version
No release tags exist, so versions are commits (`git log --oneline`). With a clean `git status`, back up, then:

    git switch --detach 4124464
    python3 -m split_cli --file ~/split-data/expenses.json list
    git switch feature/split-cli    # return

Trigger: a command that worked before now fails or gives wrong output. `4124464` reads the same data,
but brings back defects D1-D5 (`qa-report.md`), including `add` overwriting a read-only file, and
saves the file on one line.
## Data format
`"version": 1` (`split_cli/store.py`); layout in `README.md`. Other versions are rejected. A future
format change needs a backup and a migration; code that only knows version 1 will reject the new file.
## Left out, and known debt
- CI and packaging: not worth it (no remote or installs; one test command). Revisit if it is shared.
- No automatic backup, locking, or edit/delete command: risk of loss or mistakes; see README limits.
- Python version is stated, not enforced. No release tags.
