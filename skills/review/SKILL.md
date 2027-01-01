---
name: review
description: Gets independent code and security reviews of current changes, a branch or named files, and merges them into one ranked list. Use when the user asks the engineering team to check or review code.
argument-hint: "[files, branch or blank for current changes]"
---

# Independent review

Target: $ARGUMENTS (if blank: uncommitted changes, or else the current branch against its base)

1. Fix the exact target: the diff command or file list. If it is empty, say so and stop.
2. Find the intent: linked requirements in `docs/se/`, commit messages, or ask in one question. A review without intent can only check style.
3. Make or reuse a work folder `docs/se/review-<slug>/`. Start `se-team:code-reviewer`. Start `se-team:security-engineer` alongside it if the change touches external input, login, permissions, personal data, files, secrets, dependencies or configuration. Give both the same target, the intent and the path. Add no opinions of your own.
4. Check every blocker, major, critical and high finding yourself in the code. Drop those that do not hold, and say you dropped them.
5. Merge duplicates. Report the verdict, findings by severity with `file:line`, consequence and fix, then what nobody checked.

Do not change code. Ask which findings to fix.

In briefs, let each agent use its standard report name in the work folder: `requirements.md`, `test-plan.md`, `reviews/code.md`, `reviews/security.md`, `qa-report.md`, `runbook.md`, `release-report.md`. Agents run in the background, so wait for a report before starting work that depends on it.
