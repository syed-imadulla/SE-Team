# Release 1.0: fine calculator

Source: commit `3acc72949c5db743d71f5f383609105968f51899`. Handed to the college library's developer. We deploy nothing.

**Rehearsal status (2027-01-01, Python 3.14.4, Git 2.53.0):**

- Run: the `git archive` command (writing to a scratch folder; two builds gave the same SHA-256, `412f31bbc38988639c76a81ff3828cd6a04ca65709113a8686017096ed93d0b0`), and the two `python3` checks, in the repository rather than an extracted archive.
- **Not rehearsed:** writing and checking the `.sha256` file, reading the commit ID, extracting the archive, running the checks from the extracted copy, and rollback. Extraction and archive reading were blocked by permissions in the rehearsal session. Run all the Verify steps before sending.

## Hand over (sender)

Run from the repository root. `OUT` must be an empty folder outside the repository.

```sh
OUT="$(mktemp -d)"
git archive --format=tar.gz --prefix=fine-calculator-1.0/ -o "$OUT/fine-calculator-1.0.tar.gz" 3acc72949c5db743d71f5f383609105968f51899
(cd "$OUT" && sha256sum fine-calculator-1.0.tar.gz > fine-calculator-1.0.tar.gz.sha256)
cat "$OUT/fine-calculator-1.0.tar.gz.sha256"; echo "$OUT"
```

Before sending, run the receiver's checks below on these two files. Then send both files, and give the checksum and commit ID by a separate message so the receiver can compare. Keep a copy of both files. Send that same archive again if asked; do not rebuild it, because another Git or gzip version may give a different checksum.

The archive is the whole commit, so it includes the internal notes in `docs/se/` (brief, requirements, review, status, test plan, test lock). Check that you are happy to share them. This file is not in the commit; send it alongside.

## Verify (receiver)

In the folder holding the two files. `fine-calculator-1.0/` must not already exist.

```sh
sha256sum -c fine-calculator-1.0.tar.gz.sha256
gzip -dc fine-calculator-1.0.tar.gz | git get-tar-commit-id   # needs Git; expect 3acc729...
tar -xzf fine-calculator-1.0.tar.gz
cd fine-calculator-1.0
python3 -B -m unittest discover -s tests                      # expect: Ran 37 tests, OK
python3 -B -c 'from fines import fine; print(fine(8, "student"), fine(8, "staff"), fine(25, "student"))'   # expect: 19 9.5 100
```

Stop and do not use the release if any step fails or differs.

## Rollback

This is the first version, so there is no earlier release to return to. Rolling back means removing it:

1. Remove the `fine` import and calls from your code, and go back to however fines were worked out before (for example, by hand).
2. Delete `fines.py` from wherever you copied it, and restart any program that had imported it.

The function stores nothing, so there is no data to restore. Fines already charged using it are not corrected by removing it; recheck those by hand. Not rehearsed: we do not have the receiver's program.

## Runbook

- **Start / stop:** none. It is a function, not a service. Put `fines.py` where your program can import it.
- **Use:** `fine(days_late, member_type)`, with `member_type` `"student"` or `"staff"`. You compute `days_late` (whole days, no holiday or grace rules).
- **Check:** the two `python3` commands under Verify.
- **Monitoring:** the function logs and alerts nothing. A wrong amount raises no error, so it shows only if someone checks it. Log `ValueError` in your program, and spot-check some charged fines against the rules: Rs 2 a day for days 1 to 7, then Rs 5 a day, capped at Rs 100; staff pay half.

When it fails, look first at:

1. `ValueError`: the arguments. `days_late` must be a non-negative `int` (not `"3"`, `3.0`, `True` or a negative number from a not-yet-due date). `member_type` must match exactly, lower case, no spaces. Take both from library records, not from the borrower's request. The error text repeats the input, so shorten and escape it before showing it to anyone.
2. Wrong amount: the `days_late` your program computed, then whether the rates or cap have changed (constants at the top of `fines.py`).
3. `ModuleNotFoundError` or odd behaviour: which file was imported (`python3 -c 'import fines; print(fines.__file__)'`). Compare it with the one in the archive.

Report faults to the sender with the inputs, the expected and actual result, and the commit ID. A fix ships as a new version (1.0.1); the 1.0 archive is never changed.

## Missing for a handover (noted, not added)

- **Version marker:** no tag, `__version__` or changelog. "1.0" exists only in the archive name and this file.
- **Licence:** none. The college has no stated permission to use or change the code; settle this before sending.
- **Supported Python versions:** not declared. Only 3.14.4 has been used.
- **Contact and support:** no named maintainer.

## Known debt

From the review (`review.md`), neither affects results: the AC-7.1 test writes `__pycache__/` even with `-B`, and one test comment is out of date.

Left out on purpose: CI, packaging, lint and type checks, dependency audit (no third-party dependencies), staged rollout.
