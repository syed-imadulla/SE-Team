# Brief

## User's request (their words)
"A Python command-line tool for flatmates to split shared expenses. Commands: add an expense (who paid, amount in rupees, who shares it, equal split), list expenses, show who owes whom with the fewest payments reasonably possible. Data is kept in one local JSON file. Standard library only, one user at a time, no network, no login. Money must never be lost to rounding."

Full route, one increment. Scope and design gates approved in advance: take the recommendation on open questions. Commit locally to a branch; never push.

## Facts
- Empty project: only README.md. Python 3.14.4. Start commit dca6e52. Branch feature/split-cli.
- Test runner: `python3 -m unittest discover -s tests` (stdlib).
- Session has a tight cost budget: keep documents and reports short.
