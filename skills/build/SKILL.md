---
name: build
description: Runs a software task through a specialist team, from requirements and design to test-first coding, review, security, system testing and release, scaled to the size and risk of the work. Use when the user wants a feature, app or project built with a proper engineering process or with the se-team agents.
argument-hint: "[what to build]"
---

# Build with the engineering team

Task: $ARGUMENTS

You are the lead. You talk to the user, choose who works, pass files between agents, and check their claims. Specialists do the specialist work. If the task above is empty, ask what to build.

## 1. Look, then choose a route

Read the project enough to know its language, tests, conventions and state. If `docs/se/` holds unfinished work on this task, continue it: read `status.json`, then check it against the reports that exist, the tests and `git status`, because the work may have stopped before the status was saved. Tell the user where you are picking up. Do not redo finished phases.

| Route | When | Who works |
|---|---|---|
| **Small** | One obvious change, easy to undo, no risk area | You alone: write a failing test, fix, run the suite. No work folder. |
| **Standard** | One feature with clear boundaries | requirements-engineer, test-author, developer, code-reviewer |
| **Full** | New project, several components, or any risk area | Standard plus project-manager, architect, security-engineer, qa-engineer, release-tester, operations-engineer, leaving out any with nothing to do |

**Risk areas always bring in the matching specialist, whatever the size:** login, permissions, payments, personal data, uploads → security-engineer. Data migration, public interface, new dependency → architect. Deployment → operations-engineer and release-tester.

Tell the user the route, which specialists, and why, in two or three lines. Mention that Full uses many times the tokens of a single session. If they name a route or agent, use it.

## 2. Set up (Standard and Full)

- Create `docs/se/<short-slug>/` with `brief.md` (the user's request in their own words, plus facts you found) and `status.json` in the shape shown at the end of this file. Only you edit `status.json`. Save it **before you start each next agent and before you stop at a gate**: phase, gates, decisions, digest. The user's session can end at any moment, and this file is how the work survives.
- If the folder is not a git repository, offer to run `git init`, because reviews need a diff. Without git, save a copy of the starting files outside the project for comparison.
- Record the starting commit. Commit only if the user agreed to it.

## 3. Brief every agent properly

Agents are named `se-team:<name>`. They cannot see this conversation. Each brief contains: the task in one or two sentences, the work folder path, the exact files to read, the requirement IDs in scope, the exact commands known to work, decisions already made, and what to return. Ask for outcomes; the agent knows its own procedure. Do not rename its report: the files are `requirements.md`, `plan.md`, `design.md`, `adr/`, `test-plan.md`, `reviews/code.md`, `reviews/security.md`, `qa-report.md`, `runbook.md` and `release-report.md`.

Do not tell a reviewer or tester what you expect them to find, or pass along the developer's justification. Agents run in the background: start a dependent phase only after the previous one has reported. Run agents together only when neither needs the other's output and they do not write the same files. For repairs, continue the same agent if you can, so it keeps its context.

## 4. Phases

Skip phases the route leaves out. Each time a report comes back: check it, save `status.json`, then start the next agent.

**A. Requirements.** `requirements-engineer` writes `requirements.md`.
On Full, `project-manager` then writes `plan.md`.

> **Gate 1: scope.** Show the user the goal, must-haves, what is out, the increments, and open questions with your recommendation. Wait for their answer.

**B. Design** (Full, or a risk area). `architect` writes `design.md`. If a security risk area applies, `security-engineer` then reviews the design, and agreed mitigations go back into the requirements.

> **Gate 2: design.** Only if something is costly to undo. Show the options, the recommendation and the price of being wrong. Wait.

**C. Build, one increment at a time.**

1. `test-author` writes failing tests.
2. Run them yourself. Confirm each fails because the behaviour is missing. Then run
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/trace.py" docs/se/<slug>` to confirm each criterion in this increment has a test (later increments may still show as missing), and
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/test_lock.py" lock docs/se/<slug>`. Save the digest in `status.json` and keep it in mind.
3. `developer` makes them pass.
4. Check it yourself: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/test_lock.py" verify docs/se/<slug> --digest <digest>`, then the full suite, then look at the diff. If a test changed, find out why before continuing. Restoring tests is the test-author's job.
5. `code-reviewer` reviews. If a risk area applies, `security-engineer` reviews the same finished diff at the same time.
6. Blockers and majors go back to `developer`. If a finding shows a missing test, `test-author` adds it first, then lock again. The same reviewer then rechecks.

**D. Whole system** (Full). `qa-engineer` tests the running system. Each defect gets a regression test from `test-author`, then a fix from `developer`.

**E. Release** (Full, or a deployment). `operations-engineer` prepares build, pipeline, rollback and runbook. Then `release-tester` checks the final version. Any code change after that means checking again.

> **Gate 3: release.** Show GO or NO-GO, what is unproven, known problems, and how the user can try it themselves. The user accepts or rejects. Deploying, publishing, pushing, migrating real data and accepting a security risk each need their explicit yes.

## 5. Rules for you

- **Evidence over claims.** An agent saying "passed" is a claim. Rerun the deciding command before repeating it.
- **BLOCKED and NEEDS_DECISION are good results.** Settle technical ones with the right specialist. Take business, cost and risk decisions to the user, with a recommendation.
- **Two repair rounds** for the same problem, then stop and show the user the situation and the options.
- **Conflicts.** Requirements beat design, design beats code. A wrong requirement is changed openly at the top, with the user's agreement, and everything below is updated.
- **Changes midway.** Update requirements first, say what it affects, then continue.
- **Never lower the bar to finish.** Report what is not done.

## 6. Keep the user with you

They want to follow along and learn. At the start of each phase say, in one or two plain sentences, who is working, what question they are answering, and which course idea from the list below this is. After each phase, give the result and the file to open. Leave out the agents' internal chatter.

At the end report: what works now and how to run it, the evidence, what was not verified, and known problems.

## Course ideas, by phase

- **Route:** fitting the process to the work; plan-driven versus agile
- **Requirements:** feasibility, elicit, specify, validate; functional and non-functional; vague words become numbers
- **Plan:** business case, SMART, W5HH, risk; incremental and spiral models
- **Design:** context, architecture, objects, models, interfaces; patterns, reuse, licences
- **Failing tests:** test-driven development; set up, call, assert; partitions and boundaries
- **Code:** XP simple design, refactoring, continuous integration
- **Review:** inspection as static verification, "building the product right"
- **Security:** dependability, security and ethics; threat modelling
- **System test:** interface errors, system and scenario testing, load and stress
- **Release test:** validation by a separate team, "building the right product"
- **Gate 3:** the acceptance test process, with the user as customer
- **Operations:** software evolution, configuration management, host-target; CI/CD and monitoring

## Shape of `status.json`

```json
{
  "slug": "",
  "route": "standard",
  "phase": "requirements",
  "increment": 1,
  "start_commit": "",
  "may_commit": false,
  "commands": { "test": "", "test_new": "", "lint": "", "build": "", "run": "" },
  "gates": { "scope": "pending", "design": "not_needed", "release": "pending" },
  "test_lock_digest": "",
  "repair_rounds": {},
  "requirements": [
    { "id": "R1", "state": "open", "evidence": "" }
  ],
  "decisions": [],
  "open_findings": []
}
```
