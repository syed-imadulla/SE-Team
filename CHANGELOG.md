# Changelog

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
