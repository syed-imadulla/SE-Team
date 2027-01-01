"""R10, R11 and the security S3 documentation requirement."""
import ast
import random
import sys
import time
import unittest

from helpers import ROOT, CliCase, doc, exp

NETWORK = ("socket", "socketserver", "ssl", "urllib.request", "http", "ftplib", "smtplib",
           "poplib", "imaplib", "xmlrpc", "asyncio", "webbrowser", "wsgiref")


class SelfContained(unittest.TestCase):
    def test_AC_10_1_only_local_stdlib_imports(self):
        sources = sorted((ROOT / "split_cli").rglob("*.py"))
        self.assertTrue(sources, "no split_cli sources to inspect")
        bad = []
        for path in sources:
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, ast.Import):
                    names = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom) and not node.level:
                    names = [f"{node.module}.{a.name}" for a in node.names]
                else:
                    continue
                for name in names:
                    top = name.split(".")[0]
                    network = any(name == n or name.startswith(n + ".") for n in NETWORK)
                    if network or (top != "split_cli" and top not in sys.stdlib_module_names):
                        bad.append((path.name, name))
        self.assertEqual(bad, [])


class Readme(unittest.TestCase):
    def test_S3_readme_gives_safe_invocation(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertRegex(text, r"PYTHONPATH=\S+ python3 -P -m split_cli")


class ResponseTime(CliCase):
    def test_AC_11_1_each_command_within_one_second(self):
        rng = random.Random(111)
        names = [f"p{i:02}" for i in range(12)]
        rows = [exp(rng.choice(names), rng.randint(100, 10 ** 6),
                    *rng.sample(names, rng.randint(1, 12))) for _ in range(999)]
        # A large final expense keeps all 12 balances non-zero.
        rows.append(exp("p00", 10 ** 9, *names[1:]))
        content = self.write(doc(*rows))
        for args, marker in ((("add", "p00", "1", "p01"), "Added expense 1001"),
                             (("list",), "1000. p00 paid"), (("settle",), " pays ")):
            with self.subTest(command=args[0]):
                times = []
                for _ in range(20):
                    self.data.write_bytes(content)
                    start = time.perf_counter()
                    out = self.ok(*args)
                    times.append(time.perf_counter() - start)
                    self.assertIn(marker, out)
                self.assertGreaterEqual(sum(t <= 1.0 for t in times), 19, sorted(times))


if __name__ == "__main__":
    unittest.main()
