# Changelog

## 0.3.3 (2027-01-01)
- **Bolder website and logo.** Every section has its own solid colour. Yellow means Decide, teal means Build and coral means Ship, in the logo and across the page.
- Fonts on the website: Chakra Petch and IBM Plex, both under the SIL Open Font License.

## 0.3.2 (2027-01-01)
- **New website**: [syed-imadulla.github.io/SE-Team](https://syed-imadulla.github.io/SE-Team/), with a small game where you try to catch an AI cheating on its tests.
- **New logo, favicon and plugin icon**: an S made of three stripes, for plan, prove and ship.

## 0.3.1 (2027-01-01)
- **The repository is now called SE-Team.** All links and install commands use the new name. Old links still redirect.
- **Requirements must name the supported versions and systems.** The expense splitter only runs on Python 3.14, because that was the version on the machine that built it. Our automatic checks failed on 3.13 and showed us.
- The automatic checks now run that example on Python 3.14.

## 0.3.0 (2027-01-01)
Every agent and every command has now been run live. The trials found two faults, both fixed.

- **Progress is saved at every step.** In the first Full trial the progress file was written only at the start and the end, so an interrupted build could not have resumed properly. A build stopped at Gate 1 has since been finished by a new session.
- **Agents no longer write project files through the shell**, where the file guard can't see them. Several did in the Full trial. No test was altered, because the test lock checks that separately.
- **Resuming checks the facts**: the saved status is compared with the reports, the tests and Git before work continues.
- **Second worked example**: an expense splitter built with the whole team, in `examples/expense-splitter/`.
- **Evidence table updated** with the new trials, including what they cost.

## 0.2.0 (2027-01-01)
First public version.

- **One public repository**, installable with two commands in Claude Code.
- **Docs**: README, install guide, prompts, course map, sources, security and contributing guides.
- **Worked example**: the real output of two trial runs, in `examples/fine-calculator/`.
- **`doctor.py`** checks that the plugin is complete and that the file guard blocks and allows the right files.
- **Checks on every push**: plugin tests, doctor and the example's own tests on Linux, macOS and Windows.

Fixed after the trial runs:

- The lead couldn't read its status template or course list, because they sat outside the user's project. Both are now inside the skill.
- A brief could rename an agent's report. Report names are now fixed in every command.
- The guard stopped reviewers from writing scratch files in the temp folder. That is now allowed.

## 0.1.0 (2027-01-01)
Local version, not published: ten agents, four commands, the file guard, the test lock and the trace check.
