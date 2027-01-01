"""R1-R6: command line, recording, amounts, names, shares, listing."""
import os
import subprocess
import sys
import unittest

from helpers import ENV, CliCase, doc, exp

FIRST = exp("Asha", 10000, "Asha", "Ben", "Chitra")


class CommandLine(CliCase):
    def test_AC_1_1_usage_errors(self):
        cases = [(), ("frob",), ("add",), ("add", "Asha"), ("add", "Asha", "10"),
                 ("list", "x"), ("settle", "x"), ("ad", "Asha", "1", "Ben")]
        for args in cases:
            with self.subTest(args=args):
                r = self.run_cli(*args)
                self.assertEqual((r.returncode, r.stdout), (2, ""), r.stderr)
                self.assertIn("usage", r.stderr.lower())
                self.assertNotIn("Traceback", r.stderr)
                self.assertEqual(self.snapshot(), {})

    def test_AC_1_2_help_names_commands(self):
        out = self.ok("--help")
        for word in ("add", "list", "settle"):
            self.assertRegex(out, rf"\b{word}\b")

    def test_AC_1_3_interrupt_exits_130_without_traceback(self):
        # Runs the real entry point and raises a real SIGINT at a chosen file operation.
        script = (
            "import os, runpy, signal, sys\n"
            "signal.signal(signal.SIGINT, signal.default_int_handler)\n"
            "step = sys.argv.pop(1)\n"
            "real = getattr(os, step)\n"
            "def interrupt(target, *a, **k):\n"
            "    if step == 'fsync' or str(target).endswith('expenses.json'):\n"
            "        signal.raise_signal(signal.SIGINT)\n"
            "    return real(target, *a, **k)\n"
            "setattr(os, step, interrupt)\n"
            "runpy.run_module('split_cli', run_name='__main__', alter_sys=True)\n")
        add = ("add", "Ben", "30", "Dev")
        cases = [("stat", add), ("fsync", add), ("stat", ("list",)), ("stat", ("settle",))]
        for step, args in cases:
            with self.subTest(step=step, command=args[0]):
                self.fresh()
                self.write(doc(FIRST))
                r = subprocess.run([sys.executable, "-c", script, step, *args], cwd=self.dir,
                                   env=ENV, capture_output=True, text=True, timeout=20)
                self.assertNotIn("Traceback", r.stderr)
                self.assertEqual(r.returncode, 130, r.stderr)
                self.assertEqual(self.read(), doc(FIRST))

    def test_AC_1_4_closed_stderr_leaves_stdout_empty(self):
        cases = [(2, ("add", "Asha", "x", "Ben")), (2, ("add", "A,B", "1", "Ben")),
                 (2, ("frob",)), (1, ("--file", "bad.json", "list"))]
        for code, args in cases:
            with self.subTest(args=args):
                self.fresh()
                self.write("[]", self.dir / "bad.json")
                before = self.snapshot()
                r = self.run_cli(*args, preexec_fn=lambda: os.close(2))
                self.assertEqual((r.returncode, r.stdout), (code, ""))
                self.assertEqual(self.snapshot(), before)


class Record(CliCase):
    def test_AC_2_1_AC_2_2_first_expense(self):
        out = self.ok("add", "Asha", "100", "Asha", "Ben", "Chitra")
        self.assertEqual(out, "Added expense 1: Asha paid 100.00, shared by Asha, Ben, Chitra\n"
                              "Shares: Asha 33.34, Ben 33.33, Chitra 33.33\n"
                              "New names: Asha, Ben, Chitra\n")
        self.assertEqual(self.read(), doc(FIRST))

    def test_AC_2_3_appends_and_reports_only_new_names(self):
        self.write(doc(FIRST))
        lines = self.ok("add", "Ben", "30", "asha", "Dev").splitlines()
        self.assertTrue(lines[0].startswith("Added expense 2: Ben paid 30.00"), lines)
        self.assertEqual(lines[-1], "New names: Dev")
        self.assertEqual(self.read(), doc(FIRST, exp("Ben", 3000, "Asha", "Dev")))

    def test_AC_2_4_no_new_names_line(self):
        self.write(doc(FIRST))
        out = self.ok("add", "Ben", "30", "Asha", "Chitra")
        self.assertEqual(len(out.splitlines()), 2, out)
        self.assertNotIn("New names", out)

    def test_AC_2_5_file_option(self):
        before = self.write(doc(FIRST))
        self.ok("--file", "other.json", "add", "Ben", "30", "Dev")
        self.assertEqual(self.data.read_bytes(), before)
        self.assertEqual(self.read(self.dir / "other.json"), doc(exp("Ben", 3000, "Dev")))

    def test_AC_2_6_missing_directory(self):
        self.rejected(1, "--file", "nodir/e.json", "add", "Asha", "1", "Ben")
        self.assertFalse((self.dir / "nodir").exists())

    def test_AC_9_5_bad_paths_leave_existing_file(self):
        self.write(doc(FIRST))
        for path in ("nodir/../expenses.json", ""):
            with self.subTest(path=path):
                self.rejected(1, "--file", path, "add", "Asha", "1", "Ben")

    def test_AC_8_4_empty_file_option_rejected_by_list_and_settle(self):
        self.write(doc(FIRST))
        for command in ("list", "settle"):
            with self.subTest(command):
                self.rejected(1, "--file", "", command)


