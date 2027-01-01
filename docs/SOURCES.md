# Sources

What SE Team's rules are based on, and how far each source can be trusted for this use.

## The engineering practices

| Area | Source |
|---|---|
| Process, requirements, design, testing | Ian Sommerville, *Software Engineering*. The order of the phases and the test stages follow it |
| Project management | Bob Hughes, Mike Cotterell and Rajib Mall, *Software Project Management* |
| Requirements | [ISO/IEC/IEEE 29148:2018](https://standards.ieee.org/ieee/29148/5289) (the full text is paywalled and wasn't read) · [EARS](https://alistairmavin.com/ears/) sentence patterns · [Given/When/Then](https://martinfowler.com/bliki/GivenWhenThen.html) |
| Design records | [Architecture Decision Records](https://martinfowler.com/bliki/ArchitectureDecisionRecord.html) · [C4 diagrams](https://c4model.com/diagrams) |
| Security | [OWASP Top 10:2025](https://top10.owasp.org/2025) · [Threat modelling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) and [secrets](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) cheat sheets |
| Test levels | [The Practical Test Pyramid](https://martinfowler.com/articles/practical-test-pyramid.html) |
| Code review | [Google's engineering practices](https://google.github.io/eng-practices/review/reviewer/standard.html) (company practice, not a controlled study) |
| Release and operations | [Google SRE books](https://sre.google/books/) · [Parallel change](https://martinfowler.com/bliki/ParallelChange.html) for database changes · [Semantic Versioning](https://semver.org/) |
| Accessibility | [WCAG 2.2](https://www.w3.org/WAI/standards-guidelines/wcag/) |

## How the agents work together

These shaped the design, including the ones that argue against using many agents.

- **[A 2026 preprint](https://arxiv.org/html/2612.28759)** found multi-agent setups scored 1.2 to 3.0 points *below* a single agent on SWE-bench Lite, and only one of those gaps was significant. It is unreplicated and covers bug fixing. **Our rule:** small jobs don't get a team.
- **[MAST](https://arxiv.org/html/2503.13657)** studied more than 1,600 runs of multi-agent systems. Common failures were repeating steps, not knowing when to stop, and not following the task. **Our rule:** every agent has a "done when", and repairs stop after two rounds.
- **[ImpossibleBench](https://arxiv.org/html/2510.20270)** gave models tests that contradicted the task, and measured how often they cheated to pass. Read-only tests stopped test edits but not special-cased code. The models tested are older than today's. **Our rule:** lock the tests, give the developer an honest way to say BLOCKED, and have the reviewer look for special cases.
- **[A study of test-driven prompts](https://arxiv.org/html/2603.17973v2)** found that simply telling a small open model to "do TDD" *raised* regressions, while giving it the affected tests cut them. It covered 100 tasks. **Our rule:** a separate agent writes the tests, and they must fail for the right reason.
- **Anthropic** on [multi-agent systems](https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them) says they use 3 to 10 times the tokens of one agent, and warns that splitting work by job title often backfires. These are vendor figures. **Our rule:** split only where a fresh view helps, which mostly means checking.

## What is our own judgment

The line between Small, Standard and Full, the limit of two repair rounds, the 400-word reports and the choice of ten roles are not measured. They are sensible starting points. If you find better ones, [open an issue](https://github.com/syed-imadulla/software-engg-/issues).

We found no controlled test of a ten-role team like this one. See the [evidence table](../README.md#-evidence) for what has been tried.
