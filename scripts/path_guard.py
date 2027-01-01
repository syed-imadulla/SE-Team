#!/usr/bin/env python3
"""PreToolUse hook: keep each se-team agent inside the files its role owns.

Only se-team agents are checked. The main session and all other agents pass through.
This covers Write, Edit and NotebookEdit. A shell command can still write a file, which is
why the workflow also runs test_lock.py after the developer finishes.
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import is_test_file, is_work_file, project_root, relative  # noqa: E402

PREFIX = "se-team:"
REPORTS_ONLY = {
    "requirements-engineer", "project-manager", "architect",
    "code-reviewer", "security-engineer", "release-tester",
}
TESTS_AND_REPORTS = {"test-author", "qa-engineer"}
NO_TESTS = {"developer", "operations-engineer"}
ORCHESTRATOR_FILES = {"status.json", "test-lock.json"}


def in_temp(path, cwd):
    """True for scratch files, which reviewers and testers need for experiments."""
    temp = os.path.realpath(tempfile.gettempdir())
    return os.path.realpath(os.path.join(cwd, path)).startswith(temp + os.sep)


def decide(agent, rel):
    """Return a reason to deny, or None to express no opinion."""
    if agent not in REPORTS_ONLY | TESTS_AND_REPORTS | NO_TESTS:
        return None
    if rel is None:
        return f"{agent} may not write outside the project folder."
    if is_work_file(rel) and rel.rsplit("/", 1)[-1] in ORCHESTRATOR_FILES:
        return "Only the orchestrator updates status.json and test-lock.json. Report the change you need instead."
    if is_work_file(rel):
        return None
    if agent in REPORTS_ONLY:
        return f"{agent} writes only under docs/se/. Report the change you want; its owner will make it."
    if agent in TESTS_AND_REPORTS and not is_test_file(rel):
        return f"{agent} writes only tests and docs/se/. Production code belongs to the developer."
    if agent in NO_TESTS and is_test_file(rel):
        return (f"{agent} may not change tests or test configuration. If a test looks wrong, "
                "stop and return BLOCKED, naming the test and the requirement it contradicts.")
    return None


def main():
    agent_type = ""
    try:
        event = json.load(sys.stdin)
        agent_type = event.get("agent_type") or ""
        if not agent_type.startswith(PREFIX):
            return
        tool_input = event.get("tool_input") or {}
        path = tool_input.get("file_path") or tool_input.get("notebook_path")
        if not path:
            return
        cwd = event.get("cwd") or os.getcwd()
        rel = relative(path, project_root(cwd), cwd)
        if rel is None and in_temp(path, cwd):
            return
        reason = decide(agent_type[len(PREFIX):], rel)
    except Exception as error:  # fail closed, but only for this plugin's agents
        if not agent_type.startswith(PREFIX):
            return
        reason = f"se-team path guard failed: {error}"
    if reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }}))


if __name__ == "__main__":
    main()
