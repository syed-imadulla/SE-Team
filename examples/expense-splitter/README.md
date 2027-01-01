# Split

A command-line tool to split shared expenses. Needs Python 3.14 on Linux or another
POSIX system. It uses the standard library only.

## Usage

From the project root:

    python3 -m split_cli [--file PATH] add PAYER AMOUNT SHARER [SHARER ...]
    python3 -m split_cli [--file PATH] list
    python3 -m split_cli [--file PATH] settle

From anywhere else, use the line below, followed by the same arguments. Replace
`<project>` with the path to this folder. `-P` stops code in the current directory
from being run.

    PYTHONPATH=<project> python3 -P -m split_cli

Example, starting with no data file:

    $ python3 -m split_cli add Asha 100 Asha Ben Chitra
    Added expense 1: Asha paid 100.00, shared by Asha, Ben, Chitra
    Shares: Asha 33.34, Ben 33.33, Chitra 33.33
    New names: Asha, Ben, Chitra

    $ python3 -m split_cli settle
    Ben pays Asha 33.33
    Chitra pays Asha 33.33

- Amounts are rupees from 0.01 to 10000000.00 with at most two decimals.
- Names ignore case and extra spaces, and the first spelling recorded is kept. Check the
  `New names:` line to catch typos. Put names containing spaces in quotes.
- The payer need not be one of the sharers.
- Amounts are split equally. Leftover paise go one each to sharers in name order.
- Exit status: 0 success, 1 data file or output problem, 2 bad command, amount or name,
  130 interrupted (Ctrl-C). After interrupting `add`, check `list` before running it again.

## Data file

Expenses are kept in `./expenses.json` in the current directory, or the file given with
`--file`. It is UTF-8 JSON, with amounts in paise. It is saved indented; whitespace does
not matter when you edit it:

    {
      "version": 1,
      "expenses": [
        {
          "payer": "Asha",
          "amount_paise": 10000,
          "sharers": [
            "Asha",
            "Ben",
            "Chitra"
          ]
        }
      ]
    }

`add` refuses to change a file that you have made read-only (no owner write permission).

## Known limits

- There is no edit or delete command. Fix mistakes by editing the JSON file.
- Repayments are not recorded, so `settle` keeps showing a debt after it has been paid.
- Only one person should run `add` at a time, or an expense may be lost.
- `settle` gives the fewest possible payments for up to 12 people with open balances.
  Above that it gives at most one fewer payment than the number of such people.
- Saving survives errors and killed processes, but not necessarily power loss. A killed
  save may leave a `.split_cli-*.tmp` file, which is safe to delete.
- Saving keeps the file's permissions, but not its owner, ACLs or hard links.

## Tests

    python3 -m unittest discover -s tests
