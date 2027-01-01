"""R5 and R7: pure share and settlement rules, and settle output."""
import random
import unittest
from functools import lru_cache

from helpers import CliCase, doc, exp, key, mod


def brute_min(amounts):
    """Fewest payments: try every way of clearing the first open balance."""
    @lru_cache(maxsize=None)
    def go(open_):
        if not open_:
            return 0
        first, rest = open_[0], open_[1:]
        best = len(open_)
        for i, other in enumerate(rest):
            if first * other < 0:
                left = rest[:i] + rest[i + 1:]
                if first + other:
                    left += (first + other,)
                best = min(best, 1 + go(tuple(sorted(left))))
        return best
    return go(tuple(sorted(a for a in amounts if a)))


def ledger(rng, people, count):
    """Random expenses as (payer, paise, sharers). Small amounts give zero-sum subgroups."""
    return [(rng.choice(people), rng.choice((1, 100, 200, 300, rng.randint(1, 5000))),
             tuple(rng.sample(people, rng.choice((1, 1, 2, min(3, len(people)))))))
            for _ in range(count)]


def expected_balances(rows):
    out = {}
    for payer, paise, sharers in rows:
        out[payer] = out.get(payer, 0) + paise
        share, extra = divmod(paise, len(sharers))
        for i, name in enumerate(sorted(sharers, key=key)):
            out[name] = out.get(name, 0) - share - (i < extra)
    return out


class SplitShares(unittest.TestCase):
    def test_AC_5_3_sum_spread_and_order_independence(self):
        split = mod("core").split_shares
        rng = random.Random(53)
        names = [f"{'p' if i % 2 else 'P'}{i:02}" for i in range(20)]
        cases = [(t, n) for t in (1, 2, 19, 20, 21, 10 ** 9) for n in (1, 2, 3, 19, 20)]
        cases += [(rng.randint(1, 10 ** 9), rng.randint(1, 20)) for _ in range(300)]
        for total, n in cases:
            with self.subTest(total=total, n=n):
                sharers = rng.sample(names, n)
                shares = split(total, sharers)
                self.assertEqual((len(shares), sum(shares)), (n, total))
                self.assertLessEqual(max(shares) - min(shares), 1)
                got = dict(zip(sharers, shares))
                again = rng.sample(sharers, n)
                self.assertEqual(dict(zip(again, split(total, again))), got)
                low = sorted(sharers, key=key)[:total % n]
                self.assertEqual(got, {s: total // n + (s in low) for s in sharers})


class Settle(unittest.TestCase):
    def check_plan(self, balances):
        """Payments zero every balance, at most k-1, right direction and order."""
        plan = mod("settle").settle(dict(balances))
        left = dict(balances)
        for debtor, creditor, paise in plan:
            self.assertGreater(paise, 0)
            self.assertLess(balances[debtor], 0)
            self.assertGreater(balances[creditor], 0)
            left[debtor] += paise
            left[creditor] -= paise
        self.assertEqual(set(left.values()) - {0}, set(), plan)
        k = sum(1 for v in balances.values() if v)
        self.assertLessEqual(len(plan), max(k - 1, 0))
        order = [(key(d), key(c)) for d, c, _ in plan]
        self.assertEqual(order, sorted(order))
        return plan

    def balances_of(self, rows):
        core = mod("core")
        got = core.balances([core.Expense(*r) for r in rows])
        self.assertEqual(got, expected_balances(rows))
        return got

    def test_AC_7_2_minimum_matches_brute_force(self):
        rng = random.Random(72)
        people = ["asha", "Ben", "chitra", "Dev", "esha", "Farid", "gita"]
        for case in range(400):
            rows = ledger(rng, people[:rng.randint(2, 7)], rng.randint(1, 8))
            with self.subTest(case=case, rows=rows):
                balances = self.balances_of(rows)
                plan = self.check_plan(balances)
                self.assertEqual(len(plan), brute_min(balances.values()))

    def test_AC_7_3_random_ledgers_up_to_twenty(self):
        rng = random.Random(73)
        people = [f"{'n' if i % 3 else 'N'}{i:02}" for i in range(20)]
        seen = set()
        for case in range(300):
            rows = ledger(rng, people[:rng.randint(2, 20)], rng.randint(1, 30))
            with self.subTest(case=case):
                balances = self.balances_of(rows)
                seen.add(sum(1 for v in balances.values() if v))
                self.check_plan(balances)
        self.assertTrue({12, 13} <= seen, seen)

    def test_AC_7_3_built_k_12_13_20(self):
        for k in (12, 13, 20):
            with self.subTest(k=k):
                values = [-1] * (k - 1) + [k - 1]
                self.check_plan({f"p{i:02}": v for i, v in enumerate(values)})

    def test_AC_7_2_minimum_at_twelve(self):
        balances = {}
        for i, amount in enumerate((100, 211, 433, 877, 1759, 3527)):
            # keys interleaved so that greedy in key order does not pair them by luck
            balances[f"a{i}"] = amount
            balances[f"z{5 - i}"] = -amount
        self.assertEqual(len(self.check_plan(balances)), 6)


class SettleCommand(CliCase):
    def test_AC_7_1_minimum_not_greedy(self):
        for args in (("Asha", "3", "Dev"), ("Asha", "3", "Esha"), ("Bala", "4", "Chitra")):
            self.ok("add", *args)
        self.assertEqual(self.ok("settle"),
                         "Chitra pays Bala 4.00\nDev pays Asha 3.00\nEsha pays Asha 3.00\n")

    def test_AC_7_4_nothing_to_settle(self):
        zero = doc(exp("Asha", 100, "Ben"), exp("Ben", 100, "Asha"), exp("Dev", 5, "Dev"))
        for content in (None, doc(), zero):
            with self.subTest(content=content):
                self.fresh()
                if content:
                    self.write(content)
                before = self.snapshot()
                self.assertEqual(self.ok("settle"), "Nothing to settle.\n")
                self.assertEqual(self.snapshot(), before)

    def test_AC_7_5_identical_across_hash_seeds(self):
        names = [f"p{i:02}" for i in range(20)]
        rows = ledger(random.Random(75), names, 60)
        self.write(doc(*[exp(p, a, *s) for p, a, s in rows]))
        outs = [self.ok("settle", env={"PYTHONHASHSEED": s}) for s in ("1", "2", "999")]
        self.assertIn(" pays ", outs[0])
        self.assertEqual(outs, [outs[0]] * 3)


if __name__ == "__main__":
    unittest.main()
