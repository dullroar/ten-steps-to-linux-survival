#!/usr/bin/env python3
"""Tests for check.py. Run me when: you change check.py or README.md here.

Each test builds a miniature repository in a temporary directory, changes it
in one way and expects the matching failure. Python standard library only.
"""
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check  # noqa: E402

BOOK = check.BOOK_NAME
HEAD = "id\tlegacy\tbase_loc\tcur_loc\tanchor\theading\tkind\taction\tstart_state\ttools\texpected_status\tobservable\tbinding\treason"

CHAPTER_HEADING = {s: "Chapter %s" % s for g in check.GROUPS.values() for s in g}
CHAPTER_HEADING["Step02"] = 'File Under "Directories"'
CHAPTER_HEADING["Appendices"] = "Appendices"


def chapter_text(stem):
    t = "# %s\n\nText.\n\n```bash\n# not a heading\n```\n" % CHAPTER_HEADING[stem]
    if stem == "Appendices":
        t += "\n## Cheat Sheet{.unnumbered}\n\nTable.\n\n## Examples{.unnumbered}\n\n### Keep It Simple{.unnumbered}\n\nText.\n"
    return t


def anchor(stem):
    return check.slug(CHAPTER_HEADING[stem])


def shard_text(group):
    rows = [HEAD]
    for stem in check.GROUPS[group]:
        kinds = ["exercise", "error", "check", "variation", "narrative"]
        for n, k in enumerate(kinds, 1):
            rows.append("\t".join(["C-%s-%03d" % (stem, n), "-", "new", "%s.md:1#prose" % stem, "x",
                                   "h", k, "a", "s", "none", "0", "o", "-", "-"]))
    return "\n".join(rows) + "\n"


def unit_text(stem, group, uid=None, book_heading=None, book_anchor=None, covers=None):
    uid = uid or "U-" + stem
    bh = book_heading or CHAPTER_HEADING[stem]
    ba = book_anchor or anchor(stem)
    if stem == "Appendices" and not book_heading:
        bh, ba = "Examples", "examples"
    covers = covers or "C-%s-001..C-%s-004" % (stem, stem)
    return f"""## Unit {uid}: Unit for {stem} {{#{uid.lower()}}}

**Book:** *{BOOK}*, [{bh}](../../{stem}.md#{ba})

**Objective:** Do the thing.

**Lab:** Directory: `~/practice`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell
```

*Container Bash:*

```sh
cd ~/practice
```

**Predict:** Write a guess.

**Trace:** Covers C-{stem}-001.

*Container Bash:*

```sh
ls /
```

*Output:*

```text
etc
```

**Vary:** Try a failure.

*Container Bash:*

```sh
ls /nope
```

**Expect:** An error, status 2.

**Diagnose:** Check the directory.

**Reset:** Type exit.

**Check:** What did you see? Answer: etc.

**Covers:** {covers}

"""


def guide_text(group, **kw):
    t = (f"# Study guide: {group}\n\nPart of *{check.GUIDE_NAME}*, a companion to *{BOOK}*. "
         f"Route: *{check.CURRICULUM_NAME}* ([curriculum](../curriculum.md)).\n\n")
    for stem in check.GROUPS[group]:
        if stem in check.NO_UNIT_REQUIRED:
            continue
        extra = dict(kw if stem == check.GROUPS[group][-1] else {})
        if stem == "Step01":
            extra["covers"] = "C-Step01-001..C-Step01-004 C-Colophon-001..C-Colophon-004"
        t += unit_text(stem, group, **extra)
    return t


def module_text(i, stem, uid_group):
    return f"""### Module M{i:02d}: Learn {stem} {{#m{i:02d}}}

**Prerequisites:** None.

**Time:** {i * 30} minutes.

**Read:** [{CHAPTER_HEADING[stem]}](../{stem}.md#{anchor(stem)})

**Guide:** [U-{stem}](study-guide/{uid_group}.md#u-{stem.lower()})

**Lab:**

*Container Bash:*

```sh
ls /
```

**Checkpoint:** Explain it.

**Remediation:** Repeat the unit.

**Evidence:** A log line.

"""


