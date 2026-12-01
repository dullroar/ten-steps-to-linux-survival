#!/usr/bin/env python3
"""Test verify.py with one passing example and broken ones.

Run me when: you change verify.py or the case format.
"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
VERIFY = os.path.join(HERE, "verify.py")

CHAPTER = """# Demo chapter

```
$ echo hello > greeting
$ cat greeting
hello
```

```
$ grep -c Truck Invoices/ElevatorTrucks
5
$ ls missing-file
ls: cannot access 'missing-file': No such file or directory
```

```
$ vi notes
```
"""

PASS = """@inventory Demo-b01
@source Demo-b01
@stdout
hello
@file greeting
hello
"""
STALE = """@inventory Demo-b01
@source Demo-b01
@stdout
goodbye
"""
MISSING = """@inventory Demo-b02
@fixture practice
@needs Invoices/NoSuchFile
@script
true
"""
UNEXPECTED = """@inventory Demo-b02
@source Demo-b02
@pick 1,2
"""
INTENDED = """@inventory Demo-b02
@fixture practice
@source Demo-b02
@no-errexit
@exit 2
@stdout
5
@stderr-contains
No such file
"""
KEYS = """@inventory Demo-b03
@script
cat > notes
@keys
first line<CR>second line
@file notes
first line
second line
"""
PRIVILEGED = """@inventory Demo-b01
@script
sudo true
"""
SLOW = """@inventory Demo-b01
@timeout 1
@script
sleep 30
"""
HOMEISO = """@inventory Demo-b01
@script
touch "$HOME/marker"
test "$(ls "$HOME")" = marker
echo "$LC_ALL"
@stdout
C
"""


class VerifyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.book = os.path.join(self.tmp.name, "book")
        self.cases = os.path.join(self.tmp.name, "cases")
        os.makedirs(self.book)
        os.makedirs(self.cases)
        with open(os.path.join(self.book, "Demo.md"), "w") as fh:
            fh.write(CHAPTER)
        self.inv = os.path.join(self.tmp.name, "inventory.tsv")
        with open(self.inv, "w") as fh:
            fh.write("id\tsource\nDemo-b01\tDemo.md\nDemo-b02\tDemo.md\nDemo-b03\tDemo.md\n")

    def tearDown(self):
        self.tmp.cleanup()

    def group(self, name, **cases):
        gdir = os.path.join(self.cases, name)
        os.makedirs(gdir, exist_ok=True)
        for cname, text in cases.items():
            with open(os.path.join(gdir, cname + ".case"), "w") as fh:
                fh.write(text)

    def run_verify(self, *args):
        cmd = [sys.executable, VERIFY, "--cases-dir", self.cases,
               "--book-dir", self.book, "--inventory", self.inv] + list(args)
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        return r.returncode, r.stdout

    def test_passing_example(self):
        self.group("good", a=PASS)
        code, out = self.run_verify("good")
        self.assertEqual(code, 0, out)
        self.assertIn("ok   good/a", out)

    def test_stale_output_fails(self):
        self.group("bad", a=STALE)
        code, out = self.run_verify("bad")
        self.assertEqual(code, 1, out)
        self.assertIn("stdout differs", out)

    def test_missing_fixture_fails(self):
        self.group("bad", a=MISSING)
        code, out = self.run_verify("bad")
        self.assertEqual(code, 1, out)
        self.assertIn("missing fixture", out)

    def test_unexpected_exit_fails(self):
        self.group("bad", a=UNEXPECTED)
        code, out = self.run_verify("bad")
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL bad/a", out)

    def test_intentional_nonzero_exit_passes(self):
        self.group("good", a=INTENDED)
        code, out = self.run_verify("good")
        self.assertEqual(code, 0, out)

    def test_keystrokes_and_saved_artifact(self):
        self.group("good", a=KEYS)
        code, out = self.run_verify("good")
        self.assertEqual(code, 0, out)

    def test_missing_group_fails(self):
        code, out = self.run_verify("nosuch")
        self.assertEqual(code, 1, out)
        self.assertIn("no such group", out)

    def test_zero_cases_fails(self):
        self.group("empty")
        code, out = self.run_verify("empty")
        self.assertEqual(code, 1, out)
        self.assertIn("zero cases", out)

    def test_all_with_no_groups_fails(self):
        code, out = self.run_verify("--all")
        self.assertEqual(code, 1, out)

    def test_all_reports_one_bad_group(self):
        self.group("a_good", a=PASS)
        self.group("b_bad", a=STALE)
        code, out = self.run_verify("--all")
        self.assertEqual(code, 1, out)
        self.assertIn("ok   a_good/a", out)
        self.assertIn("1 of 2 groups passed", out)

    def test_privileged_command_refused(self):
        self.group("bad", a=PRIVILEGED)
        code, out = self.run_verify("bad")
        self.assertEqual(code, 1, out)
        self.assertIn("refused", out)

    def test_timeout_fails(self):
        self.group("bad", a=SLOW)
        code, out = self.run_verify("bad")
        self.assertEqual(code, 1, out)
        self.assertIn("timed out", out)

    def test_home_and_locale_are_isolated(self):
        self.group("good", a=HOMEISO)
        code, out = self.run_verify("good")
        self.assertEqual(code, 0, out)

    def test_unknown_inventory_id_fails(self):
        self.group("bad", a=PASS.replace("@inventory Demo-b01", "@inventory Nope-b99", 1))
        code, out = self.run_verify("bad")
        self.assertEqual(code, 1, out)
        self.assertIn("not in inventory", out)

    def test_source_must_have_commands(self):
        text = PASS.replace("@source Demo-b01", "@source Demo-b03\n@pick 2")
        self.group("bad", a=text)
        code, out = self.run_verify("bad")
        self.assertEqual(code, 1, out)


if __name__ == "__main__":
    unittest.main(verbosity=1)
