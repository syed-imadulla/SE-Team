"""Tests for fines.fine, derived from docs/se/fine-calculator/requirements.md."""

import subprocess
import sys
import unittest
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def fine(*args, **kwargs):
    # Imported per call so that every test reports its own result while
    # fines.py does not exist.
    from fines import fine as real_fine

    return real_fine(*args, **kwargs)


class ExactAmount(unittest.TestCase):
    def assert_amount(self, actual, expected):
        """Equal value and exact type (7 == 7.0, so value alone is not enough)."""
        self.assertIs(type(actual), type(expected))
        self.assertEqual(actual, expected)


class StudentFineTests(ExactAmount):
    """R1"""

    def test_AC_1_1_not_late_is_zero(self):
        self.assert_amount(fine(0, "student"), 0)

    def test_AC_1_2_one_day(self):
        self.assert_amount(fine(1, "student"), 2)

    def test_AC_1_3_last_day_of_first_rate(self):
        self.assert_amount(fine(7, "student"), 14)

    def test_AC_1_4_first_day_of_second_rate(self):
        self.assert_amount(fine(8, "student"), 19)

    def test_AC_1_5_last_day_below_cap(self):
        self.assert_amount(fine(24, "student"), 99)

    def test_AC_1_6_first_day_of_cap(self):
        self.assert_amount(fine(25, "student"), 100)

    def test_AC_1_7_far_beyond_cap(self):
        self.assert_amount(fine(1000, "student"), 100)

    def test_AC_1_8_result_type_is_int(self):
        self.assertIs(type(fine(8, "student")), int)

    def test_R1_every_day_from_0_to_40(self):
        total = 0
        for day in range(41):
            if day:
                total += 2 if day <= 7 else 5
            with self.subTest(days_late=day):
                self.assert_amount(fine(day, "student"), min(total, 100))


class StaffFineTests(ExactAmount):
    """R2"""

    def test_AC_2_1_not_late_is_zero(self):
        self.assert_amount(fine(0, "staff"), 0.0)

    def test_AC_2_2_one_day(self):
        self.assert_amount(fine(1, "staff"), 1.0)

    def test_AC_2_3_last_day_of_first_rate(self):
        self.assert_amount(fine(7, "staff"), 7.0)

    def test_AC_2_4_odd_student_amount_is_not_rounded(self):
        self.assert_amount(fine(8, "staff"), 9.5)

    def test_AC_2_5_last_day_below_cap(self):
        self.assert_amount(fine(24, "staff"), 49.5)

    def test_AC_2_6_first_day_of_cap(self):
        self.assert_amount(fine(25, "staff"), 50.0)

    def test_AC_2_7_far_beyond_cap(self):
        self.assert_amount(fine(1000, "staff"), 50.0)

    def test_AC_2_8_whole_result_type_is_float(self):
        self.assertIs(type(fine(7, "staff")), float)

    def test_R2_every_day_from_0_to_40(self):
        total = 0
        for day in range(41):
            if day:
                total += 2 if day <= 7 else 5
            with self.subTest(days_late=day):
                self.assert_amount(fine(day, "staff"), min(total, 100) / 2)


class InterfaceTests(ExactAmount):
    """R3"""

    def test_AC_3_1_keyword_arguments(self):
        self.assert_amount(fine(member_type="student", days_late=8), 19)


class InvalidDaysTests(unittest.TestCase):
    """R4"""

    def assert_rejected(self, days_late, member_type="student"):
        with self.assertRaises(ValueError):
            fine(days_late, member_type)

    def test_AC_4_1_negative_boundary(self):
        self.assert_rejected(-1)

    def test_AC_4_2_negative_for_staff(self):
        self.assert_rejected(-1, "staff")

    def test_AC_4_3_fractional_float(self):
        self.assert_rejected(2.5)

    def test_AC_4_4_whole_float(self):
        self.assert_rejected(3.0)

    def test_AC_4_5_true(self):
        self.assert_rejected(True)

    def test_AC_4_6_false(self):
        self.assert_rejected(False)

    def test_AC_4_7_numeric_string(self):
        self.assert_rejected("3")

    def test_AC_4_8_none(self):
        self.assert_rejected(None)

    def test_R4_other_invalid_days_for_both_member_types(self):
        values = (
            -(10**12), -0.5, -0.0, float("nan"), float("inf"),
            True, False, 3.0, "3", "", None, [], Decimal("3"), Fraction(3, 1),
        )
        for member_type in ("student", "staff"):
            for value in values:
                with self.subTest(days_late=value, member_type=member_type):
                    self.assert_rejected(value, member_type)


class UnknownMemberTypeTests(unittest.TestCase):
    """R5"""

    def assert_rejected(self, member_type, days_late=3):
        with self.assertRaises(ValueError):
            fine(days_late, member_type)

    def test_AC_5_1_unknown_name(self):
        self.assert_rejected("faculty")

    def test_AC_5_2_different_case(self):
        self.assert_rejected("Student")

    def test_AC_5_3_surrounding_space(self):
        self.assert_rejected(" staff")

    def test_AC_5_4_empty_string(self):
        self.assert_rejected("")

    def test_AC_5_5_none(self):
        self.assert_rejected(None)

    def test_AC_5_6_unknown_type_when_not_late(self):
        self.assert_rejected("faculty", days_late=0)

    def test_AC_5_7_unhashable_value(self):
        self.assert_rejected([])


class NonFunctionalTests(unittest.TestCase):
    def run_python(self, *args):
        return subprocess.run(
            [sys.executable, *args],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )

    def test_AC_6_1_huge_days_late_returns_within_1_second(self):
        # R6. Run in a child process so a day-by-day loop is killed by the
        # timeout instead of hanging the suite. Only the call is timed.
        code = (
            "import sys, time; sys.path.insert(0, '.'); from fines import fine; "
            "start = time.perf_counter(); fine(10**12, 'student'); "
            "print(time.perf_counter() - start)"
        )
        result = self.run_python("-B", "-c", code)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertLess(float(result.stdout), 1.0)

    def test_AC_7_1_imports_with_standard_library_only(self):
        # R7
        code = (
            "import sys; sys.path.insert(0, '.'); "
            "from fines import fine; fine(8, 'staff')"
        )
        result = self.run_python("-I", "-S", "-c", code)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