def curriculum_text():
    t = f"""# Curriculum

For *{BOOK}* and *{check.GUIDE_NAME}*.

## Audience and prerequisites

A beginner.

## Outcomes

You can use the shell.

## Route

"""
    i = 0
    for stem in check.BOOK_ORDER:
        i += 1
        g = next(g for g, s in check.GROUPS.items() if stem in s)
        t += module_text(i, stem, g)
    t += """## Evidence log

| Prediction | Command | Observed |
| --- | --- | --- |
| a | b | c |

Filled example:

| Prediction | Command | Observed |
| --- | --- | --- |
| I expect etc | `ls /` | etc listed |

## Capstone

### Expected artifacts

* report.txt

### Rubric

| Criterion | Points |
| --- | --- |
| Files made | 2 |
| Report correct | 2 |
| Error understood | 2 |

Passing score: 4
"""
    return t


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def build(root):
    for g, stems in check.GROUPS.items():
        for s in stems:
            write(os.path.join(root, s + ".md"), chapter_text(s))
        write(os.path.join(root, "exercises/linux/coverage/catalog", g + ".tsv"), shard_text(g))
        write(os.path.join(root, "course/study-guide", g + ".md"), guide_text(g))
    write(os.path.join(root, "course/curriculum.md"), curriculum_text())


def run(root, *args):
    buf = io.StringIO()
    code = check.run(["--root", root] + list(args), out=buf)
    return code, buf.getvalue()


def edit(path, old, new, count=1):
    with open(path, encoding="utf-8") as fh:
        t = fh.read()
    assert old in t, "fixture does not contain %r" % old
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(t.replace(old, new, count))


def readme_block(heading):
    with open(os.path.join(HERE, "README.md"), encoding="utf-8") as fh:
        t = fh.read()
    i = t.index("### " + heading)
    m = re.search(r"^~~~~markdown\n(.*?)^~~~~$", t[i:], re.S | re.M)
    return m.group(1)


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="course-check-")
        self.root = os.path.join(self.tmp, "repo")
        build(self.root)
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def p(self, *parts):
        return os.path.join(self.root, *parts)

    def guide(self, group="files"):
        return self.p("course/study-guide", group + ".md")

    def assertFails(self, args, needle, code=1):
        c, out = run(self.root, *args)
        self.assertEqual(c, code, out)
        self.assertIn(needle, out)


class Valid(Fixture):
    def test_valid_guide_groups(self):
        for g in check.GROUPS:
            c, out = run(self.root, "guide", g)
            self.assertEqual((c, g), (0, g), out)

    def test_valid_curriculum_and_all(self):
        self.assertEqual(run(self.root, "curriculum")[0], 0, run(self.root, "curriculum")[1])
        c, out = run(self.root, "all")
        self.assertEqual(c, 0, out)
        self.assertEqual(run(self.root, "guide", "all")[0], 0)

    def test_colophon_needs_no_unit_but_its_rows_need_mapping(self):
        # Colophon has bound rows in the shard; the valid fixture has no Colophon unit.
        c, out = run(self.root, "guide", "start")
        self.assertEqual(c, 0, out)
        edit(self.guide("start"), "C-Colophon-001..C-Colophon-004", "C-Colophon-002..C-Colophon-004")
        self.assertFails(["guide", "start"], "coverage ID C-Colophon-001 (exercise) is not mapped")

    def test_readme_unit_is_valid(self):
        write(self.guide("files"), guide_text("files").split("## Unit")[0] + readme_block("Smallest valid unit"))
        c, out = run(self.root, "guide", "files")
        self.assertEqual(c, 0, out)

    def test_readme_module_is_valid(self):
        path = self.p("course/curriculum.md")
        with open(path, encoding="utf-8") as fh:
            t = fh.read()
        start = t.index("### Module M04")
        end = t.index("### Module M05")
        block = readme_block("Smallest valid module").replace("M01", "M04").replace("{#m01}", "{#m04}")
        t = t[:start] + block + "\n" + t[end:]
        write(path, t)
        c, out = run(self.root, "curriculum")
        self.assertEqual(c, 0, out)


