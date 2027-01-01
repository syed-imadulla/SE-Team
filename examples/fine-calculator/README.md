# Library
A small Python library tool. Run tests with: python3 -m unittest discover -s tests

Late-return fine in rupees: `from fines import fine`, then `fine(days_late, member_type)`,
where `member_type` is `"student"` or `"staff"`. For example, `fine(8, "student")` returns `19`
and `fine(8, "staff")` returns `9.5`. Invalid input raises `ValueError`.
