#!/usr/bin/env python3
"""Test check.py on temporary synthetic chapters.

Run me when: you change check.py or the coverage contract in README.md.

Each test builds a small chapter, a matching good catalog and a good
replay report in a temporary directory, breaks exactly one thing and
requires the checker to fail with a specific message. The good case must
pass first, so a checker that rejects everything cannot pass these tests.
"""
import csv
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check  # noqa: E402

GROUPS = {"demo": ["Demo"]}

CHAPTER = """# Demo chapter

**Try it:** Make a greeting and read it back.

```bash
$ echo hello > greeting
$ cat greeting
hello
$ ls missing-file
ls: cannot access 'missing-file': No such file or directory
```

Check: the file holds hello. The last command fails on purpose.
Variation: run `wc greeting` to count the words.

```
total 4
-rw-r--r-- 1 me me 6 Jan  1 greeting
```

On Windows, open CMD and type:

```
C:\\> dir
```

![Mascot](images/mascot.png)

A bare glossary term follows.
"""

LEGACY = [("Demo-b01", "Demo.md", "5"), ("Demo-b02", "Demo.md", "18"),
          ("Demo-b03", "Demo.md", "25")]


def row(**kw):
    base = dict(id="", legacy="-", base_loc="-", cur_loc="-", anchor="", heading="Demo",
                kind="exercise", action="-", start_state="empty practice dir",
                tools="none", expected_status="0", observable="stdout shows hello",
                binding="-", reason="-")
    base.update(kw)
    return base


def good_rows(text):
    """One correct row per candidate of TEXT."""
    rows = []
    lines = text.split("\n")
    n = 0
    for c in check.enumerate_candidates(text):
        n += 1
        loc = "Demo.md:%d#%s" % (c["line"], c["tag"])
        if c["end"] != c["line"] and c["tag"] != "fence":
            loc = "Demo.md:%d-%d#%s" % (c["line"], c["end"], c["tag"])
        anchor = check.norm(check.anchor_line(lines, c["line"], c["tag"]))[:30]
        r = row(id="C-Demo-%03d" % n, base_loc=loc, cur_loc=loc, anchor=anchor)
        if c["tag"] == "cmd":
            r["action"] = c["text"]
            if c["text"].startswith("ls missing"):
                r.update(kind="error", expected_status="2",
                         observable="stderr says No such file or directory")
            if c["text"].startswith("echo"):
                r["legacy"] = "Demo-b01"
        elif c["tag"] == "try":
            r.update(action="echo hello > greeting", observable="greeting exists")
        elif c["tag"] == "check":
            r.update(kind="check", action="cat greeting", observable="stdout is hello")
        elif c["tag"] == "variation":
            r.update(kind="variation", action="wc greeting", observable="stdout counts 1 word")
        elif c["tag"] == "image":
            r.update(kind="artwork", reason="Teaching mascot")
        elif c["tag"] == "fence":
            if c["text"].startswith("total"):
                r.update(kind="output", reason="Printed listing only", legacy="Demo-b02")
            elif c["text"].startswith("C:"):
                r.update(kind="platform-excluded", tools="windows",
                         reason="Windows CMD text", legacy="Demo-b03")
            else:
                r["_drop"] = True  # the block is covered by its command rows
        rows.append(r)
    return [r for r in rows if not r.pop("_drop", False)]


def good_report(rows, drop=None):
    out = []
    seq = 0
    for r in rows:
        if r["kind"] not in check.BOUND:
            continue
        seq += 1
        err = r["kind"] == "error"
        out.append(dict(
            row=r["id"], status="pass", assertions="2",
            expected_status=r["expected_status"],
            observed_status="2" if err else "0",
            command=r["action"].split("\n")[0], diagnostic="No such file" if err else "",
            scenario="demo/greeting", seq=str(seq), detail=""))
    return out


