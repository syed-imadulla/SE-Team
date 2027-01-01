"""Late-return fines for the college library, in rupees."""

FIRST_RATE_DAYS = 7
FIRST_RATE = 2
LATER_RATE = 5
STUDENT_CAP = 100


def fine(days_late, member_type):
    """Return the fine: an int for "student", a float for "staff".

    Raise ValueError if days_late is not a non-negative int (bools are
    rejected) or member_type is not exactly "student" or "staff".
    """
    if isinstance(days_late, bool) or not isinstance(days_late, int) or days_late < 0:
        raise ValueError(f"days_late must be a non-negative integer: {days_late!r}")
    # A tuple, not a set, so an unhashable value raises ValueError, not TypeError.
    if member_type not in ("student", "staff"):
        raise ValueError(f"unknown member_type: {member_type!r}")

    first_days = min(days_late, FIRST_RATE_DAYS)
    later_days = days_late - first_days
    amount = min(first_days * FIRST_RATE + later_days * LATER_RATE, STUDENT_CAP)
    # Staff pay half the capped amount, left unrounded.
    return amount / 2 if member_type == "staff" else amount