class GuideBroken(Fixture):
    def test_missing_unit(self):
        g = self.guide("search")
        with open(g, encoding="utf-8") as fh:
            t = fh.read()
        i = t.index("## Unit U-Step04")
        j = t.index("## Unit U-Step05")
        write(g, t[:i] + t[j:])
        self.assertFails(["guide", "search"], "missing unit for Step04.md")

    def test_missing_guide_file(self):
        os.remove(self.guide("files"))
        self.assertFails(["guide", "files"], "missing guide file")
        self.assertFails(["all"], "missing guide file")

    def test_unknown_coverage_id(self):
        edit(self.guide(), "C-Step02-001..C-Step02-004", "C-Step02-001..C-Step02-004 C-Step02-777")
        self.assertFails(["guide", "files"], "unknown coverage ID C-Step02-777")

    def test_unknown_range_end(self):
        edit(self.guide(), "C-Step02-001..C-Step02-004", "C-Step02-001..C-Step02-099")
        self.assertFails(["guide", "files"], "unknown coverage ID C-Step02-099")

    def test_out_of_group_id(self):
        edit(self.guide(), "C-Step02-001..C-Step02-004", "C-Step02-001..C-Step02-004 C-Step03-001")
        self.assertFails(["guide", "files"], "out-of-group coverage ID C-Step03-001")

    def test_unmapped_row(self):
        edit(self.guide(), "C-Step02-001..C-Step02-004", "C-Step02-001..C-Step02-003")
        self.assertFails(["guide", "files"], "coverage ID C-Step02-004 (variation) is not mapped")

    def test_range_counts_rows_between_ends(self):
        edit(self.guide(), "**Covers:** C-Step02-001..C-Step02-004", "**Covers:** C-Step02-001 C-Step02-002..C-Step02-004")
        self.assertEqual(run(self.root, "guide", "files")[0], 0)
        edit(self.guide(), "C-Step02-002..C-Step02-004", "C-Step02-004..C-Step02-002")
        self.assertFails(["guide", "files"], "is reversed")

    def test_incorrect_chapter_heading(self):
        edit(self.guide(), '[File Under "Directories"]', "[Some Other Heading]")
        self.assertFails(["guide", "files"], "incorrect chapter heading")

    def test_incorrect_chapter_anchor(self):
        edit(self.guide(), "#file-under-directories", "#wrong")
        self.assertFails(["guide", "files"], "anchor #wrong is not the id of heading")

    def test_chapter_of_other_group(self):
        edit(self.guide(), "../../Step02.md#file-under-directories)", "../../Step03.md#chapter-step03)")
        edit(self.guide(), '[File Under "Directories"]', "[Chapter Step03]")
        self.assertFails(["guide", "files"], "incorrect chapter target Step03.md")

    def test_appendix_practice_needed(self):
        edit(self.guide("admin"), "[Examples](../../Appendices.md#examples)", "[Cheat Sheet](../../Appendices.md#cheat-sheet)")
        self.assertFails(["guide", "admin"], "no unit for appendix practice")

    def test_unresolved_link(self):
        edit(self.guide(), "**Objective:** Do the thing.", "**Objective:** See [x](../../NoSuch.md).")
        self.assertFails(["guide", "files"], "unresolved link target: ../../NoSuch.md")

    def test_unresolved_anchor(self):
        edit(self.guide(), "**Objective:** Do the thing.", "**Objective:** See [x](../../Step02.md#nope).")
        self.assertFails(["guide", "files"], "unresolved anchor #nope")

    def test_link_to_built_file(self):
        write(self.p("build/pdf/x.pdf"), "x")
        edit(self.guide(), "**Objective:** Do the thing.", "**Objective:** See [x](../../build/pdf/x.pdf).")
        self.assertFails(["guide", "files"], "depends on a built file")

    def test_missing_curriculum_link(self):
        edit(self.guide(), "([curriculum](../curriculum.md))", "")
        self.assertFails(["guide", "files"], "must name")

    def test_missing_field(self):
        edit(self.guide(), "**Reset:** Type exit.\n", "")
        self.assertFails(["guide", "files"], "lacks the Reset field")

    def test_self_check_needs_answer(self):
        edit(self.guide(), "Answer: etc.", "Think about it.")
        self.assertFails(["guide", "files"], "needs an 'Answer:' or 'Evidence:'")

    def test_unlabeled_fence(self):
        edit(self.guide(), "*Output:*\n\n```text", "```text")
        self.assertFails(["guide", "files"], "has no label line")

    def test_host_command_in_container_block(self):
        edit(self.guide(), "*Container Bash:*\n\n```sh\ncd ~/practice", "*Container Bash:*\n\n```sh\nbash exercises/linux/env/docker.sh shell\ncd ~/practice")
        self.assertFails(["guide", "files"], "runs a host command")

    def test_lab_needs_container_block_and_directory(self):
        edit(self.guide(), "**Lab:** Directory: `~/practice`", "**Lab:** Somewhere.")
        c, out = run(self.root, "guide", "files")
        self.assertIn("Lab field needs a 'Directory:' line", out)

    def test_trace_needs_id(self):
        edit(self.guide(), "**Trace:** Covers C-Step02-001.", "**Trace:** Covers nothing.")
        self.assertFails(["guide", "files"], "Trace cites no coverage ID")

    def test_bad_anchor_and_duplicate_id(self):
        edit(self.guide(), "{#u-step02}", "{#unit-two}")
        self.assertFails(["guide", "files"], "needs the anchor {#u-step02}")
        edit(self.guide(), "{#unit-two}", "{#u-step02}")
        with open(self.guide(), encoding="utf-8") as fh:
            t = fh.read()
        write(self.guide(), t + t[t.index("## Unit"):])
        self.assertFails(["guide", "files"], "duplicate unit ID U-Step02")


