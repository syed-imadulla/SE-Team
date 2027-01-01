"""Command line: arguments, output text and exit codes."""
import argparse
import os
import sys

from . import core, store
from .settle import settle

EXIT_DATA = 1
EXIT_USAGE = 2
EXIT_INTERRUPTED = 130


class _Parser(argparse.ArgumentParser):
    # Set where "-abc" must reach validation, to be shown, rather than pass for an option.
    dash_values = False

    def __init__(self, **kwargs):
        # Overrides, not extra arguments: argparse itself passes color to subparsers.
        super().__init__(**{**kwargs, "allow_abbrev": False, "color": False})

    def error(self, message):
        super().error(_printable(message))

    def _parse_optional(self, arg_string):
        option = arg_string.partition("=")[0]
        if self.dash_values and option not in self._option_string_actions:
            return None  # a positional value
        return super()._parse_optional(arg_string)


def main(argv: list[str] | None = None) -> int:
    if sys.stderr is None:  # closed: errors would otherwise be printed on stdout
        sys.stderr = open(os.devnull, "w")
    args = _parser().parse_args(argv)
    if sys.stdout is not None:
        sys.stdout.reconfigure(errors="backslashreplace")
    try:
        args.run(args)
    except KeyboardInterrupt:
        return EXIT_INTERRUPTED
    except core.InputError as error:
        return _fail(str(error), EXIT_USAGE)
    except store.DataError as error:
        return _fail(str(error), EXIT_DATA)
    except OSError as error:  # only stdout: store reports its own failures as DataError
        _discard_stdout()
        return _fail(f"cannot write output: {error.strerror}", EXIT_DATA)
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = _Parser(prog="split_cli", description="Split shared expenses.")
    parser.add_argument("--file", default="expenses.json",
                        help="data file (default: ./expenses.json)")
    commands = parser.add_subparsers(metavar="COMMAND", required=True)

    add = commands.add_parser("add", help="record an expense")
    add.dash_values = True
    add.add_argument("payer", metavar="PAYER")
    add.add_argument("amount", metavar="AMOUNT", help="rupees, such as 100 or 12.50")
    add.add_argument("sharers", metavar="SHARER", nargs="+")
    add.set_defaults(run=_add)

    commands.add_parser("list", help="show recorded expenses").set_defaults(run=_list)
    commands.add_parser("settle", help="show who pays whom").set_defaults(run=_settle)
    return parser


def _add(args: argparse.Namespace) -> None:
    amount = core.parse_amount(args.amount)
    payer = core.normalise_name(args.payer)
    sharers = tuple(core.normalise_name(s) for s in args.sharers)
    duplicate = core.duplicate_name(sharers)
    if duplicate is not None:
        raise core.InputError(f"duplicate sharer '{duplicate}'")

    expenses = store.load(args.file)
    typed = core.Expense(payer, amount, sharers)
    known = core.spellings(expenses)
    names = core.spellings([*expenses, typed])
    expense = _respell(typed, names)
    store.save(args.file, [*expenses, expense])

    new_names = [name for key, name in names.items() if key not in known]
    lines = _report(len(expenses) + 1, expense, new_names)
    try:
        _print(lines)
    except OSError:
        # Already saved: a failure status would invite a retry that records it twice.
        _discard_stdout()


def _report(number: int, expense: core.Expense, new_names: list[str]) -> list[str]:
    shares = core.split_shares(expense.amount_paise, expense.sharers)
    lines = [
        f"Added expense {number}: {_describe(expense)}",
        "Shares: " + ", ".join(f"{name} {core.format_paise(share)}"
                               for name, share in zip(expense.sharers, shares)),
    ]
    if new_names:
        lines.append("New names: " + ", ".join(new_names))
    return lines


def _list(args: argparse.Namespace) -> None:
    expenses = store.load(args.file)
    names = core.spellings(expenses)
    lines = [f"{number}. {_describe(_respell(expense, names))}"
             for number, expense in enumerate(expenses, 1)]
    _print(lines or ["No expenses recorded."])


def _settle(args: argparse.Namespace) -> None:
    payments = settle(core.balances(store.load(args.file)))
    lines = [f"{p.debtor} pays {p.creditor} {core.format_paise(p.amount_paise)}"
             for p in payments]
    _print(lines or ["Nothing to settle."])


def _respell(expense: core.Expense, names: dict[str, str]) -> core.Expense:
    return core.Expense(names[core.match_key(expense.payer)], expense.amount_paise,
                        tuple(names[core.match_key(s)] for s in expense.sharers))


def _describe(expense: core.Expense) -> str:
    return (f"{expense.payer} paid {core.format_paise(expense.amount_paise)}, "
            f"shared by {', '.join(expense.sharers)}")


def _print(lines: list[str]) -> None:
    print("\n".join(lines), flush=True)


def _discard_stdout() -> None:
    """Send what is still buffered nowhere, so that exiting does not fail again."""
    devnull = os.open(os.devnull, os.O_WRONLY)
    os.dup2(devnull, 1)
    os.close(devnull)


def _printable(text: str) -> str:
    return "".join(c if c.isprintable() else repr(c)[1:-1] for c in text)


def _fail(message: str, status: int) -> int:
    print(f"error: {_printable(message)}", file=sys.stderr)
    return status
