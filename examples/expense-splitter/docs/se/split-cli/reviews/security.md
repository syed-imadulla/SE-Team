# Security review: split-cli

## Design review

**Verdict: PASS** (0 critical, 0 high). One medium and two low changes are recommended before coding.

**Assets:** integrity of the ledger; the user's other files; the terminal; privacy of names and amounts.
**Actors:** someone who supplies a data file or `--file` path; another local user; the user's own mistake.
**Boundaries:** argv, data file, filesystem (paths, temp file), terminal.

| Boundary / threat | STRIDE | Design answer | Result |
|---|---|---|---|
| Crafted data file: bad JSON, deep nesting, huge integers, FIFO, duplicate keys | T, D | strict `load`, fail closed | reduced |
| Very large data file exhausts memory | D | none | proposed accept |
| Escape or bidi characters in stored names | T, I | `isprintable` on argv and on load; errors escaped | reduced |
| Save interrupted or failed | T, D | exclusive random temp, fsync, `os.replace` | reduced |
| `--file` path resolves differently for load and save | T | none | **S1** |
| Temp file readable by others | I | `fchmod` after create | **S2** |
| Modules planted in the current directory | E | none | **S3** |
| Symlinked data file redirects the write | T | followed by requirement (AC-9.4); the target must load as valid or be missing | proposed accept |
| Who recorded an expense; forged entries by anyone who can write the file | S, R | out of scope (no login) | proposed accept |
| Owner, group, ACLs, hard links lost on replace (0640 may now apply to another group) | I | stated in design | proposed accept |

Accepting is the user's decision; "proposed accept" rows are not yet accepted.

### S1 (medium): a path can load as missing but save over an existing ledger
`design.md`, Safe write step 1 and `load`. With `--file nodir/../expenses.json`, `open` raises `FileNotFoundError`, so `load` returns `[]`. `os.path.realpath` drops `nodir/..`, so `save` replaces the existing `expenses.json` with only the new expense. Confirmed on Python 3.14.4 for both path behaviours (the tool itself does not exist yet). It also contradicts AC-2.6. An empty `--file ""` similarly makes the current directory the target.
**Mitigation:** `save` raises `DataError` when `path` is empty, or when `path` does not exist (`os.stat` raises `FileNotFoundError`) but `os.path.dirname(path) or "."` is not a directory or `target` exists. A dangling symlink still works.
**Requirement (R9):** Given an existing `expenses.json`, when `add` runs with `--file nodir/../expenses.json` or `--file ""`, then exit 1, the file is byte-for-byte unchanged and no file is created.
OWASP A10:2025 (Mishandling of Exceptional Conditions).

### S2 (low): temp file is briefly more open than a private data file
`design.md`, Safe write steps 2-3. With a 0600 data file and umask 022, the temp file exists as 0644 until `fchmod`. Another local user with directory access can open it in that window and read what is written afterwards.
**Mitigation:** create with mode `0o600` when the target exists (then `fchmod` to the old mode); keep `0o666` for a new file.
**Criterion (R9):** the `os.open` call for an existing target passes mode `0o600`.
OWASP A01:2025 (Broken Access Control).

### S3 (low): running from an untrusted directory can execute its code
`requirements.md`, Invocation. `python3 -m` puts the current directory ahead of `PYTHONPATH`, so a planted `split_cli/` or `json.py` there would run.
**Mitigation:** document `PYTHONPATH=<project> python3 -P -m split_cli` for use outside the project root.
**Requirement (docs):** the README invocation for other directories includes `-P`.
OWASP A08:2025 (Software or Data Integrity Failures).

### Checked and not checked
Read: `requirements.md`, `design.md`. Ran: a local probe of `open`, `realpath` and `isprintable`. No code, dependencies or history scan (design only). Code review to confirm: a non-string name in the file gives `DataError`, not a traceback; argparse messages and `DataError` text leak no raw control characters from file content.
**Remaining risk:** the proposed accepts above; concurrent writes (A1) and power loss (A4).

## Code review (uncommitted work on top of dca6e52)

**Verdict: PASS** (0 critical, 0 high, 0 medium, 3 low).

| Mitigation | Implementation | Probe result |
|---|---|---|
| S1 | `split_cli/store.py:83-92` | `nodir/../expenses.json`, `""`, `new.json/` and a symlink to `nodir/../expenses.json` all exit 1; ledger unchanged, no file created |
| S2 | `split_cli/store.py:98` | mode 0600 passed to `os.open` for an existing file (read); a 0600 file stays 0600 after `add` (run) |
| S3 | `README.md:18` | README documents `python3 -P` |

Design-review items: a non-string name gives `DataError` without traceback; control, bidi and surrogate characters from argv or the file are escaped in errors.

### Findings (all optional)
- **Low, `split_cli/core.py:33` and `:45`:** rejected text is echoed at full length. A data file with a 100,000-character name produced about 100 KB on stderr, burying the message. Fix: truncate the echoed text.
- **Low, `split_cli/core.py:43` (conforms to R4):** `isprintable` allows invisible characters. `Ben` plus U+FE0F, and U+3164 alone, are accepted as separate people that look like `Ben` and a blank. It needs deliberate or pasted input; the `New names:` line still appears. Fix, if wanted: a requirement change rejecting default-ignorable characters.
- **Low, `.gitignore:1` (privacy, OWASP A02:2025 Security Misconfiguration):** the default `expenses.json` is not ignored, so running from the project root can lead to names and amounts being committed. Fix: add `expenses.json`.

### Checked and not checked
Read all of `split_cli/`. Ran local probes in a temporary directory (paths, symlink, FIFO, malformed files, escape characters, mode) and `python3 -B -m unittest discover -s tests` (49 tests, OK). Imports are standard library only, with no network modules; there are no third-party dependencies to audit. A keyword search of code, tests, README and the one-commit history showed no secrets.
Not checked: interrupted-save and disk-full behaviour beyond the existing tests; very large files; other platforms or Python versions.
**Remaining risk:** the design review's proposed accepts (still the user's decision), concurrent writes and power loss.
