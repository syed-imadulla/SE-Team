# Security report: fine calculator 1.0

Commit: `3acc72949c5db743d71f5f383609105968f51899` (3acc729). Date: 2027-01-01.

## Verdict: PASS

No critical, high or medium findings in what was checked. Two low findings, neither blocking the release.

## Threats

The likely abuser is a member who wants a smaller fine. The function cannot know who is calling or whether its inputs are true, so the trust boundary is in the developer's application.

| Threat | Where | Handling proposed |
|---|---|---|
| Borrower claims `"staff"` to halve the fine, or understates `days_late` | Caller's application | Transfer to the developer: take both from library records on the server, never from the borrower's request (caller note 1) |
| Hostile value reaches `fine()` | `fines.py:17-21` | Type, sign and member checks; see probes below |
| Hostile value comes back in an error message | `fines.py:18,21` | Findings 1 and 2 |
| Stalling the call with a huge number | `fines.py:23-25` | No loop; `10**5000` returned at once |

## Findings

### 1. Low: error messages repeat the whole input
`fines.py:18` and `fines.py:21`. OWASP A10:2025 (Mishandling of Exceptional Conditions).

- **Abuse:** a 10,000,000-character string as `days_late` or `member_type` produced a message of about 10,000,000 characters. Markup such as `<script>` is also not escaped by `repr`.
- **Impact:** only if the application passes raw user input and then logs or displays the message: bloated logs, or script injection in a web page. Newlines are escaped by `repr`, so a string value did not forge a log line.
- **Fix:** truncate the value or report only its type. Or the developer limits input size and escapes messages on display.

### 2. Low: a very large negative number gives an unintended message
`fines.py:18`. OWASP A10:2025.

- **Behaviour:** `fine(-10**5000, "student")` raises `ValueError`, but the text is Python's integer-to-string digit limit error. It still rejects the input.
- **Impact:** a confusing log entry. The code review had noted this; requirement assumption A2 leaves message wording free.
- **Fix:** optional, the same change as finding 1.

## Observations, not findings

These need a caller who can already construct Python objects, and so can run code anyway. Assumption A6 leaves `int` and `str` subclasses unspecified.

- An `int` subclass with overridden comparisons, value -50, returned `-100`.
- An object whose `__eq__` always returns true was accepted as a member type and got the staff rate.
- An object whose `__repr__` raises made that exception escape in place of `ValueError`.

Ordinary values from forms, JSON or a database are not affected by these three.

## Notes for the developer calling the function

1. Decide `member_type` and `days_late` from the library's own records.
2. Convert form text to `int` yourself, and limit its length first.
3. Do not show `ValueError` text to end users without escaping and truncating it.

## Checked

- Read `fines.py`, `README.md`, the requirements, tests and the other files under `docs/se/fine-calculator/`.
- Probes of `fine()` with `python3 -B` (Python 3.14.4): negative, bool, float, NaN, string, `None`, list, huge integers, 10 MB strings, newline, and the three custom objects above.
- `python3 -B -m unittest discover -s tests`: 37 tests, OK.
- Secrets and personal data: tracked files, and both commits (`fe291b8`, `3acc729`) with a pattern search of the history for passwords, tokens, keys, email addresses, 10-digit numbers and home paths: no matches in file changes. Commit author and committer are `t <t@example.com>`, a placeholder address. Reflog shows only these two commits; `git fsck --unreachable --no-reflogs` listed nothing.
- `fines.py` imports nothing.

## Not checked

- The developer's application, which does not exist in this repository.
- Other Python versions. No dedicated secret scanner, linter or dependency audit was run (there are no dependencies).
- Remotes, hosting settings and how the library will be delivered.

## Remaining risk

The amount is only as trustworthy as the two inputs the caller supplies. If the repository folder is copied as it is, it also carries the untracked, ignored `__pycache__/` and the internal `docs/` folder; hand over a clean clone or `git archive` if that is not wanted.