class Amounts(CliCase):
    def test_AC_3_1_AC_3_2_exact_paise(self):
        cases = {"100": 10000, "100.5": 10050, "100.05": 10005, "007": 700, "0.29": 29,
                 "0.01": 1, "10000000.00": 1_000_000_000, "0000000000001": 100}
        for text, paise in cases.items():
            with self.subTest(text=text):
                self.fresh()
                self.ok("add", "Asha", text, "Ben")
                got = self.read()["expenses"][0]["amount_paise"]
                self.assertIs(type(got), int)
                self.assertEqual(got, paise)

    def test_AC_3_3_AC_3_4_rejected(self):
        cases = ["0", "0.00", "10000000.01", "-5", "+5", "1.005", "1.000", ".5", "5.",
                 "1,000", "1e3", "NaN", "inf", "abc", "", " 5", "५", "5\n", "9" * 5000]
        for text in cases:
            with self.subTest(text=text[:20]):
                err = self.rejected(2, "add", "Asha", text, "Ben")
                if text.isprintable() and len(text) < 100:
                    self.assertIn(text, err)

    def test_AC_3_5_dash_amount_is_shown(self):
        for text in ("-abc", "--5"):
            with self.subTest(text=text):
                r = self.run_cli("add", "Asha", text, "Ben")
                self.assertEqual((r.returncode, r.stdout), (2, ""), r.stderr)
                self.assertNotIn("Traceback", r.stderr)
                self.assertIn(text, r.stderr)
                self.assertEqual(self.snapshot(), {})


class Names(CliCase):
    def test_AC_4_1_first_spelling_wins(self):
        self.write(doc(exp("Asha", 100, "Asha")))
        out = self.ok("add", "  ASHA ", "10", "asha")
        self.assertEqual(out, "Added expense 2: Asha paid 10.00, shared by Asha\nShares: Asha 10.00\n")
        self.assertEqual(self.read()["expenses"][1], exp("Asha", 1000, "Asha"))

    def test_AC_4_1_payer_spelling_precedes_sharer(self):
        out = self.ok("add", "ASHA", "10", "asha")
        self.assertIn("New names: ASHA\n", out)
        self.assertEqual(self.read(), doc(exp("ASHA", 1000, "ASHA")))

    def test_AC_4_2_AC_4_3_same_person(self):
        cases = [("Mary  Ann", "mary ann", "Mary Ann"),
                 ("Jos\u00e9", "Jose\u0301", "Jos\u00e9"),
                 ("Stra\u00dfe", "STRASSE", "Stra\u00dfe")]
        for first, second, shown in cases:
            with self.subTest(first=first):
                self.fresh()
                self.ok("add", first, "1", first)
                out = self.ok("add", second, "1", second)
                self.assertNotIn("New names", out)
                self.assertEqual(self.read()["expenses"], [exp(shown, 100, shown)] * 2)

    def test_AC_4_4_prefix_is_a_different_person(self):
        out = self.ok("add", "Sam", "1", "Sammy")
        self.assertIn("New names: Sam, Sammy\n", out)

    def test_AC_4_5_thirty_code_points(self):
        for name in ("a" * 30, "\U00010400" * 30, "  " + "b" * 30 + "  "):
            with self.subTest(name=name):
                self.fresh()
                self.ok("add", name, "1", "Ben")
                self.assertEqual(self.read()["expenses"][0]["payer"], name.strip())

    def test_AC_4_6_bad_names_rejected_as_payer_and_sharer(self):
        for name in ("", "   ", "a" * 31, "A,B", "A\x1bB", "-x"):
            with self.subTest(sharer=name):
                err = self.rejected(2, "add", "Asha", "1", "--", name)
                self.assertNotIn("\x1b", err)
            if name != "-x":
                with self.subTest(payer=name):
                    self.rejected(2, "add", name, "1", "Ben")

    def test_AC_4_7_duplicate_sharer(self):
        err = self.rejected(2, "add", "Asha", "1", "Ben", "ben")
        self.assertIn("ben", err.casefold())


class Shares(CliCase):
    def test_AC_5_1_typed_order_extra_paisa_by_name(self):
        out = self.ok("add", "Asha", "100", "Chitra", "Asha", "Ben")
        self.assertEqual(out.splitlines()[1], "Shares: Chitra 33.33, Asha 33.34, Ben 33.33")
        self.assertEqual(self.read()["expenses"][0]["sharers"], ["Chitra", "Asha", "Ben"])

    def test_AC_5_2_fewer_paise_than_sharers(self):
        out = self.ok("add", "Asha", "0.02", "Chitra", "Ben", "Asha")
        self.assertEqual(out.splitlines()[1], "Shares: Chitra 0.00, Ben 0.01, Asha 0.01")

    def test_AC_5_4_payer_not_sharing(self):
        self.ok("add", "Asha", "90", "Ben", "Chitra")
        self.assertEqual(self.ok("settle"), "Ben pays Asha 45.00\nChitra pays Asha 45.00\n")


class Listing(CliCase):
    def test_AC_6_1_in_recorded_order(self):
        self.write(doc(FIRST, exp("Ben", 3000, "Asha", "Dev")))
        self.assertEqual(self.ok("list"),
                         "1. Asha paid 100.00, shared by Asha, Ben, Chitra\n"
                         "2. Ben paid 30.00, shared by Asha, Dev\n")

    def test_AC_4_1_list_uses_first_spelling_of_hand_edited_file(self):
        before = self.write(doc(exp("Asha", 5, "Ben"), exp("BEN", 123450, "asha")))
        self.assertEqual(self.ok("list"), "1. Asha paid 0.05, shared by Ben\n"
                                          "2. Ben paid 1234.50, shared by Asha\n")
        self.assertEqual(self.data.read_bytes(), before)

    def test_AC_6_2_nothing_recorded(self):
        for content in (None, doc()):
            with self.subTest(content=content):
                self.fresh()
                if content:
                    self.write(content)
                before = self.snapshot()
                self.assertEqual(self.ok("list"), "No expenses recorded.\n")
                self.assertEqual(self.snapshot(), before)


if __name__ == "__main__":
    unittest.main()
