# Security Policy

## Supported Versions

| Version | Supported |
|---|---|
| 0.3.x | ✅ Yes |
| < 0.3 | ❌ No |

## Reporting a Vulnerability

**Please do not open a public GitHub issue for security problems.**

Use the repository's **Security** tab → **Report a vulnerability** if it is available, or contact the maintainer through [their GitHub profile](https://github.com/syed-imadulla). Include what you found, the steps to reproduce it, and the impact you think it has.

## Scope

- **The file guard** (`scripts/path_guard.py`): a way for an agent to write a file its role shouldn't, using Claude's editing tools
- **The test lock** (`scripts/test_lock.py`): a changed test that isn't reported
- **The scripts**: anything that makes them run code, or write outside the work folder
- **Instruction hijacking**: text in a project file or web page that makes an agent ignore its rules

Out of scope: what your AI provider does with the code you send it, and bugs in software the agents write for you. Open a normal issue for agents that behave badly.

## What SE Team Does (and Does Not) Do

**It does:**

- run inside Claude Code, as instructions plus four small Python scripts and a shared helper
- install **one hook**. Before Claude edits a file, it runs `path_guard.py`, which reads the agent's name and the file path. It acts only on this plugin's own agents and ignores everything else
- write reports to `docs/se/<task>/` in your project
- let some agents run commands and search the web, under your normal Claude Code permissions

**It does not:**

- send anything over the network from its own scripts
- include MCP servers, telemetry, analytics or background processes
- deploy, push, publish or delete anything without asking you. This is an instruction to the agents, not a technical lock, so keep Claude Code's permission prompts on

## Known limits

- **The guard covers Claude's editing tools, not the shell.** An agent that can run commands could still change a file that way, and in our first Full trial several did. Agents are now told to use only the editing tools, and followed that in the next trial, but it is an instruction, not a lock. The test lock finds this for test files. For other files, read the diff.
- **If `python3` is missing, the guard doesn't run**, and edits go through as usual. Run `python3 scripts/doctor.py` to check.
- **The security engineer is an AI reviewer.** It can miss things. Don't treat its PASS as a security audit.

**Your part:** read the agents and scripts before you install, as you should for any plugin. Don't use it on code your organisation hasn't approved for AI tools.