class CurriculumLink(Fixture):
    def test_guide_mode_defers_missing_curriculum(self):
        os.remove(self.p("course/curriculum.md"))
        c, out = run(self.root, "guide", "files")
        self.assertEqual(c, 0, out)
        self.assertIn("NOTE", out)
        self.assertIn("`curriculum` and `all`", out)
        self.assertEqual(run(self.root, "guide", "all")[0], 0)

    def test_guide_mode_still_fails_other_missing_target(self):
        os.remove(self.p("course/curriculum.md"))
        edit(self.guide(), "**Objective:** Do the thing.", "**Objective:** See [x](../other.md).")
        self.assertFails(["guide", "files"], "unresolved link target: ../other.md")

    def test_all_fails_without_curriculum(self):
        os.remove(self.p("course/curriculum.md"))
        c, out = run(self.root, "all")
        self.assertEqual(c, 1, out)
        self.assertIn("missing curriculum file", out)
        self.assertIn("unresolved link target: ../curriculum.md", out)

    def test_bad_anchor_into_existing_curriculum_fails_in_guide_mode(self):
        edit(self.guide(), "(../curriculum.md)", "(../curriculum.md#nope)")
        self.assertFails(["guide", "files"], "unresolved anchor #nope")


class CurriculumBroken(Fixture):
    def cur(self):
        return self.p("course/curriculum.md")

    def test_module_without_lab(self):
        edit(self.cur(), "**Lab:**\n\n*Container Bash:*\n\n```sh\nls /\n```\n\n", "", 1)
        self.assertFails(["curriculum"], "module M01 lacks the Lab field")

    def test_module_lab_without_action(self):
        edit(self.cur(), "**Lab:**\n\n*Container Bash:*\n\n```sh\nls /\n```\n\n", "**Lab:** Think about it.\n\n", 1)
        self.assertFails(["curriculum"], "module M01: Lab needs a lab action")

    def test_missing_capstone_rubric(self):
        with open(self.cur(), encoding="utf-8") as fh:
            t = fh.read()
        write(self.cur(), t[:t.index("### Rubric")])
        self.assertFails(["curriculum"], "Capstone lacks the 'rubric' subsection")

    def test_rubric_needs_passing_score(self):
        edit(self.cur(), "Passing score: 4", "")
        self.assertFails(["curriculum"], "Passing score")

    def test_missing_capstone(self):
        with open(self.cur(), encoding="utf-8") as fh:
            t = fh.read()
        write(self.cur(), t[:t.index("## Capstone")])
        self.assertFails(["curriculum"], "missing section 'capstone'")

    def test_unresolved_link(self):
        edit(self.cur(), "A beginner.", "A beginner. See [x](missing.md).")
        self.assertFails(["curriculum"], "unresolved link target: missing.md")

    def test_unresolved_unit_reference(self):
        edit(self.cur(), "[U-Step02](study-guide/files.md#u-step02)", "[U-Step02-extra](study-guide/files.md#u-step02-extra)")
        self.assertFails(["curriculum"], "guide unit U-Step02-extra does not exist")

    def test_wrong_unit_anchor(self):
        edit(self.cur(), "study-guide/files.md#u-step02)", "study-guide/files.md#u-step02)", 1)
        edit(self.cur(), "(study-guide/files.md#u-step02)", "(study-guide/search.md#u-step02)")
        self.assertFails(["curriculum"], "must target study-guide/files.md#u-step02")

    def test_wrong_reading_heading(self):
        edit(self.cur(), '[File Under "Directories"](../Step02.md', "[Wrong Heading](../Step02.md")
        self.assertFails(["curriculum"], "incorrect reading")

    def test_missing_estimate(self):
        edit(self.cur(), "**Time:** 90 minutes.", "**Time:** soon.")
        c, out = run(self.root, "curriculum")
        self.assertIn("Time needs an estimate", out)

    def test_missing_chapter_module(self):
        with open(self.cur(), encoding="utf-8") as fh:
            t = fh.read()
        i = t.index("### Module M13")
        j = t.index("## Evidence log")
        write(self.cur(), t[:i] + t[j:])
        c, out = run(self.root, "curriculum")
        self.assertEqual(c, 1)
        self.assertIn("no module reads Appendices.md", out)
        self.assertIn("guide unit U-Appendices is not used by any module", out)

    def test_modules_out_of_order(self):
        edit(self.cur(), "### Module M02: Learn Step00 {#m02}", "### Module M05: Learn Step00 {#m02}")
        self.assertFails(["curriculum"], "module M05 is out of order")

    def test_book_order(self):
        with open(self.cur(), encoding="utf-8") as fh:
            t = fh.read()
        a = t.index("### Module M01")
        b = t.index("### Module M02")
        c = t.index("### Module M03")
        write(self.cur(), t[:a] + t[b:c] + t[a:b] + t[c:])
        c, out = run(self.root, "curriculum")
        self.assertIn("out of book order", out)

    def test_evidence_log_needs_filled_example(self):
        edit(self.cur(), "Filled example:", "Next:")
        self.assertFails(["curriculum"], "Evidence log needs a 'Filled example'")

    def test_missing_curriculum_and_all(self):
        os.remove(self.cur())
        self.assertFails(["curriculum"], "missing curriculum file")
        self.assertFails(["all"], "missing curriculum file")

    def test_book_name_for_offline_readers(self):
        edit(self.cur(), check.GUIDE_NAME, "the guide")
        self.assertFails(["curriculum"], "must name")


