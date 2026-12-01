#!/usr/bin/env python3
"""Build every reader edition in scratch space and check the results.

Run me when: the chapter sources, Makefile, TeX includes or slides change, and
before the reader editions in build/ are committed.

The check copies the repository (minus build/ and reveal.js/) to a temporary
directory, forces fresh Markdown, HTML, EPUB, PDF and Beamer builds with the
project Makefile, and then checks:

  * the tools are present (make, pandoc 3 or newer, xelatex, makeindex,
    pdftotext) and every required target builds;
  * the generated README equals the Markdown edition, and both equal the
    tracked copies (a difference means a stale binary or edition);
  * every chapter heading and every "Try it" and "Check" paragraph of the
    sources appears the same number of times in each output, and the
    "Try it" markers are unique;
  * image, stylesheet and exercise references resolve in each output's own
    distribution context (the repository for Markdown and README, the
    html/ folder for HTML, the archive for EPUB).

A missing tool, a stale tracked file or a failed target exits nonzero. The
working tree is never written to. Run from anywhere:

    python3 exercises/linux/check_book.py [--keep]
"""

import argparse
import html.parser
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BOOK = "TenStepsToLinuxSurvival"
SLIDES = "TenStepsToLinuxSurvivalSlides"
OUT = {
    "markdown": "build/markdown/%s.md" % BOOK,
    "html": "build/html/%s.html" % BOOK,
    "epub": "build/epub/%s.epub" % BOOK,
    "pdf": "build/pdf/%s.pdf" % BOOK,
    "beamer": "build/slides/beamer/%s.pdf" % SLIDES,
}
SKIP_COPY = ("build/", "reveal.js/")
TOOLS = ("make", "pandoc", "xelatex", "makeindex", "pdftotext", "git")
MARK_WORDS = 16

problems = []


def fail(msg):
    problems.append(msg)
    print("FAIL: " + msg)


def note(msg):
    print(msg)


# ---------------------------------------------------------------- helpers

def words(text, limit=None):
    text = unicodedata.normalize("NFKC", text)
    found = re.findall(r"[A-Za-z0-9]+", text)
    return found if limit is None else found[:limit]


def flat(text):
    return " " + " ".join(words(text)) + " "


def run(cmd, cwd, timeout=1800):
    return subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, timeout=timeout)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def readb(path):
    with open(path, "rb") as fh:
        return fh.read()


