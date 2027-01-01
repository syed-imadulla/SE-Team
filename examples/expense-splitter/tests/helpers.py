"""Shared fixtures. split_cli is imported lazily so each test fails on its own."""
import contextlib
import importlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV = dict(os.environ, PYTHONPATH=str(ROOT), PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")


def mod(name):
    return importlib.import_module("split_cli." + name)


def key(name):
    """Match key, restated from the requirements."""
    return unicodedata.normalize("NFC", name).casefold()


def exp(payer, paise, *sharers):
    return {"payer": payer, "amount_paise": paise, "sharers": list(sharers)}


def doc(*expenses):
    return {"version": 1, "expenses": list(expenses)}


class CliCase(unittest.TestCase):
    def setUp(self):
        self.fresh()

    def fresh(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.data = self.dir / "expenses.json"

    def run_cli(self, *args, env=None, **kw):
        kw.setdefault("stdout", subprocess.PIPE)
        return subprocess.run(
            [sys.executable, "-m", "split_cli", *args], cwd=self.dir,
            env=dict(ENV, **(env or {})), stderr=subprocess.PIPE,
            encoding="utf-8", timeout=20, **kw)

    def ok(self, *args, **kw):
        r = self.run_cli(*args, **kw)
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        return r.stdout

    def write(self, content, path=None):
        path = path or self.data
        if isinstance(content, dict):
            content = json.dumps(content, ensure_ascii=False)
        if isinstance(content, str):
            content = content.encode("utf-8")
        path.write_bytes(content)
        return content

    def read(self, path=None):
        return json.loads((path or self.data).read_bytes().decode("utf-8"))

    def snapshot(self):
        return {p.name: p.read_bytes() if p.is_file() else None for p in self.dir.iterdir()}

    def rejected(self, code, *args):
        """Common rules for a rejection; returns stderr."""
        before = self.snapshot()
        r = self.run_cli(*args)
        self.assertEqual((r.returncode, r.stdout), (code, ""), r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertTrue(r.stderr.startswith("error: "), r.stderr)
        self.assertEqual(len(r.stderr.splitlines()), 1, r.stderr)
        self.assertEqual(self.snapshot(), before)
        return r.stderr

    def main_in_process(self, *args):
        """Run cli.main here, for fault injection. Returns (code, stdout, stderr)."""
        main = mod("cli").main
        out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        err = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(["--file", str(self.data), *args])
        out.flush()
        err.flush()
        return code, out.buffer.getvalue().decode(), err.buffer.getvalue().decode()
