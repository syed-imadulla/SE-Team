---
name: release
description: Checks whether a version is ready to release or hand over, with system testing, independent release testing, rollback planning and a go or no-go recommendation. Use before a release, demo, submission or handover.
argument-hint: "[version or what is being released]"
---

# Release check

Release: $ARGUMENTS

1. Identify the exact version and who receives it. Uncommitted changes mean there is no fixed version yet; tell the user.
2. Find the requirements. If none are written, have `se-team:requirements-engineer` recover them from the docs, the code and the user's answers, then **ask the user to confirm them**. Otherwise you would only prove that the code does what it does.
3. Use the existing work folder under `docs/se/` or create `docs/se/release-<version>/`. Every brief includes its path, the version, and the files to read.
4. If there is no current report for this version: `se-team:qa-engineer` for the running system, and `se-team:security-engineer` if it takes input, stores personal data or is reachable by others.
5. `se-team:operations-engineer` prepares the release steps, rollback and runbook, at a scale that suits the project.
6. Blocking problems go to the user with a proposal. Fix them through the steps in `/se-team:fix`.
7. `se-team:release-tester` runs last, on the final version, in a clean copy. Any later change to the code means running it again.
8. Rerun the deciding commands yourself. Then show: GO, GO WITH CONDITIONS or NO-GO, each unmet or unproven requirement, known problems, the rollback, and a short acceptance test the user can do by hand.

The user makes the decision. Do not tag, push, publish or deploy without an explicit yes to that exact action.

In briefs, let each agent use its standard report name in the work folder: `requirements.md`, `test-plan.md`, `reviews/code.md`, `reviews/security.md`, `qa-report.md`, `runbook.md`, `release-report.md`. Agents run in the background, so wait for a report before starting work that depends on it.
