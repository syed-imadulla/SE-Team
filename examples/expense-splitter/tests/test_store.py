"""R8 and R9: unusable data files and safe writing."""
import builtins
import json
import os
import stat
import subprocess
import sys
import unittest
from unittest import mock

from helpers import ENV, CliCase, doc, exp, mod

OLD = doc(exp("Asha", 100, "Ben"))
NEW = doc(exp("Asha", 100, "Ben"), exp("Ben", 200, "Asha"))
ADD = ("add", "Ben", "2", "Asha")
COMMANDS = (ADD, ("list",), ("settle",))


def one(**change):
    return json.dumps(doc(dict(exp("A", 1, "B"), **change)))


INVALID = {  # AC-8.1
    "empty": b"", "truncated": b'{"version": 1, "expenses": [', "not utf-8": b"\xff\xfe\x00",
}
BROKEN = {  # AC-8.2: one rule each
    "top list": "[]", "top null": "null",
    "no version": '{"expenses": []}', "no expenses": '{"version": 1}',
    "version 2": '{"version": 2, "expenses": []}',
    "version true": '{"version": true, "expenses": []}',
    "version float": '{"version": 1.0, "expenses": []}',
    "version str": '{"version": "1", "expenses": []}',
    "extra top key": '{"version": 1, "expenses": [], "x": 1}',
    "duplicate top key": '{"version": 1, "version": 1, "expenses": []}',
    "duplicate expense key": '{"version":1,"expenses":[{"payer":"A","payer":"A",'
                             '"amount_paise":1,"sharers":["B"]}]}',
    "expenses object": '{"version": 1, "expenses": {}}',
    "expense not object": '{"version":1,"expenses":[1]}',
    "extra expense key": one(note="x"),
    "missing key": '{"version":1,"expenses":[{"payer":"A","amount_paise":1}]}',
    "amount float": one(amount_paise=100.0), "amount bool": one(amount_paise=True),
    "amount str": one(amount_paise="1"), "amount 0": one(amount_paise=0),
    "amount negative": one(amount_paise=-1), "amount over": one(amount_paise=1_000_000_001),
    "huge integer": '{"version":' + "1" * 5000 + ',"expenses":[]}',
    "deep nesting": "[" * 100_000,
    "sharers empty": one(sharers=[]), "sharers str": one(sharers="B"),
    "sharer not str": one(sharers=[1]), "payer not str": one(payer=None),
    "payer untrimmed": one(payer="A "), "sharer double space": one(sharers=["B  C"]),
    "payer empty": one(payer=""), "name too long": one(payer="a" * 31),
    "name comma": one(sharers=["B,C"]), "name dash": one(payer="-A"),
    "name control": one(payer="A\u0007"), "repeated sharer": one(sharers=["B", "b"]),
}


class BadFile(CliCase):
    def all_reject(self, path="data.json"):
        for args in COMMANDS:
            with self.subTest(command=args[0]):
                self.assertIn(path, self.rejected(1, "--file", path, *args))

    def check_contents(self, table):
        for label, content in table.items():
            with self.subTest(label):
                self.write(content, self.dir / "data.json")
                self.all_reject()

    def test_AC_8_1_unreadable_content(self):
        self.check_contents(INVALID)

    def test_AC_8_2_rule_broken(self):
        self.check_contents(BROKEN)

    def test_AC_8_2_boundary_valid_file_accepted(self):
        self.write(doc(exp("a" * 30, 1_000_000_000, "B"), exp("B", 1, "B")))
        self.assertEqual(len(self.ok("list").splitlines()), 2)

    def test_AC_8_5_error_names_position_of_bad_entry(self):
        good = exp("A", 1, "B")
        bad_entries = {
            "amount float": dict(good, amount_paise=100.5),
            "name untrimmed": dict(good, payer="A "),
            "missing key": {"payer": "A", "amount_paise": 1},
            "not an object": 1,
        }
        for label, bad in bad_entries.items():
            for position in (2, 3):
                with self.subTest(label, position=position):
                    entries = [good] * 3
                    entries[position - 1] = bad
                    self.write(doc(*entries), self.dir / "data.json")
                    err = self.rejected(1, "--file", "data.json", "list")
                    self.assertIn(f"expense {position}", err)

    def test_AC_8_3_directory(self):
        (self.dir / "data.json").mkdir()
        self.all_reject()

    def test_AC_8_3_fifo_does_not_block(self):
        os.mkfifo(self.dir / "data.json")
        r = self.run_cli("--file", "data.json", "list")
        self.assertEqual((r.returncode, r.stdout), (1, ""), r.stderr)
        self.assertTrue(r.stderr.startswith("error: "), r.stderr)

    def test_AC_8_3_permission_error(self):
        before = self.write(OLD)
        real = builtins.open

        def deny(file, *args, **kw):
            if str(file) == str(self.data):
                raise PermissionError(13, "Permission denied", str(file))
            return real(file, *args, **kw)

        for args in COMMANDS:
            with self.subTest(command=args[0]):
                mod("store")
                with mock.patch("split_cli.store.open", deny, create=True):
                    code, out, err = self.main_in_process(*args)
                self.assertEqual((code, out), (1, ""), err)
                self.assertTrue(err.startswith("error: "), err)
                self.assertIn(str(self.data), err)
                self.assertEqual(self.data.read_bytes(), before)


