"""Run with: python3 -m unittest discover -s tests"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")


def run(script, *args, cwd=None, stdin=None):
    return subprocess.run([sys.executable, os.path.join(SCRIPTS, script), *args],
                          cwd=cwd, input=stdin, capture_output=True, text=True)


class Project(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        # A parent folder called "tests" must not make every file look like a test.
        self.dir = os.path.join(holder.name, "tests", "proj")
        self.work = os.path.join(self.dir, "docs", "se", "x")
        for folder in (self.work, os.path.join(self.dir, "src"), os.path.join(self.dir, "tests")):
            os.makedirs(folder)
        self.put("tests/test_a.py", "def test_AC_1_1_adds(): pass\n")
        self.put("src/a.py", "")

    def put(self, rel, text):
        with open(os.path.join(self.dir, rel), "w") as handle:
            handle.write(text)

    def denied(self, agent, path, key="file_path"):
        event = {"cwd": self.dir, "agent_type": agent, "tool_name": "Write",
                 "tool_input": {key: os.path.join(self.dir, path)}}
        done = run("path_guard.py", stdin=json.dumps(event))
        self.assertEqual(done.returncode, 0, done.stderr)
        return bool(done.stdout) and \
            json.loads(done.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"


class Guard(Project):
    def check(self, agent, allowed, blocked):
        for path in allowed:
            self.assertFalse(self.denied("se-team:" + agent, path), f"{agent} {path}")
        for path in blocked:
            self.assertTrue(self.denied("se-team:" + agent, path), f"{agent} {path}")

    def test_developer(self):
        self.check("developer", ["src/a.py", "src/latest.py", "docs/se/x/note.md"],
                   ["tests/test_a.py", "src/a.test.ts", "conftest.py", "src/../tests/test_a.py",
                    "docs/se/x/status.json", "docs/se/x/test-lock.json", "/etc/outside.py"])

    def test_test_author_and_qa(self):
        for agent in ("test-author", "qa-engineer"):
            self.check(agent, ["tests/test_b.py", "src/a.spec.ts", "docs/se/x/test-plan.md"], ["src/a.py"])

    def test_report_roles(self):
        for agent in ("requirements-engineer", "project-manager", "architect",
                      "code-reviewer", "security-engineer", "release-tester"):
            self.check(agent, ["docs/se/x/report.md"], ["src/a.py", "tests/test_a.py", "README.md"])

    def test_operations(self):
        self.check("operations-engineer", [".github/workflows/ci.yml", "Dockerfile"], ["tests/test_a.py"])

    def test_scratch_files_are_allowed(self):
        scratch = os.path.join(tempfile.gettempdir(), "se-team-experiment.py")
        self.check("code-reviewer", [scratch], [])

    def test_notebook(self):
        self.assertTrue(self.denied("se-team:architect", "src/a.ipynb", "notebook_path"))

    def test_others_are_untouched(self):
        for agent in ("", "general-purpose", "other:developer"):
            self.assertFalse(self.denied(agent, "tests/test_a.py"))
        self.assertEqual(run("path_guard.py", stdin="not json").stdout, "")

    def test_every_agent_has_a_rule(self):
        sys.path.insert(0, SCRIPTS)
        import path_guard as g
        known = g.REPORTS_ONLY | g.TESTS_AND_REPORTS | g.NO_TESTS
        files = {f[:-3] for f in os.listdir(os.path.join(ROOT, "agents"))}
        self.assertEqual(known, files)


class Lock(Project):
    def setUp(self):
        super().setUp()
        done = run("test_lock.py", "lock", "docs/se/x", cwd=self.dir)
        self.digest = re.search(r"Digest: (\w+)", done.stdout).group(1)

    def verify(self):
        return run("test_lock.py", "verify", "docs/se/x", "--digest", self.digest, cwd=self.dir)

    def test_unchanged_and_source_edits_pass(self):
        self.put("src/a.py", "x = 1")
        self.assertEqual(self.verify().returncode, 0)

    def test_modified_added_deleted(self):
        self.put("tests/test_a.py", "pass")
        self.assertIn("modified: tests/test_a.py", self.verify().stderr)
        self.put("conftest.py", "")
        self.assertIn("added:    conftest.py", self.verify().stderr)
        os.remove(os.path.join(self.dir, "tests/test_a.py"))
        done = self.verify()
        self.assertIn("deleted:  tests/test_a.py", done.stderr)
        self.assertEqual(done.returncode, 1)

    def test_relocking_by_cheating_is_caught(self):
        self.put("tests/test_a.py", "pass")
        run("test_lock.py", "lock", "docs/se/x", cwd=self.dir)
        self.assertIn("itself was changed", self.verify().stderr)


class Trace(Project):
    def trace(self, text):
        self.put("docs/se/x/requirements.md", text)
        return run("trace.py", "docs/se/x", cwd=self.dir)

    def test_covered_and_manual(self):
        self.assertEqual(self.trace("AC-1.1 adds\nAC-1.2 looks good [manual]").returncode, 0)

    def test_missing(self):
        done = self.trace("AC-1.1 adds\nAC-1.10 overflows")
        self.assertEqual(done.returncode, 1)
        self.assertIn("no test for AC-1.10", done.stderr)

    def test_no_criteria(self):
        self.assertEqual(self.trace("nothing").returncode, 1)


class AgentFiles(unittest.TestCase):
    """The official validator does not check agent fields, so check them here."""

    ALLOWED = {"name", "description", "tools", "color"}
    TOOLS = {"Read", "Grep", "Glob", "Write", "Edit", "Bash", "WebSearch", "WebFetch"}
    COLORS = {"red", "blue", "green", "yellow", "purple", "orange", "pink", "cyan"}

    def test_frontmatter(self):
        folder = os.path.join(ROOT, "agents")
        for name in os.listdir(folder):
            with open(os.path.join(folder, name), encoding="utf-8") as handle:
                head = handle.read().split("---\n")[1]
            fields = dict(line.split(": ", 1) for line in head.splitlines())
            self.assertEqual(set(fields), self.ALLOWED, name)
            self.assertEqual(fields["name"], name[:-3])
            self.assertLessEqual(set(fields["tools"].split(", ")), self.TOOLS, name)
            self.assertIn(fields["color"], self.COLORS, name)


class Release(unittest.TestCase):
    def test_doctor_passes(self):
        done = run("doctor.py")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_changelog_has_the_current_version(self):
        with open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8") as handle:
            version = json.load(handle)["version"]
        with open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8") as handle:
            self.assertIn(f"## {version} ", handle.read())

    def test_links_to_local_files_work(self):
        pages = ["README.md", "CONTRIBUTING.md", "SECURITY.md", "examples/README.md"]
        pages += ["docs/" + n for n in os.listdir(os.path.join(ROOT, "docs")) if n.endswith(".md")]
        for page in pages:
            with open(os.path.join(ROOT, page), encoding="utf-8") as handle:
                text = handle.read()
            for link in re.findall(r"\]\(([^)#\s]+)", text) + re.findall(r'src="([^"]+)"', text):
                if "://" not in link:
                    target = os.path.join(ROOT, os.path.dirname(page), link)
                    self.assertTrue(os.path.exists(target), f"{page}: {link}")


if __name__ == "__main__":
    unittest.main()