class CannotRun(Fixture):
    def test_unknown_group(self):
        self.assertFails(["guide", "bogus"], "CANNOT RUN: unknown group", code=2)

    def test_missing_shard(self):
        os.remove(self.p("exercises/linux/coverage/catalog/files.tsv"))
        self.assertFails(["guide", "files"], "CANNOT RUN: missing catalog shard", code=2)

    def test_missing_chapter(self):
        os.remove(self.p("Step02.md"))
        self.assertFails(["guide", "files"], "CANNOT RUN: missing chapter source Step02.md", code=2)

    def test_usage(self):
        self.assertFails([], "CANNOT RUN", code=2)
        self.assertFails(["guide"], "CANNOT RUN", code=2)

    def test_subprocess_exit_codes(self):
        script = os.path.join(HERE, "check.py")
        ok = subprocess.run([sys.executable, script, "--root", self.root, "all"], capture_output=True)
        self.assertEqual(ok.returncode, 0, ok.stdout)
        os.remove(self.p("course/curriculum.md"))
        bad = subprocess.run([sys.executable, script, "--root", self.root, "all"], capture_output=True)
        self.assertEqual(bad.returncode, 1)


class Helpers(unittest.TestCase):
    def test_slug_matches_pandoc(self):
        self.assertEqual(check.slug('File Under "Directories"'), "file-under-directories")
        self.assertEqual(check.slug("How to Get There from Here"), "how-to-get-there-from-here")
        self.assertEqual(check.slug("`ls` and 2 more"), "ls-and-2-more")

    def test_headings_skip_fences_and_dedupe(self):
        hs = check.headings("# A\n\n```\n# not\n```\n\n## B{.unnumbered}\n\n## B{.unnumbered}\n\n## C {#own}\n")
        self.assertEqual([h["id"] for h in hs], ["a", "b", "b-1", "own"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
