"""Turn balances into payments."""
from collections.abc import Iterator, Mapping
from typing import NamedTuple

from .core import match_key

# The exact search doubles in cost with each person; 12 stays well within the time target.
EXACT_LIMIT = 12


class Payment(NamedTuple):
    debtor: str
    creditor: str
    amount_paise: int


def settle(balances: Mapping[str, int]) -> list[Payment]:
    """Payments that clear all balances, ordered by debtor then creditor."""
    if sum(balances.values()) or len({match_key(n) for n in balances}) != len(balances):
        raise ValueError("balances need unique names and must sum to zero")
    people = sorted(((name, value) for name, value in balances.items() if value),
                    key=lambda person: match_key(person[0]))
    groups = _zero_sum_groups(people) if len(people) <= EXACT_LIMIT else [people]
    payments = [payment for group in groups for payment in _clear(group)]
    return sorted(payments, key=lambda p: (match_key(p.debtor), match_key(p.creditor)))


def _zero_sum_groups(people: list[tuple[str, int]]) -> list[list[tuple[str, int]]]:
    """Partition people into as many groups summing to zero as possible.

    A group of s people needs s - 1 payments, so more groups means fewer payments.
    """
    size = 1 << len(people)
    total = [0] * size  # balance sum of each subset (bitmask)
    best = [0] * size  # most zero-sum groups that can be closed within the subset
    for mask in range(1, size):
        low = mask & -mask
        total[mask] = total[mask ^ low] + people[low.bit_length() - 1][1]
        best[mask] = max(best[mask ^ bit] for bit in _bits(mask)) + (total[mask] == 0)

    groups = []
    mask = group_end = size - 1
    while mask:
        closes = total[mask] == 0
        mask ^= next(bit for bit in _bits(mask) if best[mask ^ bit] + closes == best[mask])
        if total[mask] == 0:
            members = group_end ^ mask
            groups.append([p for i, p in enumerate(people) if members >> i & 1])
            group_end = mask
    return groups


def _bits(mask: int) -> Iterator[int]:
    """The set bits of mask, lowest first."""
    while mask:
        low = mask & -mask
        yield low
        mask ^= low


def _clear(group: list[tuple[str, int]]) -> list[Payment]:
    """Match debtors to creditors in order; each payment clears at least one of them."""
    debtors = [[name, -value] for name, value in group if value < 0]
    creditors = [[name, value] for name, value in group if value > 0]
    payments = []
    d = c = 0
    while d < len(debtors) and c < len(creditors):
        debtor, creditor = debtors[d], creditors[c]
        paid = min(debtor[1], creditor[1])
        payments.append(Payment(debtor[0], creditor[0], paid))
        debtor[1] -= paid
        creditor[1] -= paid
        d += not debtor[1]
        c += not creditor[1]
    return payments
