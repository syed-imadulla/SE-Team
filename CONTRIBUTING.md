# Contributing to SE Team

Thanks for helping. Every change is judged on two things: does it make the software better, and is it worth the extra time and tokens?

## Ground rules

- **The maker never approves the work.** No agent reviews something it wrote.
- **No claim without evidence.** Agents report commands and results. The docs say what was measured and what wasn't.
- **No new agent without a reason.** Show a job the current ten can't do. More agents cost more and don't automatically give better code.
- **The user decides.** Nothing is deployed, pushed, published or deleted without a clear yes.
- **Standard library only** for the scripts (Python 3.8+), with no network access.

## Layout

```text
.claude-plugin/        plugin.json (the version lives here) and marketplace.json
agents/                one file per specialist
skills/
├── build/             the main workflow: routes, phases, gates
├── fix/               bug fixing
├── review/            independent code and security review
└── release/           go or no-go before a release
hooks/hooks.json       runs the file guard before every edit
scripts/
├── path_guard.py      which agent may write which files
├── test_lock.py       fingerprints the tests, then finds any change
├── trace.py           checks that each criterion is named in a test
├── doctor.py          checks the installation
└── common.py          finds the project folder and recognises test files
tests/                 tests for the scripts, agent files and links
examples/              real output from a trial run
docs/                  install guide, prompts, course map, sources, and the website (index.html)
```

## Common changes

**Change an agent.** Keep its parts in order: question, failure it hunts, procedure, output, "done when". The closing section, *Working with the team*, is the same in all ten, so change it everywhere or nowhere.

**Add an agent.** Add the file, give it a rule in `path_guard.py` and add it to `doctor.py`. A test fails if an agent has no rule. Then say in `skills/build/SKILL.md` when it should be used.

**Change what an agent may write.** Edit the groups at the top of `path_guard.py`, and add one allowed path and one blocked path to the tests.

**Recognise a new kind of test file.** Edit `TEST_DIRS` or `TEST_FILE` in `common.py`, and add a test.

## Before you open a pull request

```bash
python3 -m unittest discover -s tests
python3 scripts/doctor.py
claude plugin validate . --strict
```

The validator doesn't check agent settings, so the tests do. If you changed an agent or a command, run it once on a small project and say what happened. Tests can't tell you whether an agent behaves well.

**Release a version.** Change `version` in `.claude-plugin/plugin.json` (the only place) and add a CHANGELOG entry.

## Reporting problems

Open an issue and pick the closest template. Security problems: see [SECURITY.md](SECURITY.md).
