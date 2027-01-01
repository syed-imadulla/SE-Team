# If you are studying software engineering

SE Team follows the order of a typical university course, so you can watch each topic happen on your own project. The lead names the topic as each phase starts.

| Phase | Agent | Topic |
|---|---|---|
| Choosing a route | lead | Process models; plan-driven versus agile |
| Requirements | requirements-engineer | Feasibility, elicitation, specification, validation; functional and non-functional requirements |
| Plan | project-manager | Business case, SMART, W5HH, risk; incremental and spiral models; the XP release cycle |
| Design | architect | Context, architecture, objects, models, interfaces; design patterns; reuse; open-source licences |
| Failing tests | test-author | Test-driven development; set up, call, assert; equivalence partitions and boundary values |
| Code | developer | XP: simple design, refactoring, continuous integration |
| Review | code-reviewer | Inspection as static verification: *are we building the product right?* |
| Security | security-engineer | Dependability, security and ethics; threat modelling |
| System test | qa-engineer | Interface errors (misuse, misunderstanding, timing); system and scenario testing; load and stress |
| Release test | release-tester | Validation by a separate team: *are we building the right product?* |
| Your decision | you, the customer | Acceptance testing: define, plan, derive, run, negotiate, accept or reject |
| Ship and maintain | operations-engineer | Software evolution; configuration management; host-target development |

## Where practice has moved on

- **IEEE 830** has been replaced by [ISO/IEC/IEEE 29148:2018](https://standards.ieee.org/ieee/29148/5289). The older document outline is still useful, and your exam may still ask for it.
- **Threat modelling, CI/CD and monitoring** often get little space in a first course. The security and operations agents cover them.

For an exam, follow your own notes. For a project, follow the current standard.

## A good way to learn from it

1. Before each phase, write your own version: three requirements, a class diagram, five test cases.
2. Let the agent do its version, then compare them in `docs/se/<task>/`.
3. Ask *"why did you choose this?"* about anything that differs.

If the project is for marks, check your college's rules on AI help first, and say what you used.
