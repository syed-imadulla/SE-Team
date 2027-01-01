# Design: split-cli

Stdlib only. No ADRs: the one format that is costly to change (the data file) is fixed by R2 and carries `version`.

```mermaid
---
title: Context and components
---
flowchart LR
  U[Flatmate] -->|argv| C[cli]
  C -->|stdout, stderr, exit code| U
  C -->|parse, split, balances| K[core]
  C -->|load, save| S[store]
  C -->|balances to payments| T[settle]
  S -->|name and amount rules| K
  T -->|match_key| K
  S <-->|UTF-8 JSON| F[(data file, outside the package)]
```

## Layout
| File in `split_cli/` | Responsibility | Covers |
|---|---|---|
| `__init__.py`, `__main__.py` | empty; `sys.exit(main())` | R1 |
| `cli.py` | argparse, commands, output text, exit codes | R1, R2, R6, R7, R11 |
| `core.py` | amounts, names, `Expense`, shares, balances (pure) | R3, R4, R5 |
| `settle.py` | payments from balances (pure) | R7, R11 |
| `store.py` | load, validate, atomic save; the only file I/O | R2, R8, R9 |

R10 applies to all files. Rejected: a single module (blocks parallel T1/T2 and mixes I/O with rules).
## Interfaces
Money is `int` paise. "Name" means an already normalised name, except as input to `normalise_name`.

```python
# core.py
class InputError(ValueError): ...            # cli: exit 2
@dataclass(frozen=True)
class Expense: payer: str; amount_paise: int; sharers: tuple[str, ...]
MAX_PAISE = 1_000_000_000
def parse_amount(text: str) -> int            # InputError; message shows text
def format_paise(paise: int) -> str           # paise >= 0; 5 -> "0.05"
def normalise_name(text: str) -> str          # InputError
def match_key(name: str) -> str               # NFC, then casefold
def duplicate_name(names: Sequence[str]) -> str | None   # first repeated key
def split_shares(amount_paise: int, sharers: Sequence[str]) -> list[int]   # aligned with sharers; non-empty, unique keys
def spellings(expenses: Sequence[Expense]) -> dict[str, str]   # key -> first spelling; payer before sharers
def balances(expenses: Sequence[Expense]) -> dict[str, int]    # first spelling -> paise; zeros kept; sums to 0
# settle.py
class Payment(NamedTuple): debtor: str; creditor: str; amount_paise: int
def settle(balances: Mapping[str, int]) -> list[Payment]   # unique keys, sum 0 else ValueError; output ordered per R7
# store.py
class DataError(Exception): ...               # cli: exit 1; message names the path as given
def load(path: str) -> list[Expense]          # missing file -> []
def save(path: str, expenses: Sequence[Expense]) -> None   # atomic; DataError
# cli.py
def main(argv: list[str] | None = None) -> int   # argparse's SystemExit (0 help, 2 usage) passes through
```

Rules the signatures do not show:
- `parse_amount`: `fullmatch` of `[0-9]+(\.[0-9]{1,2})?` (not `\d`, not `$`). Strip leading zeros and reject over 8 rupee digits before `int()`, which fails on very long strings. No floats.
- `normalise_name`: `" ".join(text.split())`, then the R4 checks. NFC is used only in the key.
- `cli`: argparse with `allow_abbrev=False`, global `--file` (default `expenses.json`), subcommands, `SHARER` `nargs="+"`. Validate amount, names and duplicates before `load`.
- `cli` displays every name through `spellings`, in `list` too, because a hand-edited file may mix spellings. `add` stores the first spelling and leaves old expenses as they are.
- Errors are `error: <message>` on one line; escape non-printable characters in echoed text and paths.
- `add` saves first, then prints. Set stdout to `errors="backslashreplace"`. If stdout fails after a save, still exit 0 (a retry would record it twice). If it fails in `list` or `settle`, exit 1. No traceback in either case, including at interpreter exit (point fd 1 at `os.devnull`).

## Data file
`{"version": 1, "expenses": [{"payer": str, "amount_paise": int, "sharers": [str, ...]}]}`
`load` rejects with `DataError`:
- a path that is not a regular file (a FIFO would block), or any `OSError` except `FileNotFoundError`;
- a `ValueError` (bad UTF-8, bad JSON, oversized integer) or `RecursionError` while decoding;
- duplicate keys (`object_pairs_hook`), missing or extra keys, or a wrong container type;
- `version` or `amount_paise` where `type(x) is not int` (bool and float fail) or out of range;
- empty `sharers`, a name where `normalise_name(n) != n` or raises, or a repeated sharer key.
No migration: there is no earlier format. Rollback is removing the code; the file stays readable text.

## Safe write (`save`)
1. `target = os.path.realpath(path)`; `stat` it for the old mode, if it exists.
2. `os.open(<target dir>/.split_cli-<random hex>.tmp, O_WRONLY|O_CREAT|O_EXCL, 0o666)`. A new data file therefore follows the umask. Never create directories.
3. If the target existed, `os.fchmod` to its mode before writing.
4. Write UTF-8 JSON (`ensure_ascii=False`) through `os.fdopen`, `flush`, `os.fsync`, close.
5. `os.replace(temp, target)`. Nothing that can fail the command comes after this.

On any `BaseException` before step 5 completes, unlink the temp file (ignoring its error); turn `OSError` into `DataError`. No directory fsync (A4). Owner, ACLs and hard links are not preserved.

## Settlement
Take non-zero balances, sorted by match key; `k` of them.
- `k <= 12`: minimum payments = `k - g`, where `g` is the most disjoint zero-sum groups. For each bitmask, `total[m]` is its balance sum and `best[m] = max(best[m without i] for i in m) + (total[m] == 0)`. Walk back from the full mask, removing the lowest `i` that attains the maximum; each zero-total mask met bounds a group.
- `k > 12`: one group holding everyone.
- In each group, take debtors and creditors in key order with two pointers, paying `min(owed, due)`. Each payment clears at least one person and the last clears two, so a group of size `s` needs at most `s - 1`.
- Sort payments by (debtor key, creditor key). No set iteration, so output is repeatable (AC-7.5).

Cost: exact part `O(2^k * k)`, about 49,000 steps at `k = 12`; the rest `O(k log k)`. Loading 1000 expenses is linear and dominates, so R11 has a wide margin (expected, not measured). Exact search stops at 12; at 20 it would be about 21 million steps and miss 1 s.

## Test seams and proof
- `core`, `settle`: call directly. AC-7.2's brute force lives in `tests/` and shares no code with `settle`. It stops at `k = 7`, so add built cases at 12 (six opposite pairs with distinct amounts: 6 payments).
- AC-9.1: patch `store.os.open`, `fchmod`, `fdopen`, `fsync`, `replace` to raise. AC-9.2: a subprocess that `os._exit`s inside each of those. AC-8.3: patch `open` in `store` (works as root too).
- CLI, exit codes, AC-7.5, AC-11.1: real subprocesses with a temporary directory as cwd and the project root on `PYTHONPATH`.
- **Not built:** locking, backups, plugin or repository layers, config, logging, schema upgrades, exact search above 12.

## Agreed after security review (overrides the above where they differ)
- S1: `save` raises `DataError` if `path` is empty, or if `os.stat(path)` raises FileNotFoundError and either `os.path.dirname(path) or "."` is not a directory or the resolved target exists.
- S2: when the target exists, create the temp file with mode 0o600, then `fchmod` to the old mode; 0o666 (umask applies) for a new file.
- S3: README documents `python3 -P` for use outside the project root.
