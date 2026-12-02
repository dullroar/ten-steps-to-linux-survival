#!/usr/bin/env python3
"""Self-test for check_editions.py: prove that the check catches faults.

Run me when: you change check_editions.py, links.lua, the companion rules in
the Makefile or the front matter of a companion.

The test builds the two companions once in a temporary folder, then damages
copies and expects the check to fail with the right message:

  * a missing artifact;
  * a stale shipped edition (EPUB text changed, PDF replaced by another);
  * a wrong unit order (two units swapped in a guide source, built again);
  * a dead internal EPUB link (a missing file and a missing anchor);
  * a cross-volume link whose printed name does not exist;
  * a missing tool (exit status 2).

Run from anywhere (tools as for check_editions.py):

    python3 course/publishing/test_check_editions.py
    python3 course/publishing/check_editions.py --self-test
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_editions as ce  # noqa: E402


def rewrite_epub(src, dst, change):
    """Copy an EPUB, passing each member's bytes through change(name, data)."""
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w") as zout:
        for info in zin.infolist():
            data = change(info.filename, zin.read(info.filename))
            zout.writestr(info, data, compress_type=info.compress_type)


class EditionChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            ce.check_tools()
        except ce.CannotRun as exc:
            raise unittest.SkipTest("CANNOT RUN: %s" % exc)
        cls.tmp = tempfile.mkdtemp(prefix="editions-test-")
        cls.scratch = os.path.join(cls.tmp, "scratch")
        os.makedirs(cls.scratch)
        ce.copy_sources(cls.scratch)
        problems = ce.Problems()
        assert ce.make_companions(cls.scratch, problems), "scratch build failed"
        cls.expect = ce.Expect(cls.scratch)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def fresh(self, name):
        """A copy of the built editions to damage."""
        dest = os.path.join(self.tmp, name)
        shutil.copytree(os.path.join(self.scratch, "build"), os.path.join(dest, "build"))
        return dest

    # ---------------------------------------------------------------- good

    def test_clean_build_passes_every_check(self):
        problems = ce.Problems()
        ce.check_volumes(self.scratch, self.expect, problems)
        self.assertEqual(problems.items, [])
        shipped = self.fresh("shipped-good")
        ce.compare_shipped(shipped, self.scratch, problems)
        self.assertEqual(problems.items, [])

    # ---------------------------------------------------------------- faults

    def test_missing_artifact_is_caught(self):
        base = self.fresh("missing")
        os.remove(os.path.join(base, ce.rel_artifact("guide", "epub")))
        problems = ce.Problems()
        ce.check_distinct(base, problems)
        self.assertTrue(any("is missing" in p for p in problems.items), problems.items)
        problems = ce.Problems()
        ce.compare_shipped(base, self.scratch, problems)
        self.assertTrue(any("missing" in p and "rebuild" in p for p in problems.items), problems.items)

    def test_empty_artifact_is_caught(self):
        base = self.fresh("empty")
        open(os.path.join(base, ce.rel_artifact("curriculum", "pdf")), "wb").close()
        problems = ce.Problems()
        ce.check_distinct(base, problems)
        self.assertTrue(any("is empty" in p for p in problems.items), problems.items)

    def test_stale_shipped_epub_is_caught(self):
        base = self.fresh("stale-epub")
        path = os.path.join(base, ce.rel_artifact("guide", "epub"))
        old = path + ".old"
        os.rename(path, old)

        def change(name, data):
            if name.endswith("ch005.xhtml"):
                return data.replace(b"Container Bash", b"Container Bosh", 1)
            return data
        rewrite_epub(old, path, change)
        problems = ce.Problems()
        ce.compare_shipped(base, self.scratch, problems)
        self.assertTrue(any("stale" in p and "make companions" in p and "StudyGuide.epub" in p
                            for p in problems.items), problems.items)

    def test_stale_shipped_pdf_is_caught(self):
        base = self.fresh("stale-pdf")
        shutil.copy(os.path.join(base, ce.rel_artifact("curriculum", "pdf")),
                    os.path.join(base, ce.rel_artifact("guide", "pdf")))
        problems = ce.Problems()
        ce.compare_shipped(base, self.scratch, problems)
        self.assertTrue(any("stale" in p and "StudyGuide.pdf" in p for p in problems.items),
                        problems.items)

    def test_wrong_unit_order_is_caught(self):
        swapped = os.path.join(self.tmp, "swapped")
        shutil.copytree(self.scratch, swapped)
        path = os.path.join(swapped, "course/study-guide/files.md")
        with open(path, encoding="utf-8") as fh:
            parts = re.split(r"(?m)^(?=## Unit )", fh.read())
        self.assertGreater(len(parts), 3)
        parts[1], parts[2] = parts[2], parts[1]
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("".join(parts))
        problems = ce.Problems()
        self.assertTrue(ce.make_companions(swapped, problems), problems.items)
        # Expectations come from the real sources; the output has the wrong order.
        problems = ce.Problems()
        ce.check_epub("guide", ce.Epub(os.path.join(swapped, ce.rel_artifact("guide", "epub"))),
                      self.expect, problems)
        self.assertTrue(any("headings differ" in p or "navigation entries differ" in p
                            for p in problems.items), problems.items)
        problems = ce.Problems()
        ce.check_pdf("guide", os.path.join(swapped, ce.rel_artifact("guide", "pdf")),
                     self.expect, problems)
        self.assertTrue(any("out of order" in p for p in problems.items), problems.items)

    def test_dead_internal_epub_links_are_caught(self):
        src = os.path.join(self.scratch, ce.rel_artifact("guide", "epub"))
        with zipfile.ZipFile(src) as zf:  # a real internal link of the front matter
            link = next(m.group(0) for n in zf.namelist() if n.endswith(".xhtml")
                        for m in [re.search(rb'href="ch\d+\.xhtml#u-step-1"', zf.read(n))] if m)
        for label, old, new, message in (
                ("anchor", b'#u-step-1"', b'#no-such-unit"', "anchor that does not exist"),
                ("file", link, b'href="ch999.xhtml#u-step-1"', "not in the EPUB")):
            dst = os.path.join(self.tmp, "dead-%s.epub" % label)
            hits = []

            def change(name, data):
                if name.endswith(".xhtml") and old in data and not hits:
                    hits.append(name)
                    return data.replace(old, new, 1)
                return data
            rewrite_epub(src, dst, change)
            self.assertTrue(hits, "the test link %r is not in the EPUB" % old)
            problems, _ = ce.Epub(dst).link_problems()
            self.assertTrue(any(message in p for p in problems), (label, problems))

    def test_identifier_split_across_lines_is_caught(self):
        known = {"U-Step08-logs", "U-Step08"}
        bad = ("Guide: unit U-Step08, unit U-Step08-\nlogs and C-Step02-\n014 and unit U-Step08\nlogs.\n"
               "Coverage C-Step02-014..C-Step02-\n020 and C-Step01-005..C-Step01-\n010.\f")
        self.assertEqual(len(ce.split_identifiers(bad, known)), 5, ce.split_identifiers(bad, known))
        good = ("Guide: unit U-Step08 and unit U-Step08-logs, covering C-Step02-014..\n"
                "C-Step02-020 and module M07\nlogs are fine.\f")
        self.assertEqual(ce.split_identifiers(good, known), [])
        # The real PDFs hold no split identifier.
        for volume in ce.VOLUMES:
            text = ce.pdf_text(os.path.join(self.scratch, ce.rel_artifact(volume, "pdf")))
            ids = {i for i, _ in self.expect.units} | {i for i, _ in self.expect.modules}
            self.assertEqual(ce.split_identifiers(text, ids), [])

    def test_dead_pdf_link_is_caught(self):
        # A link annotation whose named destination does not exist, in a
        # minimal uncompressed file (the real PDFs keep these in streams).
        path = os.path.join(self.tmp, "dead-link.pdf")
        with open(path, "wb") as fh:
            fh.write(b"%PDF-1.5\n<</Subtype/Link/A<</S/GoTo/D(u-step02)>>>>\n"
                     b"<</Subtype/Link/A<</S/GoTo/D(u-gone)>>>>\n"
                     b"<</Names[(u-step02) 4 0 R]>>\n")
        dead, bad_uris, wanted = ce.pdf_link_problems(path)
        self.assertEqual((dead, bad_uris, wanted), (["u-gone"], [], 2))
        # The real PDFs have no dead link and a destination for each one.
        for volume in ce.VOLUMES:
            dead, bad_uris, wanted = ce.pdf_link_problems(
                os.path.join(self.scratch, ce.rel_artifact(volume, "pdf")))
            self.assertEqual((dead, bad_uris), ([], []))
            self.assertGreater(wanted, 5)

    def test_cross_volume_link_to_a_missing_section_is_caught(self):
        expect = ce.Expect(self.scratch)
        expect.links["guide"].append(("No Such Chapter Heading", "../../Step02.md#no-such"))
        expect.links["curriculum"].append(("U-Nothing", "study-guide/files.md#u-nothing"))
        _, problems = expect.printed_phrases("guide")
        self.assertTrue(any("not a heading" in p for p in problems), problems)
        _, problems = expect.printed_phrases("curriculum")
        self.assertTrue(any("does not name a unit" in p for p in problems), problems)

    def test_missing_printed_navigation_is_caught(self):
        expect = ce.Expect(self.scratch)
        expect.links["guide"].append(("Looking at Files", "../../Step02.md#looking-at-files"))
        epub = ce.Epub(os.path.join(self.scratch, ce.rel_artifact("guide", "epub")))
        problems = ce.Problems()
        text = ce.squash(epub.text()).replace(ce.squash('section Looking at Files'), "")
        ce.check_text("guide", "EPUB test", text, expect, problems, plain="")
        self.assertTrue(any("is not printed as" in p for p in problems.items), problems.items)

    def test_missing_tool_exits_with_status_2(self):
        empty = os.path.join(self.tmp, "empty-path")
        os.makedirs(empty)
        res = subprocess.run([sys.executable, os.path.join(HERE, "check_editions.py")],
                             env={"PATH": empty}, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True)
        self.assertEqual(res.returncode, 2, res.stdout)
        self.assertIn("CANNOT RUN", res.stdout)


if __name__ == "__main__":
    try:
        ce.check_tools()
    except ce.CannotRun as exc:
        print("CANNOT RUN: %s" % exc)
        sys.exit(2)
    unittest.main(verbosity=2)
