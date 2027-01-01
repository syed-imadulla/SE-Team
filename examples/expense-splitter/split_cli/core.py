"""Amounts, names, shares and balances. Money is always integer paise."""
import re
import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass

MAX_PAISE = 1_000_000_000
MAX_NAME_LENGTH = 30
_MAX_RUPEE_DIGITS = len(str(MAX_PAISE // 100))
_AMOUNT = re.compile(r"([0-9]+)(?:\.([0-9]{1,2}))?")


class InputError(ValueError):
    """An amount or name that breaks the rules."""


@dataclass(frozen=True)
class Expense:
    payer: str
    amount_paise: int
    sharers: tuple[str, ...]


def parse_amount(text: str) -> int:
    match = _AMOUNT.fullmatch(text)
    if match:
        rupees = match[1].lstrip("0")
        # int() fails on very long strings, so bound the length first.
        if len(rupees) <= _MAX_RUPEE_DIGITS:
            paise = int(rupees or "0") * 100 + int((match[2] or "").ljust(2, "0"))
            if 0 < paise <= MAX_PAISE:
                return paise
    raise InputError(f"invalid amount '{text}': use 0.01 to {format_paise(MAX_PAISE)}, "
                     "with at most two decimals")


def format_paise(paise: int) -> str:
    return f"{paise // 100}.{paise % 100:02}"


def normalise_name(text: str) -> str:
    name = " ".join(text.split())
    if not (0 < len(name) <= MAX_NAME_LENGTH and name.isprintable()
            and "," not in name and not name.startswith("-")):
        raise InputError(f"invalid name '{text}': use 1 to {MAX_NAME_LENGTH} printable "
                         "characters, no comma, not starting with '-'")
    return name


def match_key(name: str) -> str:
    return unicodedata.normalize("NFC", name).casefold()


def duplicate_name(names: Sequence[str]) -> str | None:
    seen = set()
    for name in names:
        key = match_key(name)
        if key in seen:
            return name
        seen.add(key)
    return None


def split_shares(amount_paise: int, sharers: Sequence[str]) -> list[int]:
    share, extra = divmod(amount_paise, len(sharers))
    shares = [share] * len(sharers)
    by_name = sorted(range(len(sharers)), key=lambda i: match_key(sharers[i]))
    for i in by_name[:extra]:
        shares[i] += 1
    return shares


def spellings(expenses: Sequence[Expense]) -> dict[str, str]:
    """First recorded spelling of each person, by match key, in order of appearance."""
    first = {}
    for expense in expenses:
        for name in (expense.payer, *expense.sharers):
            first.setdefault(match_key(name), name)
    return first


def balances(expenses: Sequence[Expense]) -> dict[str, int]:
    names = spellings(expenses)
    totals = dict.fromkeys(names.values(), 0)
    for expense in expenses:
        totals[names[match_key(expense.payer)]] += expense.amount_paise
        shares = split_shares(expense.amount_paise, expense.sharers)
        for sharer, share in zip(expense.sharers, shares):
            totals[names[match_key(sharer)]] -= share
    return totals