class FailingWriter:
    """Real file object whose chosen method raises disk full."""
    def __init__(self, real, method, hits):
        self.real, self.method, self.hits = real, method, hits

    def __getattr__(self, name):
        if name != self.method:
            return getattr(self.real, name)

        def fail(*args):
            self.hits.append(name)
            if name == "close":
                self.real.close()
            raise OSError(28, "No space left on device")
        return fail

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        getattr(self, "close")()


class SafeWrite(CliCase):
    def check_failed_save(self, patcher, hits, before):
        with patcher:
            code, out, err = self.main_in_process(*ADD)
        self.assertTrue(hits, "fault was never reached")
        self.assertEqual((code, out), (1, ""), err)
        self.assertTrue(err.startswith("error: "), err)
        self.assertEqual(len(err.splitlines()), 1, err)
        self.assertEqual(self.snapshot(), {"expenses.json": before})

    def test_AC_9_1_os_step_fails(self):
        for step in ("open", "fchmod", "fdopen", "fsync", "replace"):
            with self.subTest(step):
                before = self.write(OLD)
                hits = []

                def fail(*args, _step=step, **kw):
                    hits.append(_step)
                    raise OSError(28, "No space left on device")

                mod("store")
                self.check_failed_save(mock.patch("os." + step, fail), hits, before)

    def test_AC_9_1_write_flush_close_fail(self):
        real = os.fdopen
        for method in ("write", "flush", "close"):
            with self.subTest(method):
                before = self.write(OLD)
                hits = []

                def wrapped(*args, _m=method, **kw):
                    return FailingWriter(real(*args, **kw), _m, hits)

                mod("store")
                self.check_failed_save(mock.patch("os.fdopen", wrapped), hits, before)

    def test_AC_9_2_killed_during_save(self):
        script = (
            "import os, sys\n"
            "from split_cli.cli import main\n"
            "step, when = sys.argv[1], sys.argv[2]\n"
            "real = getattr(os, step)\n"
            "def die(*a, **k):\n"
            "    if when == 'after':\n"
            "        real(*a, **k)\n"
            "    os._exit(77)\n"
            "setattr(os, step, die)\n"
            "sys.exit(main(['add', 'Ben', '2', 'Asha']))\n")
        steps = [(s, w) for s in ("open", "fchmod", "fdopen", "fsync", "replace")
                 for w in ("before", "after")]
        for step, when in steps:
            with self.subTest(step=step, when=when):
                self.fresh()
                self.write(OLD)
                r = subprocess.run([sys.executable, "-c", script, step, when], cwd=self.dir,
                                   env=ENV, capture_output=True, text=True, timeout=20)
                self.assertEqual(r.returncode, 77, r.stderr)
                replaced = (step, when) == ("replace", "after")
                self.assertEqual(self.read(), NEW if replaced else OLD)

    def test_AC_8_5_saved_file_is_indented(self):
        self.write(OLD)
        self.ok(*ADD)
        lines = self.data.read_text(encoding="utf-8").splitlines()
        self.assertGreater(len(lines), 1, lines)
        self.assertTrue(any(line.startswith((" ", "\t")) for line in lines), lines)
        self.assertEqual(self.read(), NEW)

    def test_AC_9_8_read_only_file_is_not_replaced(self):
        self.write(OLD)
        self.data.chmod(0o400)
        self.rejected(1, *ADD)
        self.assertEqual(stat.S_IMODE(self.data.stat().st_mode), 0o400)

    def test_AC_9_3_mode_kept(self):
        for mode in (0o640, 0o600, 0o664):
            with self.subTest(mode=oct(mode)):
                self.write(OLD)
                self.data.chmod(mode)
                self.ok(*ADD, umask=0o077)
                self.assertEqual(self.read(), NEW)
                self.assertEqual(stat.S_IMODE(self.data.stat().st_mode), mode)

    def test_AC_9_4_symlink_kept(self):
        (self.dir / "sub").mkdir()
        target = self.dir / "sub" / "real.json"
        self.write(OLD, target)
        self.data.symlink_to(target)
        self.ok(*ADD)
        self.assertTrue(self.data.is_symlink())
        self.assertEqual(self.read(target), NEW)

    def created_modes(self):
        """(requested mode, actual mode) of every file created during one add, umask 0."""
        real, modes = os.open, []

        def spy(path, flags, mode=0o777, **kw):
            fd = real(path, flags, mode, **kw)
            if flags & os.O_CREAT:
                modes.append((mode, stat.S_IMODE(os.fstat(fd).st_mode)))
            return fd

        old_umask = os.umask(0)
        self.addCleanup(os.umask, old_umask)
        mod("store")
        with mock.patch("os.open", spy):
            code, _, err = self.main_in_process(*ADD)
        self.assertEqual(code, 0, err)
        return modes

    def test_AC_9_6_temp_file_created_0600(self):
        self.write(OLD)
        self.data.chmod(0o640)
        self.assertEqual(self.created_modes(), [(0o600, 0o600)])

    def test_AC_9_6_new_data_file_follows_umask(self):
        self.assertEqual(self.created_modes(), [(0o666, 0o666)])

    @unittest.skipUnless(os.path.exists("/dev/full"), "needs /dev/full")
    def test_AC_9_7_add_exits_0_when_stdout_fails(self):
        def full():
            f = open("/dev/full", "w")
            self.addCleanup(f.close)
            return f

        def closed_pipe():
            read, write = os.pipe()
            os.close(read)
            self.addCleanup(os.close, write)
            return write

        for label, make in (("disk full", full), ("closed pipe", closed_pipe)):
            for unbuffered in ("", "1"):
                with self.subTest(label, unbuffered=unbuffered):
                    self.write(OLD)
                    r = self.run_cli(*ADD, stdout=make(), env={"PYTHONUNBUFFERED": unbuffered})
                    self.assertEqual(r.returncode, 0, r.stderr)
                    self.assertNotIn("Traceback", r.stderr)
                    self.assertNotIn("Exception ignored", r.stderr)
                    self.assertEqual(self.read(), NEW)

    def test_AC_9_7_add_exits_0_when_stdout_cannot_encode_name(self):
        r = self.run_cli("add", "José", "1", "Ben", env={"PYTHONIOENCODING": "ascii"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(self.read(), doc(exp("José", 100, "Ben")))

    @unittest.skipUnless(os.path.exists("/dev/full"), "needs /dev/full")
    def test_R8_list_and_settle_exit_1_when_stdout_fails(self):
        self.write(OLD)
        for command in ("list", "settle"):
            with self.subTest(command), open("/dev/full", "w") as full:
                r = self.run_cli(command, stdout=full)
                self.assertEqual(r.returncode, 1, r.stderr)
                self.assertTrue(r.stderr.startswith("error: "), r.stderr)
                self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