class TextAndLinks(html.parser.HTMLParser):
    """Collect visible text and local references from HTML or XHTML."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text = []
        self.refs = []
        self.h1 = []
        self._in_h1 = False
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self._skip += 1
        if tag == "h1":
            self._in_h1 = True
            self.h1.append("")
        for key in ("src", "href"):
            if key in a and a[key]:
                self.refs.append((tag, key, a[key]))

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        if tag == "h1":
            self._in_h1 = False

    def handle_data(self, data):
        if self._skip:
            return
        self.text.append(data)
        if self._in_h1:
            self.h1[-1] += data


def parse_html(text):
    p = TextAndLinks()
    p.feed(text)
    return p


# ---------------------------------------------------------------- sources

def chapter_files():
    names = []
    with open(os.path.join(ROOT, "Makefile"), encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("CHAPTERS ="):
                names = [n for n in line.split("=", 1)[1].split() if n.endswith(".md")]
    return names


def source_markers(scratch):
    """Return (headings, tries, checks): lists of (file, marker, raw text)."""
    headings, tries, checks = [], [], []
    for name in chapter_files():
        text = read(os.path.join(scratch, name))
        in_fence = False
        for line in text.splitlines():
            if line.startswith("```"):
                in_fence = not in_fence
            m = re.match(r"^# (.+?)\s*(\{.*\})?$", line)
            if m and not in_fence:
                headings.append((name, " ".join(words(m.group(1))), m.group(1)))
                break
        for m in re.finditer(r"\*\*Try it:\*\*", text):
            # Fence lines carry a language name that is not visible text.
            chunk = re.sub(r"^```.*$", "", text[m.start():m.start() + 700], flags=re.M)
            tries.append((name, " ".join(words(chunk, MARK_WORDS)), chunk[:60]))
        for m in re.finditer(r"^Check: (.*)$", text, re.M):
            checks.append((name, " ".join(words("Check " + m.group(1), 8)), m.group(1)[:60]))
    return headings, tries, checks


# ---------------------------------------------------------------- build

def copy_tree(dest):
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT, stdout=subprocess.PIPE, check=True).stdout.decode()
    for rel in filter(None, listed.split("\0")):
        if rel.startswith(SKIP_COPY) or not os.path.isfile(os.path.join(ROOT, rel)):
            continue
        target = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copy2(os.path.join(ROOT, rel), target)


def check_tools():
    ok = True
    for tool in TOOLS:
        if not shutil.which(tool):
            fail("required tool not on PATH: %s" % tool)
            ok = False
    if not ok:
        return False
    ver = run(["pandoc", "--version"], ROOT).stdout.split()
    try:
        major = int(ver[1].split(".")[0])
    except (IndexError, ValueError):
        major = 0
    if major < 3:
        fail("pandoc 3 or newer is required (found %s)" % (ver[1:2] or "none"))
        return False
    return True


def build(scratch):
    ok = True
    for target in ("markdown", "html", "epub", "pdf", "beamer"):
        res = run(["make", "-B", target], scratch)
        path = os.path.join(scratch, OUT[target])
        if res.returncode != 0 or not os.path.isfile(path) or os.path.getsize(path) == 0:
            fail("make -B %s failed (exit %d)\n%s" % (target, res.returncode, res.stdout[-1500:]))
            ok = False
        else:
            note("built %s (%d bytes)" % (OUT[target], os.path.getsize(path)))
    return ok


# ---------------------------------------------------------------- outputs

def pdf_text(path):
    res = subprocess.run(["pdftotext", path, "-"], stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE)
    if res.returncode != 0:
        fail("pdftotext could not read %s" % path)
        return ""
    return res.stdout.decode("utf-8", "replace")


def epub_parts(path):
    """Return {member: bytes} and a text blob of all XHTML members."""
    with zipfile.ZipFile(path) as zf:
        bad = zf.testzip()
        if bad:
            fail("EPUB member is corrupt: %s" % bad)
        members = {n: zf.read(n) for n in zf.namelist()}
    return members


def epub_text(members):
    names = sorted(n for n in members if n.endswith(".xhtml"))
    parsers = [parse_html(members[n].decode("utf-8")) for n in names]
    return names, parsers


def load_outputs(scratch):
    outs = {}
    outs["markdown"] = read(os.path.join(scratch, OUT["markdown"]))
    outs["readme"] = read(os.path.join(scratch, "README.md"))
    html_parser = parse_html(read(os.path.join(scratch, OUT["html"])))
    outs["html"] = " ".join(html_parser.text)
    outs["html_parser"] = html_parser
    members = epub_parts(os.path.join(scratch, OUT["epub"]))
    names, parsers = epub_text(members)
    outs["epub_members"] = members
    outs["epub_parsers"] = dict(zip(names, parsers))
    outs["epub"] = " ".join(" ".join(p.text) for p in parsers)
    outs["pdf"] = pdf_text(os.path.join(scratch, OUT["pdf"]))
    outs["beamer"] = pdf_text(os.path.join(scratch, OUT["beamer"]))
    return outs


def check_readme_and_tracked(scratch):
    fresh = readb(os.path.join(scratch, OUT["markdown"]))
    if readb(os.path.join(scratch, "README.md")) != fresh:
        fail("generated README.md differs from the Markdown edition")
    if readb(os.path.join(ROOT, "README.md")) != fresh:
        fail("tracked README.md is stale: rebuild with make markdown")
    for key in ("markdown", "html"):
        tracked = os.path.join(ROOT, OUT[key])
        if not os.path.isfile(tracked):
            fail("tracked %s is missing" % OUT[key])
        elif readb(tracked) != readb(os.path.join(scratch, OUT[key])):
            fail("tracked %s is stale: rebuild with make %s" % (OUT[key], key))
    # EPUB: compare members except the metadata files that carry a build time.
    tracked = os.path.join(ROOT, OUT["epub"])
    if not os.path.isfile(tracked):
        fail("tracked %s is missing" % OUT["epub"])
    else:
        old = epub_parts(tracked)
        new = epub_parts(os.path.join(scratch, OUT["epub"]))
        if sorted(old) != sorted(new):
            fail("tracked EPUB member list is stale: rebuild with make epub")
        else:
            for name in sorted(new):
                if name.endswith((".opf", ".ncx")):
                    continue
                if old[name] != new[name]:
                    fail("tracked EPUB member %s is stale: rebuild with make epub" % name)
                    break
    # PDFs: compare extracted text and page count (byte contents carry times).
    for key in ("pdf", "beamer"):
        tracked = os.path.join(ROOT, OUT[key])
        if not os.path.isfile(tracked):
            fail("tracked %s is missing" % OUT[key])
            continue
        if pdf_text(tracked) != pdf_text(os.path.join(scratch, OUT[key])):
            fail("tracked %s is stale: rebuild with make %s" % (OUT[key], key))
    if not os.path.isfile(os.path.join(ROOT, "build/epub/%s.mobi" % BOOK)):
        fail("optional historical Kindle edition build/epub/%s.mobi was removed" % BOOK)
    # Tracked image copies must match images/.
    for key in ("markdown", "html", "epub"):
        folder = os.path.join(ROOT, os.path.dirname(OUT[key]), "images")
        for name in sorted(os.listdir(os.path.join(ROOT, "images"))):
            a = os.path.join(folder, name)
            if not os.path.isfile(a) or readb(a) != readb(os.path.join(ROOT, "images", name)):
                fail("tracked %s/%s is missing or stale" % (os.path.relpath(folder, ROOT), name))


def check_markers(scratch, outs):
    headings, tries, checks = source_markers(scratch)
    if len(headings) < 10:
        fail("expected at least 10 chapter headings, found %d" % len(headings))
    names = [h[1] for h in headings]
    for dup in sorted({n for n in names if names.count(n) > 1}):
        fail("chapter heading is not unique: %s" % dup)
    if len(tries) < 60:
        fail("expected at least 60 'Try it' exercises, found %d" % len(tries))
    seen = {}
    for name, marker, raw in tries:
        if marker in seen:
            fail("exercise marker is not unique: %s and %s: %r" % (seen[marker], name, raw))
        seen.setdefault(marker, name)
    note("%d chapter headings, %d 'Try it' exercises, %d 'Check' lines in the sources"
         % (len(headings), len(tries), len(checks)))

    def unfence(text):
        return re.sub(r"^\s*```.*$", "", text, flags=re.M)

    def unpage(text):
        """Drop page numbers and running heads so a marker can span a page break."""
        pages = []
        for page in text.split("\f"):
            lines = page.split("\n")
            lines = [l for l in lines if not re.fullmatch(r"\s*(\d+|[ivxlc]+)\s*", l)]
            first = next((i for i, l in enumerate(lines) if l.strip()), None)
            if first is not None and not re.search(r"[a-z]", lines[first]):
                del lines[first]
            pages.append("\n".join(lines))
        return "\n".join(pages)

    flats = {k: flat(unfence(outs[k])) for k in ("markdown", "readme", "html", "epub")}
    flats["pdf"] = flat(unpage(outs["pdf"]))
    # Chapter headings: must be an h1 in HTML and EPUB, a # line in Markdown.
    h1_html = [flat(h) for h in outs["html_parser"].h1]
    h1_epub = [flat(h) for p in outs["epub_parsers"].values() for h in p.h1]
    md_lines = [flat(l[2:]) for l in outs["markdown"].splitlines() if l.startswith("# ")]
    for name, marker, raw in headings:
        want = " %s " % marker
        for label, pool in (("HTML", h1_html), ("EPUB", h1_epub), ("Markdown", md_lines)):
            hits = sum(1 for h in pool if h.strip().startswith(marker) or want in h)
            if hits != 1:
                fail("chapter heading %r appears %d times as a top heading in %s" % (raw, hits, label))
        if flats["pdf"].count(want) < 1:
            fail("chapter heading %r missing from the PDF" % raw)
    # Exercise and expectation paragraphs: same count in every output.
    for kind, items in (("Try it", tries), ("Check", checks)):
        expect = {}
        for _, marker, _ in items:
            expect[marker] = expect.get(marker, 0) + 1
        for marker, want in sorted(expect.items()):
            for label in ("markdown", "readme", "html", "epub", "pdf"):
                got = flats[label].count(" %s " % marker)
                if got != want:
                    fail("%s marker %r: %d in %s, %d in the source" % (kind, marker, got, label, want))
                    break
    # Slides carry no required marker, but must have pages.
    if len(outs["beamer"].strip()) < 1000:
        fail("Beamer slides have almost no text")


def check_references(scratch, outs):
    # Sources: every exercises/ and samples/ path named in a chapter exists.
    pat = re.compile(r"(?:exercises/linux|samples)/[A-Za-z0-9_./-]*[A-Za-z0-9_]")
    seen = set()
    for name in chapter_files():
        for m in pat.finditer(read(os.path.join(scratch, name))):
            ref = m.group(0)
            if ref not in seen:
                seen.add(ref)
                if not os.path.exists(os.path.join(scratch, ref)):
                    fail("%s names %s, which does not exist in the repository" % (name, ref))
    note("%d exercise or sample paths resolve in the repository" % len(seen))

    img = re.compile(r"!\[[^\]]*\]\(([^)\s]+)")
    # Markdown edition: build/markdown/images; README: ./images at the root.
    for label, text, base in (
            ("Markdown edition", outs["markdown"], os.path.join(scratch, "build/markdown")),
            ("README", outs["readme"], scratch)):
        for ref in img.findall(text):
            if "://" not in ref and not os.path.exists(os.path.normpath(os.path.join(base, ref))):
                fail("%s image does not resolve: %s" % (label, ref))
    # HTML: images and stylesheet relative to build/html; no links into the repo.
    hbase = os.path.join(scratch, "build/html")
    for tag, key, ref in outs["html_parser"].refs:
        if "://" in ref or ref.startswith(("#", "mailto:", "data:")):
            continue
        if ref.startswith(("exercises/", "samples/", "./exercises/", "./samples/")):
            fail("HTML links to a repository path a standalone reader cannot open: %s" % ref)
        elif tag in ("img", "link", "script") and not os.path.exists(
                os.path.normpath(os.path.join(hbase, ref.split("#")[0]))):
            fail("HTML %s %s does not resolve: %s" % (tag, key, ref))
    # EPUB: references resolve inside the archive; no links into the repo.
    members = outs["epub_members"]
    for name, parser in outs["epub_parsers"].items():
        folder = os.path.dirname(name)
        for tag, key, ref in parser.refs:
            if "://" in ref or ref.startswith(("#", "mailto:", "data:")):
                continue
            if "exercises/" in ref or "samples/" in ref:
                fail("EPUB %s links to a repository path: %s" % (name, ref))
                continue
            target = os.path.normpath(os.path.join(folder, ref.split("#")[0]))
            if target and target not in members and not (tag == "a" and ref.startswith("#")):
                fail("EPUB %s %s does not resolve inside the archive: %s" % (name, key, ref))
    note("image, stylesheet and link references checked for README, Markdown, HTML, EPUB")


def check_index(scratch):
    ind = os.path.join(scratch, "build/pdf/%s.ind" % BOOK)
    if not os.path.isfile(ind) or "\\item" not in read(ind):
        fail("the PDF build produced no index (%s.ind)" % BOOK)


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--keep", action="store_true", help="keep the scratch copy and print its path")
    args = ap.parse_args(argv)

    if not check_tools():
        return 1
    scratch = tempfile.mkdtemp(prefix="check_book_")
    try:
        copy_tree(scratch)
        if build(scratch):
            check_readme_and_tracked(scratch)
            check_index(scratch)
            outs = load_outputs(scratch)
            check_markers(scratch, outs)
            check_references(scratch, outs)
    finally:
        if args.keep:
            print("scratch copy kept at %s" % scratch)
        else:
            shutil.rmtree(scratch, ignore_errors=True)
    if problems:
        print("\n%d problem(s)" % len(problems))
        return 1
    print("book build check passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
