"""Shared helpers: find the project root and recognise test files."""
import os
import re

TEST_DIRS = {"test", "tests", "__tests__", "spec", "specs", "e2e", "testdata"}
TEST_FILE = re.compile(
    r"^(test_.+\.\w+|.+_test\.\w+|.+_spec\.\w+|.+\.(test|spec)\.\w+|.+Tests?\.(java|kt|cs|swift|scala)"
    r"|conftest\.py|pytest\.ini|(jest|vitest|playwright|cypress)\.config\.\w+)$"
)
SKIP_DIRS = {
    ".git", "node_modules", ".venv", "venv", "env", "dist", "build", "target",
    "__pycache__", ".pytest_cache", ".mypy_cache", ".tox", "coverage", ".next", "vendor",
}
SKIP_FILES = re.compile(r"(\.pyc|\.pyo|\.class|\.log|\.DS_Store)$")
WORK_DIR = "docs/se"


def project_root(cwd):
    """Nearest ancestor holding .git or docs/se, otherwise cwd itself."""
    start = os.path.realpath(cwd)
    here = start
    while True:
        if os.path.exists(os.path.join(here, ".git")) or os.path.isdir(os.path.join(here, WORK_DIR)):
            return here
        parent = os.path.dirname(here)
        if parent == here:
            return start
        here = parent


def relative(path, root, cwd):
    """POSIX path relative to root, or None when it is outside root."""
    full = os.path.realpath(path if os.path.isabs(path) else os.path.join(cwd, path))
    rel = os.path.relpath(full, root).replace(os.sep, "/")
    return None if rel == ".." or rel.startswith("../") else rel


def is_work_file(rel):
    return rel.startswith(WORK_DIR + "/")


def is_test_file(rel):
    if is_work_file(rel):
        return False
    parts = rel.split("/")
    return any(p.lower() in TEST_DIRS for p in parts[:-1]) or bool(TEST_FILE.match(parts[-1]))


def find_test_files(root):
    found = []
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            rel = os.path.relpath(os.path.join(folder, name), root).replace(os.sep, "/")
            if is_test_file(rel) and not SKIP_FILES.search(name):
                found.append(rel)
    return sorted(found)
