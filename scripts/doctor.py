#!/usr/bin/env python3
"""Check that SE Team is complete and its file guard works. Reads only; no network.

  python3 scripts/doctor.py
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTS = [
    "requirements-engineer", "project-manager", "architect", "test-author", "developer",
    "code-reviewer", "security-engineer", "qa-engineer", "release-tester", "operations-engineer",
]
SKILLS = ["build", "fix", "review", "release"]


def guard_blocks(path):
    """Ask the guard, as the developer agent, for permission to write path."""
    event = {"cwd": ROOT, "agent_type": "se-team:developer", "tool_name": "Write",
             "tool_input": {"file_path": os.path.join(ROOT, path)}}
    done = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "path_guard.py")],
                          input=json.dumps(event), stdout=subprocess.PIPE, universal_newlines=True)
    return '"deny"' in done.stdout


def main():
    with open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8") as handle:
        version = json.load(handle)["version"]
    exists = lambda *parts: os.path.isfile(os.path.join(ROOT, *parts))  # noqa: E731
    checks = [
        ("Python 3.8 or newer", sys.version_info >= (3, 8)),
        ("10 agents present", all(exists("agents", a + ".md") for a in AGENTS)),
        ("4 commands present", all(exists("skills", s, "SKILL.md") for s in SKILLS)),
        ("file guard is registered", exists("hooks", "hooks.json")),
        ("guard stops the developer changing tests", guard_blocks("tests/test_example.py")),
        ("guard lets the developer write code", not guard_blocks("src/example.py")),
    ]
    print(f"SE Team {version}")
    for name, good in checks:
        print(("ok    " if good else "FAIL  ") + name)
    sys.exit(0 if all(good for _, good in checks) else 1)


if __name__ == "__main__":
    main()
