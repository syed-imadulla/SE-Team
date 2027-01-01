# Prompts to copy

The more you say about users, limits and "must not", the better the requirements come out.

Replace the parts in [brackets]. Start Claude Code inside your project folder.

## 1. Build a whole project (the main one)

```text
/se-team:build Build [a student attendance system for my college].

Who uses it: [students, teachers, admin].
The problem today: [attendance is on paper, and reports take days].
It must: [mark attendance, show a student their percentage, warn below 75%].
It must not: [let students change attendance].
Limits: [3 weeks, free tools only, runs on one laptop].
Technology: [Python and SQLite, or "you recommend"].

Use the Full route. It uses a lot of my usage limit, so tell me before you start if
Standard would be enough. I am the customer: stop and ask me at each gate. Before each
phase, tell me in simple words who is working, why, and which topic of my course it
is. Build one small increment at a time, and show me each one working before starting
the next.
```

## 2. Add a feature

```text
/se-team:build Add [export attendance to Excel] to this project. Follow the existing style. It is done when [a teacher can download one month for one class and open it in Excel].
```

## 3. Fix a bug

```text
/se-team:fix When I [mark attendance twice on one day], I get [two records]. I expected [the second to replace the first].
```

## 4. Check code you already have

```text
/se-team:review Review the whole project. It is meant to [describe the purpose].
```

## 5. Before a demo or submission

```text
/se-team:release version 1.0, to be shown to [my examiner] on [date]
```

## 6. Ask one specialist

```text
Use the se-team requirements-engineer on this idea: [idea]. Do not build anything yet.
```

```text
Use the se-team security-engineer to check the login code in this project.
```

## Without the plugin

Paste this into any Claude session. It is a shorter version with no enforced rules.

```text
Work as a software engineering team on this: [task].

First judge size and risk. If it is a small safe change, write a failing test, fix it,
run everything, and stop. Otherwise go through these roles in order, using a separate
subagent for each if you can, and pass work between them as files in docs/se/:

1. Requirements engineer: numbered, testable requirements, with numbers for quality
   needs and Given/When/Then criteria. Then stop for my approval.
2. Project manager: small increments, risks, and what we are leaving out.
3. Architect: simplest structure, interfaces, two options for big decisions. Stop for
   my approval if a decision is costly to undo.
4. Test author: tests from the requirements, before any code. Run them and show that
   they fail for the right reason.
5. Developer: make them pass without touching the tests. If a test is wrong, stop and
   say so. Then refactor.
6. Code reviewer: a fresh look at requirements and diff, without the developer's reasons.
7. Security engineer: think as an attacker, report as a defender.
8. QA engineer: run the real system through happy, mistake, failure and break stories.
9. Operations engineer: build, rollback, monitoring, runbook, at a sensible scale.
10. Release tester: prove every requirement from a clean copy, then say GO or NO-GO.

Rules: show the command and its output for every claim. Write "not verified" where that
is true. After two failed repair rounds, stop and ask me. Never deploy, publish or
delete without my yes. Explain each step to me in simple words.
```