class World:
    def __init__(self, test, chapter=CHAPTER):
        self.dir = tempfile.mkdtemp(prefix="coverage-test-")
        test.addCleanup(shutil.rmtree, self.dir, True)
        for d in ("book", "base", "catalog"):
            os.makedirs(os.path.join(self.dir, d))
        self.chapter = chapter
        self.write("book/Demo.md", chapter)
        self.write("base/Demo.md", chapter)
        with open(os.path.join(self.dir, "inventory.tsv"), "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            w.writerow(["id", "source", "line"])
            w.writerows(LEGACY)
        self.rows = good_rows(chapter)
        self.report = good_report(self.rows)

    def write(self, rel, text):
        with open(os.path.join(self.dir, rel), "w", encoding="utf-8") as fh:
            fh.write(text)

    def path(self, rel):
        return os.path.join(self.dir, rel)

    def save(self):
        with open(self.path("catalog/demo.tsv"), "w", newline="") as fh:
            fh.write("\t".join(check.COLUMNS) + "\n")
            for r in self.rows:
                fh.write("\t".join(r[c] for c in check.COLUMNS) + "\n")
        with open(self.path("report.tsv"), "w", newline="") as fh:
            fh.write("\t".join(check.REPORT_COLUMNS) + "\n")
            for r in self.report:
                fh.write("\t".join(r[c] for c in check.REPORT_COLUMNS) + "\n")

    def audit(self):
        self.save()
        reader = check.baseline_reader("", self.path("base"))
        return check.audit_group("demo", self.path("catalog"), self.path("book"),
                                 self.path("inventory.tsv"), reader, GROUPS)[1]

    def results(self):
        self.save()
        rep = check.read_report(self.path("report.tsv"))
        return check.results_group("demo", self.path("catalog"), self.path("book"),
                                   self.path("inventory.tsv"), rep, GROUPS)[1]

    def find(self, **kw):
        for r in self.rows:
            if all(r[k] == v for k, v in kw.items()):
                return r
        raise KeyError(kw)

    def drop(self, **kw):
        self.rows.remove(self.find(**kw))


class Base(unittest.TestCase):
    def assertFails(self, errors, text):
        self.assertTrue(any(text in e for e in errors),
                        "expected a problem containing %r, got %r" % (text, errors))


class GoodCase(Base):
    def test_good_audit_and_results_pass(self):
        w = World(self)
        self.assertEqual(w.audit(), [])
        self.assertEqual(w.results(), [])
        kinds = {r["kind"] for r in w.rows}
        self.assertTrue({"exercise", "error", "check", "variation", "output",
                         "artwork", "platform-excluded"} <= kinds)

    def test_candidates_are_enumerated_from_source(self):
        tags = [(c["tag"], c["line"]) for c in check.enumerate_candidates(CHAPTER)]
        for want in [("try", 3), ("fence", 5), ("cmd", 6), ("cmd", 7), ("cmd", 9),
                     ("check", 13), ("variation", 14), ("fence", 16), ("cmd", 24), ("image", 27)]:
            self.assertIn(want, tags)


class AuditTests(Base):
    def test_missing_fence(self):
        w = World(self)
        w.drop(kind="output")
        self.assertFails(w.audit(), "missing row for fence at Demo.md:16")

    def test_missing_inline_try(self):
        w = World(self)
        w.drop(base_loc="Demo.md:3#try")
        self.assertFails(w.audit(), "missing row for try at Demo.md:3")

    def test_missing_inline_variation(self):
        w = World(self)
        w.drop(kind="variation")
        self.assertFails(w.audit(), "missing row for variation at Demo.md:14")

    def test_missing_row_in_mixed_block(self):
        w = World(self)
        w.drop(cur_loc="Demo.md:7#cmd")
        errs = w.audit()
        self.assertFails(errs, "missing row for cmd at Demo.md:7")
        self.assertEqual(len([e for e in errs if "missing row" in e and "Demo.md:7" in e]), 1)

    def test_missing_row_for_last_command_of_block(self):
        w = World(self)
        w.drop(kind="error")
        self.assertFails(w.audit(), "missing row for cmd at Demo.md:9")

    def test_duplicate_id(self):
        w = World(self)
        w.rows[1]["id"] = w.rows[0]["id"]
        self.assertFails(w.audit(), "duplicate id")

    def test_duplicate_locator(self):
        w = World(self)
        extra = dict(w.rows[2])
        extra["id"] = "C-Demo-099"
        w.rows.append(extra)
        self.assertFails(w.audit(), "duplicate locator")

    def test_stale_locator_after_chapter_edit(self):
        w = World(self)
        w.write("book/Demo.md", "A new first line.\n\n" + CHAPTER)
        errs = w.audit()
        self.assertFails(errs, "stale locator")
        self.assertFails(errs, "missing row for")

    def test_stale_anchor_same_line_number(self):
        w = World(self)
        w.write("book/Demo.md", CHAPTER.replace("echo hello > greeting", "echo bye > greeting"))
        self.assertFails(w.audit(), "stale locator: anchor")

    def test_stale_baseline_locator(self):
        w = World(self)
        w.write("base/Demo.md", "Extra.\n" + CHAPTER)
        errs = w.audit()
        self.assertTrue(any("stale base_loc" in e or "baseline Demo.md" in e for e in errs), errs)

    def test_baseline_candidate_without_row(self):
        w = World(self)
        w.write("base/Demo.md", CHAPTER + "\n```\n$ pwd\n/home/me\n```\n")
        self.assertFails(w.audit(), "baseline Demo.md:")

    def test_removed_baseline_text_needs_a_removed_row(self):
        w = World(self)
        extra = "\n```\n$ pwd\n/home/me\n```\n"
        w.write("base/Demo.md", CHAPTER + extra)
        n = len(CHAPTER.split("\n"))
        w.rows.append(row(id="C-Demo-050", base_loc="Demo.md:%d#cmd" % (n + 2), cur_loc="-",
                          anchor="pwd", kind="removed", reason="Command deleted from the chapter"))
        w.rows.append(row(id="C-Demo-051", base_loc="Demo.md:%d#fence" % (n + 1), cur_loc="-",
                          anchor="pwd", kind="removed", reason="Block deleted from the chapter"))
        self.assertEqual(w.audit(), [])

    def test_falsely_excluded_linux_command(self):
        w = World(self)
        r = w.find(cur_loc="Demo.md:6#cmd")
        r.update(kind="output", reason="Looks like output", action="-", start_state="-",
                 expected_status="-", observable="-")
        self.assertFails(w.audit(), "excludes the command at line 6")

    def test_falsely_excluded_by_wide_output_row(self):
        w = World(self)
        r = w.find(cur_loc="Demo.md:6#cmd")
        r.update(cur_loc="Demo.md:6-10#cmd", kind="narrative", reason="Whole block is narrative")
        self.assertFails(w.audit(), "excludes the command")

    def test_falsely_excluded_marker(self):
        w = World(self)
        r = w.find(cur_loc="Demo.md:3#try")
        r.update(kind="narrative", reason="Prose")
        self.assertFails(w.audit(), "excludes the try marker")

    def test_command_hidden_as_syntax_reference(self):
        w = World(self)
        r = w.find(cur_loc="Demo.md:16#fence")
        r.update(kind="syntax", reason="Syntax listing")
        w.write("book/Demo.md", CHAPTER.replace("total 4", "find . -name x"))
        w.write("base/Demo.md", CHAPTER.replace("total 4", "find . -name x"))
        r["anchor"] = "find . -name x"
        self.assertFails(w.audit(), "starts with a command with operands")

    def test_linux_command_hidden_as_platform_exclusion(self):
        w = World(self)
        r = w.find(cur_loc="Demo.md:6#cmd")
        r.update(kind="platform-excluded", tools="windows", reason="Said to be Windows")
        self.assertFails(w.audit(), "hides the Linux command")

    def test_platform_exclusion_needs_evidence(self):
        w = World(self)
        r = w.find(kind="platform-excluded")
        r["tools"] = "macos"
        self.assertTrue(w.audit())

    def test_genuine_platform_exclusion_passes(self):
        w = World(self)
        self.assertEqual(w.audit(), [])
        self.assertEqual(w.find(kind="platform-excluded")["tools"], "windows")

    def test_bsd_platform_exclusion_with_evidence(self):
        text = "# Demo\n\nOn FreeBSD only:\n\n```\n% pkg install nginx\n```\n"
        w = World(self, text)
        w.rows = [row(id="C-Demo-001", base_loc="Demo.md:5#fence", cur_loc="Demo.md:5#fence",
                      anchor="% pkg install", kind="platform-excluded", tools="bsd",
                      reason="FreeBSD package manager"),
                  row(id="C-Demo-002", base_loc="Demo.md:6#cmd", cur_loc="Demo.md:6#cmd",
                      anchor="pkg install", kind="platform-excluded", tools="bsd",
                      reason="FreeBSD package manager")]
        w.rows[0]["legacy"] = "Demo-b01"
        w.rows[1]["legacy"] = "Demo-b02"
        w.report = []
        errs = w.audit()
        self.assertEqual([e for e in errs if "legacy entry" not in e], [])

    def test_grep_output_is_not_a_decorated_prompt(self):
        text = ("# Demo\n\n```\n$ grep -R pdfinfo .\n"
                "./FileCheckers/ots:# pdfinfo, too.\n"
                "./FileCheckers/pdf:        # pdfinfo again\n"
                "./a.txt:12:# pdfinfo line\n"
                "me@host:~$ pwd\n"
                "me@host:/tmp# ls\n"
                "~ $ ls\n"
                "/tmp # ls\n```\n")
        tags = [(c["tag"], c["line"]) for c in check.enumerate_candidates(text)]
        cmds = [l for t, l in tags if t == "cmd"]
        self.assertEqual(cmds, [4, 8, 9, 10, 11])
        w = World(self, text)
        w.rows = [row(id="C-Demo-001", base_loc="Demo.md:3#fence", cur_loc="Demo.md:3#fence",
                      anchor="grep -R", kind="exercise", action="grep -R pdfinfo .", legacy="Demo-b01")]
        w.rows[0]["cur_loc"] = w.rows[0]["base_loc"] = "Demo.md:3#fence"
        for i, ln in enumerate((4, 8, 9, 10, 11), 2):
            lines = text.split("\n")
            w.rows.append(row(id="C-Demo-%03d" % i, base_loc="Demo.md:%d#cmd" % ln,
                              cur_loc="Demo.md:%d#cmd" % ln,
                              anchor=check.norm(lines[ln - 1])[:12], action=lines[ln - 1]))
        w.rows.append(row(id="C-Demo-020", base_loc="Demo.md:5-7#prose", cur_loc="Demo.md:5-7#prose",
                          anchor="FileCheckers/ots", kind="output", reason="grep output lines"))
        errs = [e for e in w.audit() if "legacy entry" not in e]
        self.assertEqual(errs, [])
        # a real decorated-prompt command is still required, and still protected
        w.drop(cur_loc="Demo.md:9#cmd")
        self.assertFails(w.audit(), "missing row for cmd at Demo.md:9")
        w.rows.append(row(id="C-Demo-021", base_loc="Demo.md:9#cmd", cur_loc="Demo.md:9#cmd",
                          anchor="me@host", kind="output", reason="Looks like output"))
        self.assertFails(w.audit(), "excludes the command at line 9")

    def test_output_only_row(self):
        w = World(self)
        out = w.find(kind="output")
        self.assertEqual(out["cur_loc"], "Demo.md:16#fence")
        self.assertEqual(w.audit(), [])
        out["cur_loc"] = out["base_loc"] = "Demo.md:16#fence"
        out["kind"] = "exercise"
        out.update(action="-")
        self.assertFails(w.audit(), "needs action")

    def test_unknown_kind_and_bad_binding(self):
        w = World(self)
        w.rows[2]["kind"] = "reference"
        self.assertFails(w.audit(), "unknown kind")
        w = World(self)
        w.find(cur_loc="Demo.md:6#cmd")["binding"] = "not a binding"
        self.assertFails(w.audit(), "binding")

    def test_legacy_link_must_exist_and_be_complete(self):
        w = World(self)
        w.find(cur_loc="Demo.md:6#cmd")["legacy"] = "Demo-b99"
        self.assertFails(w.audit(), "not in the legacy inventory")
        w = World(self)
        w.find(kind="output")["legacy"] = "-"
        self.assertFails(w.audit(), "linked by no row")

    def test_blocked_row_is_reported_and_needs_a_decision(self):
        w = World(self)
        r = w.find(cur_loc="Demo.md:7#cmd")
        r.update(kind="blocked", reason="blocked: needs a kernel; decision: accept lifecycle demo?")
        self.assertEqual(w.audit(), [])
        self.assertFails(w.results(), "BLOCKED")
        r["reason"] = "cannot do it"
        self.assertFails(w.audit(), "blocked row's reason")

    def test_missing_shard_fails_audit(self):
        w = World(self)
        errs = subprocess.run(
            [sys.executable, os.path.join(HERE, "check.py"), "audit", "network",
             "--catalog-dir", w.path("catalog"), "--book-dir", w.path("book"),
             "--inventory", w.path("inventory.tsv"), "--baseline-dir", w.path("base")],
            capture_output=True, text=True)
        self.assertEqual(errs.returncode, 2, errs.stdout)
        self.assertIn("catalog shard is missing", errs.stdout)

    def test_audit_all_requires_seven_shards(self):
        w = World(self)
        w.save()
        shutil.copy(w.path("catalog/demo.tsv"), w.path("catalog/start.tsv"))
        out = subprocess.run(
            [sys.executable, os.path.join(HERE, "check.py"), "audit", "all",
             "--catalog-dir", w.path("catalog"), "--book-dir", w.path("book"),
             "--inventory", w.path("inventory.tsv"), "--baseline-dir", w.path("base")],
            capture_output=True, text=True)
        self.assertEqual(out.returncode, 2)
        for g in ("files", "search", "editor", "network", "operations", "admin"):
            self.assertIn(g, out.stdout)

    def test_unknown_group_and_group_table(self):
        self.assertEqual(sorted(check.GROUPS), ["admin", "editor", "files", "network",
                                                "operations", "search", "start"])
        self.assertEqual(check.GROUPS["search"], ["Step03", "Step04", "Step05"])
        self.assertEqual(check.main(["audit", "nogroup"]), 2)


class ResultsTests(Base):
    def test_missing_result(self):
        w = World(self)
        w.report = [r for r in w.report if r["row"] != w.find(cur_loc="Demo.md:7#cmd")["id"]]
        self.assertFails(w.results(), "missing result")

    def test_duplicate_result(self):
        w = World(self)
        w.report.append(dict(w.report[0]))
        self.assertFails(w.results(), "duplicate result")

    def test_unknown_row_in_report(self):
        w = World(self)
        w.report.append(dict(w.report[0], row="C-Demo-777"))
        self.assertFails(w.results(), "unknown row")

    def test_failed_and_skipped_status(self):
        for status in ("fail", "skip", "timeout"):
            w = World(self)
            w.report[0]["status"] = status
            self.assertFails(w.results(), "expected pass")

    def test_wrong_error_status(self):
        w = World(self)
        rid = w.find(kind="error")["id"]
        rep = next(r for r in w.report if r["row"] == rid)
        rep["observed_status"] = "0"
        self.assertFails(w.results(), "observed status 0, expected 2")
        rep["observed_status"] = "1"
        self.assertFails(w.results(), "observed status 1, expected 2")

    def test_error_masked_by_later_success(self):
        w = World(self)
        rid = w.find(kind="error")["id"]
        rep = next(r for r in w.report if r["row"] == rid)
        rep["observed_status"] = "0"
        w.find(kind="error")["expected_status"] = "nonzero"
        rep["expected_status"] = "nonzero"
        self.assertFails(w.results(), "the command succeeded")

    def test_error_needs_a_diagnostic(self):
        w = World(self)
        rid = w.find(kind="error")["id"]
        next(r for r in w.report if r["row"] == rid)["diagnostic"] = ""
        self.assertFails(w.results(), "needs the observed diagnostic")

    def test_report_cannot_relax_the_expectation(self):
        w = World(self)
        rid = w.find(kind="error")["id"]
        rep = next(r for r in w.report if r["row"] == rid)
        rep["expected_status"] = "0"
        rep["observed_status"] = "0"
        self.assertFails(w.results(), "catalog says")

    def test_unrelated_command(self):
        w = World(self)
        rid = w.find(cur_loc="Demo.md:7#cmd")["id"]
        next(r for r in w.report if r["row"] == rid)["command"] = "true"
        self.assertFails(w.results(), "unrelated")

    def test_key_only_action_needs_the_literal_key(self):
        w = World(self)
        target = w.find(cur_loc="Demo.md:7#cmd")
        target["action"] = "$"
        rep = next(r for r in w.report if r["row"] == target["id"])
        rep["command"] = "$ (vi move.txt)"
        self.assertEqual(w.results(), [])
        rep["command"] = "vi move.txt"
        self.assertFails(w.results(), "unrelated")
        rep["command"] = "true"
        self.assertFails(w.results(), "unrelated")

    def test_pass_with_zero_assertions(self):
        w = World(self)
        for bad in ("0", "", "many"):
            w.report[0]["assertions"] = bad
            self.assertFails(w.results(), "assertions")

    def test_scenario_binding_and_order(self):
        w = World(self)
        target = w.find(cur_loc="Demo.md:6#cmd")
        target["binding"] = "demo/greeting"
        self.assertEqual(w.results(), [])
        next(r for r in w.report if r["row"] == target["id"])["scenario"] = "demo/other"
        self.assertFails(w.results(), "differs from the catalog binding")
        w = World(self)
        w.report[0]["seq"], w.report[1]["seq"] = w.report[1]["seq"], w.report[0]["seq"]
        self.assertFails(w.results(), "out of catalog order")

    def test_one_scenario_binds_many_rows(self):
        w = World(self)
        scen = {r["scenario"] for r in w.report}
        self.assertEqual(scen, {"demo/greeting"})
        self.assertGreater(len(w.report), 4)
        self.assertEqual(w.results(), [])

    def test_stale_current_source_fails_results(self):
        w = World(self)
        w.write("book/Demo.md", "New line.\n" + CHAPTER)
        self.assertFails(w.results(), "stale locator")

    def test_missing_report_exits_2(self):
        self.assertEqual(check.main(["results", "files", "/nonexistent/report.tsv"]), 2)


class EndToEndCli(Base):
    def test_cli_with_a_real_group_name(self):
        w = World(self)
        os.rename(w.path("book/Demo.md"), w.path("book/Step02.md"))
        os.rename(w.path("base/Demo.md"), w.path("base/Step02.md"))
        text = w.chapter
        rows = []
        for r in good_rows(text):
            r = dict(r)
            for k in ("base_loc", "cur_loc"):
                r[k] = r[k].replace("Demo.md", "Step02.md")
            r["id"] = r["id"].replace("C-Demo", "C-Step02")
            rows.append(r)
        report = good_report(rows)
        leg = os.path.join(w.dir, "inventory.tsv")
        with open(leg, "w", newline="") as fh:
            fh.write("id\tsource\tline\nStep02-b01\tStep02.md\t5\nStep02-b02\tStep02.md\t16\nStep02-b03\tStep02.md\t25\n")
        for r in rows:
            if r["legacy"] != "-":
                r["legacy"] = r["legacy"].replace("Demo", "Step02")
        with open(w.path("catalog/files.tsv"), "w", newline="") as fh:
            fh.write("\t".join(check.COLUMNS) + "\n")
            for r in rows:
                fh.write("\t".join(r[c] for c in check.COLUMNS) + "\n")
        with open(w.path("report.tsv"), "w", newline="") as fh:
            fh.write("\t".join(check.REPORT_COLUMNS) + "\n")
            for r in report:
                fh.write("\t".join(r[c] for c in check.REPORT_COLUMNS) + "\n")
        common = ["--catalog-dir", w.path("catalog"), "--book-dir", w.path("book"), "--inventory", leg]
        script = os.path.join(HERE, "check.py")
        a = subprocess.run([sys.executable, script, "audit", "files"] + common +
                           ["--baseline-dir", w.path("base")], capture_output=True, text=True)
        self.assertEqual(a.returncode, 0, a.stdout)
        r = subprocess.run([sys.executable, script, "results", "files", w.path("report.tsv")] + common,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)
        os.remove(w.path("report.tsv"))
        r = subprocess.run([sys.executable, script, "results", "files", w.path("report.tsv")] + common,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main(verbosity=1)
