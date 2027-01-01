# Installing SE Team

SE Team is a plugin for [Claude Code](https://code.claude.com/docs). You need Claude Code and Python 3.8 or newer, available as `python3`. Git is recommended, because the reviewers work from a diff.

## Install

Inside Claude Code:

```text
/plugin marketplace add syed-imadulla/software-engg-
/plugin install se-team@se-team-marketplace
```

Or in a terminal:

```bash
claude plugin marketplace add syed-imadulla/software-engg-
claude plugin install se-team@se-team-marketplace
```

Then start a **new** session in your project folder and type `/se-team:build`.

## Try it without installing

```bash
git clone https://github.com/syed-imadulla/software-engg-.git
cd your-project
claude --plugin-dir /path/to/software-engg-
```

It loads for that session only.

## Check it

```bash
claude plugin list
```

You should see `se-team@se-team-marketplace` with the status *enabled*. From a clone, `python3 scripts/doctor.py` also tests the file guard.

## Update

```bash
claude plugin marketplace update se-team-marketplace
claude plugin update se-team@se-team-marketplace
```

## Remove

```bash
claude plugin uninstall se-team@se-team-marketplace
```

Removing the marketplace also uninstalls the plugin. Your projects and their `docs/se/` folders are not touched.

## Troubleshooting

| Problem | Try this |
|---|---|
| The commands don't appear | Start a new session. An open one doesn't load a plugin you just installed |
| Permission prompts keep appearing | That's Claude Code asking before it runs commands. Read each one, then allow the ones you trust |
| It stops halfway | You may have reached your usage limit. Progress is saved in `docs/se/`. Later, open the same folder and say *"continue the unfinished se-team build"* |
| An agent says a file is blocked | The guard is working. That file belongs to another agent |
| The guard never blocks anything | Check that `python3 --version` works in your terminal |
| A small job uses too many agents | Say so: *"use the Small route"* |

Other apps, such as ChatGPT, can't load Claude Code agents. Use the [single prompt](PROMPTS.md#without-the-plugin) there.
