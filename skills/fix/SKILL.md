---
name: fix
description: Fixes a bug by reproducing it with a failing test, finding the root cause, correcting it and checking for the same mistake elsewhere. Use when the user reports a bug, crash, wrong result or regression.
argument-hint: "[what goes wrong]"
---

# Fix a bug

Report: $ARGUMENTS

If you do not know what happened and what should have happened, ask.

1. **Reproduce.** Run it and see the fault yourself. If you cannot, say what you tried and ask for what is missing. Do not guess a fix.
2. **Choose who works.** Obvious cause, small change, no risk area: do steps 3 to 6 yourself. Otherwise use `se-team:test-author` for step 3, `se-team:developer` for steps 4 and 5, and `se-team:code-reviewer` for step 6. Create `docs/se/fix-<slug>/brief.md` with the report and reproduction steps, and give every agent its path. They cannot see this conversation. If the bug is a security hole, add `se-team:security-engineer`.
3. **Failing test.** It must fail for the reported reason. Run it. When agents are used, lock the tests: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/test_lock.py" lock docs/se/fix-<slug>` and keep the digest.
4. **Root cause.** State it in one sentence, including why it was not caught before. If the code is untested legacy, first add tests that record its present behaviour.
5. **Fix the cause** with the smallest clear change. Search for the same mistake elsewhere. Do not mix in other refactoring.
6. **Prove it.** New test passes, full suite has no new failures, original steps now work. When agents were used, run `test_lock.py verify docs/se/fix-<slug> --digest <digest>` from the same scripts folder, then have the reviewer check.

After two failed attempts, stop, say what was ruled out, and propose the next step.

Report: what was wrong, what changed, how it was proven, and anything similar you found.

In briefs, let each agent use its standard report name in the work folder: `requirements.md`, `test-plan.md`, `reviews/code.md`, `reviews/security.md`, `qa-report.md`, `runbook.md`, `release-report.md`. Agents run in the background, so wait for a report before starting work that depends on it.
