#!/usr/bin/env python3
"""Build the three PDF and EPUB volumes in scratch space and check them.

Run me when: you change the study guide, the curriculum, the publishing files
in this folder or the Makefile, and before the volumes in build/ are committed.

The three volumes are the book, the study guide and the curriculum. The book
has its own check (exercises/linux/check_book.py). This check covers the two
companions, `TenStepsToLinuxSurvivalStudyGuide` and
`TenStepsToLinuxSurvivalCurriculum`, in build/pdf and build/epub.

It copies the repository sources to a temporary folder outside the checkout,
runs `make -B companions` there and then checks, for each volume and format:

  * the file exists, is not empty and differs from the other five;
  * metadata: title, author, language (and the rights line in the EPUB);
  * no unit, module or coverage ID is split across a line in the PDF text;
  * the PDF has real text and enough pages, a contents list, every unit of the
    study guide (or module of the curriculum) in source order, and internal
    links that all land on a named destination;
  * the EPUB container, manifest and spine are sound, the navigation document
    lists the headings of the sources in order, and every internal link and
    fragment in every page resolves inside the archive;
  * representative example commands, the capstone with its rubric, and the
    front matter (volume names, file names, repository and launcher route);
  * links to another volume are printed navigation (title plus exact section,
    unit or module name that exists in the sources), never a dead link;
  * the fresh build equals the shipped copy in build/ in extracted text,
    structure and metadata (not bytes or timestamps); a difference fails with a
    "rebuild with make companions" message;
  * the rebuild dependencies: a change to a guide source reaches both formats
    of the guide and nothing else; the same for the curriculum.

Exit status: 0 every check passed; 1 a problem (printed as `FAIL: ...`);
2 the check cannot run (a tool or source is missing).

    python3 course/publishing/check_editions.py [--keep] [--self-test]

`--self-test` runs test_check_editions.py, which proves that this check catches
a missing artifact, a stale shipped edition, a wrong unit order and a dead
EPUB link. Python standard library plus make, pandoc 3, xelatex, pdftotext and
pdfinfo on PATH. The working tree is never written to.
"""

import argparse
import hashlib
import html.parser
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

BOOK_TITLE = "Ten Steps to Linux Survival"
GUIDE_TITLE = BOOK_TITLE + " Study Guide"
CURRICULUM_TITLE = BOOK_TITLE + " Curriculum"
BOOK_NAME = "TenStepsToLinuxSurvival"
GUIDE_NAME = BOOK_NAME + "StudyGuide"
CURRICULUM_NAME = BOOK_NAME + "Curriculum"
AUTHOR = "Jim Lehmer"
LANGUAGE = "en-US"
REPO_URL = "github.com/dullroar/ten-steps-to-linux-survival"
LAUNCHER = "exercises/linux/env/docker.sh"

GUIDE_PARTS = ["start", "files", "search", "editor", "network", "operations", "admin"]
GUIDE_FILES = ["front-matter"] + GUIDE_PARTS
GUIDE_SOURCES = ["course/study-guide/%s.md" % n for n in GUIDE_FILES]
CURRICULUM_SOURCES = ["course/publishing/curriculum-front.md", "course/curriculum.md"]
BOOK_STEMS = ["Step-1", "Step00"] + ["Step%02d" % n for n in range(1, 11)] + ["Appendices", "Colophon"]

VOLUMES = {
    "guide": {"title": GUIDE_TITLE, "name": GUIDE_NAME, "sources": GUIDE_SOURCES},
    "curriculum": {"title": CURRICULUM_TITLE, "name": CURRICULUM_NAME,
                   "sources": CURRICULUM_SOURCES},
}
TOOLS = ("make", "pandoc", "xelatex", "pdftotext", "pdfinfo")
SKIP_COPY = ("build/", "reveal.js/", ".git/")


class CannotRun(Exception):
    pass


class Problems:
    def __init__(self):
        self.items = []

    def fail(self, msg):
        self.items.append(msg)
        print("FAIL: " + msg)

    def __len__(self):
        return len(self.items)


# ------------------------------------------------------------------ helpers

def rel_artifact(volume, kind):
    name = VOLUMES[volume]["name"]
    return "build/%s/%s.%s" % (kind, name, kind)


def all_artifacts():
    return [rel_artifact(v, k) for v in ("guide", "curriculum") for k in ("pdf", "epub")]


def squash(text):
    """Letters and digits only, lower case: robust against wrapping, hyphenation,
    quotes, ligatures and page furniture."""
    text = unicodedata.normalize("NFKC", text)
    return re.sub(r"[^0-9a-z]", "", text.lower())


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def read_bytes(path):
    with open(path, "rb") as fh:
        return fh.read()


def run(cmd, cwd, timeout=1800):
    return subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, timeout=timeout)


def check_tools():
    missing = [t for t in TOOLS if not shutil.which(t)]
    if missing:
        raise CannotRun("required tool not on PATH: %s (xelatex is in a TeX Live "
                        "tree that you may need to add to PATH)" % ", ".join(missing))
    out = run(["pandoc", "--version"], ROOT).stdout.split()
    try:
        major = int(out[1].split(".")[0])
    except (IndexError, ValueError):
        major = 0
    if major < 3:
        raise CannotRun("pandoc 3 or newer is required (found %s)" % (out[1:2] or "none"))


# ------------------------------------------------------------------ sources

def source_lines(path):
    """Yield (line number, line, in_fence) for a Markdown file."""
    in_fence = False
    fence = ""
    for n, line in enumerate(read_text(path).splitlines(), 1):
        m = re.match(r"^\s*(`{3,}|~{3,})", line)
        if m:
            if not in_fence:
                in_fence, fence = True, m.group(1)[0]
            elif m.group(1)[0] == fence:
                in_fence = False
            yield n, line, True
            continue
        yield n, line, in_fence


def headings(path):
    """Return [(level, text without attribute, id or None)] outside fences."""
    out = []
    for _, line, fenced in source_lines(path):
        if fenced:
            continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
        if not m:
            continue
        text, ident = m.group(2), None
        a = re.search(r"\s*\{([^{}]*)\}\s*$", text)
        if a:
            text = text[:a.start()]
            i = re.search(r"#([\w.:-]+)", a.group(1))
            ident = i.group(1) if i else None
        out.append((len(m.group(1)), text, ident))
    return out


def command_lines(path):
    """First line of the first and of the last Container Bash block of each
    unit or module (a section that starts with an ID heading)."""
    sections, current, label, block = [], None, None, None
    for _, line, fenced in source_lines(path):
        if not fenced:
            m = re.match(r"^(#{2,3})\s+(Unit U-|Module M)", line)
            if m:
                current = []
                sections.append(current)
            lab = re.match(r"^\*(Host shell|Container Bash|Output):\*$", line)
            if lab:
                label = lab.group(1)
            if block is not None:
                if current is not None and block[0] == "Container Bash" and block[1]:
                    current.append(block[1][0])
                block = None
            continue
        if re.match(r"^\s*(`{3,}|~{3,})", line):
            if block is None:
                block = [label, []]
                label = None
            continue
        if block is not None and line.strip():
            block[1].append(line.strip())
    commands = []
    for section in sections:
        if section:
            commands.append(section[0])
            commands.append(section[-1])
    return commands


def link_targets(path):
    """Yield (link text, target) for every Markdown link outside fences and
    inline code."""
    for _, line, fenced in source_lines(path):
        if fenced:
            continue
        plain = re.sub(r"`[^`]*`", "", line)
        for m in re.finditer(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)", plain):
            yield m.group(1), m.group(2)


def classify(target):
    """Return (kind, stem, fragment) for a relative link, or None for others."""
    if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target) or target.startswith("#"):
        return None
    path, _, frag = target.partition("#")
    name = path
    while name.startswith("../") or name.startswith("./"):
        name = name[3:] if name.startswith("../") else name[2:]
    name = re.sub(r"^study-guide/", "", name)
    m = re.match(r"^([^/]+)\.md$", name)
    if not m:
        return ("unknown", name, frag)
    stem = m.group(1)
    if stem in BOOK_STEMS:
        return ("book", stem, frag)
    if stem == "curriculum":
        return ("curriculum", stem, frag)
    if stem in GUIDE_FILES:
        return ("guide", stem, frag)
    return ("unknown", stem, frag)


class Expect:
    """What the sources promise about the volumes."""

    def __init__(self, root):
        self.root = root
        self.outline = {}   # volume -> [(level, text)] for H1-H2 (H3 for curriculum)
        self.ids = {}       # volume -> {id: heading text}
        self.units = []     # (id, full heading) of the guide in order
        self.modules = []   # (id, full heading) of the curriculum in order
        self.commands = {}
        self.links = {}     # volume -> [(text, target)]
        for volume, spec in VOLUMES.items():
            depth = 3  # the contents list goes to level 3
            outline, ids, cmds, links = [], {}, [], []
            for src in spec["sources"]:
                path = os.path.join(root, src)
                if not os.path.isfile(path):
                    raise CannotRun("missing source %s" % src)
                for level, text, ident in headings(path):
                    if level <= depth:
                        outline.append((level, text))
                    if ident:
                        ids[ident] = text
                    m = re.match(r"^Unit (U-[\w-]+): (.*)$", text)
                    if m and volume == "guide":
                        self.units.append((m.group(1), text))
                    m = re.match(r"^Module (M\d\d): (.*)$", text)
                    if m and volume == "curriculum":
                        self.modules.append((m.group(1), text))
                cmds += command_lines(path)
                links += list(link_targets(path))
            self.outline[volume] = outline
            self.ids[volume] = ids
            self.commands[volume] = cmds
            self.links[volume] = links
        self.book_headings = {}
        for stem in BOOK_STEMS:
            path = os.path.join(root, stem + ".md")
            if os.path.isfile(path):
                self.book_headings[stem] = {squash(t) for _, t, _ in headings(path)}
        cur = read_text(os.path.join(root, "course/curriculum.md"))
        m = re.search(r"Passing score:\s*(\d+)", cur)
        self.passing = m.group(0) if m else None
        self.rubric = []
        in_rubric = False
        for line in cur.splitlines():
            if line.startswith("### Rubric"):
                in_rubric = True
            elif line.startswith("#"):
                in_rubric = False
            if in_rubric and line.startswith("|") and not re.match(r"^\|[\s:|-]+\|$", line):
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if cells and cells[0] not in ("Criterion", "Failed check"):
                    self.rubric.append(cells[0])

    def printed_phrases(self, volume):
        """The printed navigation that each cross-volume link must produce."""
        phrases, problems = [], []
        for text, target in self.links[volume]:
            kind = classify(target)
            if kind is None:
                continue
            kind, stem, frag = kind
            if kind == "unknown":
                problems.append("source link %s in %s does not name a volume file" % (target, volume))
            elif kind == volume:
                if frag and frag not in self.ids[volume]:
                    problems.append("link %s: no heading #%s in the same volume" % (target, frag))
            elif kind == "book":
                if squash(text) not in self.book_headings.get(stem, set()):
                    problems.append("link text %r is not a heading of %s.md" % (text, stem))
                phrases.append(("section %s" % text, target))
            elif kind == "guide":
                gids = self.ids_of("guide")
                if frag not in gids or text.lower() != frag:
                    problems.append("link %s does not name a unit of the study guide" % target)
                phrases.append(("unit %s" % text, target))
            elif kind == "curriculum":
                cids = self.ids_of("curriculum")
                if frag:
                    if frag not in cids or text.lower() != frag:
                        problems.append("link %s does not name a module of the curriculum" % target)
                    phrases.append(("module %s" % text, target))
        return phrases, problems

    def ids_of(self, volume):
        if volume not in self.ids:
            return {}
        return self.ids[volume]


# ------------------------------------------------------------------ PDF

def pdf_info(path):
    res = subprocess.run(["pdfinfo", path], stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True)
    info = {}
    for line in res.stdout.splitlines():
        key, _, value = line.partition(":")
        info[key.strip()] = value.strip()
    return info


def pdf_text(path):
    # -layout keeps a wrapped heading or a footer in its physical place.
    res = subprocess.run(["pdftotext", "-layout", path, "-"], stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE)
    return res.stdout.decode("utf-8", "replace") if res.returncode == 0 else None


def pdf_body_text(text, header_titles):
    """The page text without page numbers and running heads, so that a phrase
    that crosses a page break can still be found."""
    pages = []
    for page in text.split("\f"):
        lines = [l for l in page.split("\n") if l.strip()]
        if lines and re.fullmatch(r"\s*(\d+|[ivxlc]+)\s*", lines[-1]):
            lines.pop()
        if lines and squash(lines[0]) in header_titles:
            lines.pop(0)
        pages.append("\n".join(lines))
    return "\n".join(pages)


def split_identifiers(text, known):
    """Identifiers (unit IDs, module IDs, coverage IDs) that the extracted PDF
    text shows broken across a line. A coverage range may break at its `..`.
    `known` is the set of unit and module IDs of the sources."""
    found = []
    for page_no, page in enumerate(text.split("\f"), 1):
        lines = [l.strip() for l in page.split("\n") if l.strip()]
        for a, b in zip(lines, lines[1:]):
            first = a.split()[-1].lstrip("(`'\"\u201c\u2018")
            first = first.split("..")[-1]
            lead = re.match(r"[A-Za-z0-9]+", b.split()[0])
            if not lead or not re.match(r"^[UC]-[A-Za-z0-9-]*$", first):
                continue
            if re.fullmatch(r"C-[A-Za-z]+(?:-?\d+)?-\d{3,}", first):
                continue  # a complete coverage ID at the end of the line
            # pdftotext may drop the hyphen at the break, so try both.
            joined = first.rstrip("-") + "-" + lead.group(0)
            is_coverage = re.fullmatch(r"C-[A-Za-z0-9-]*-\d{3,}", joined)
            if is_coverage or joined in known:
                found.append("page %d: %r continues on the next line with %r" % (page_no, first, lead.group(0)))
    return found


def pdf_link_problems(path):
    """Every internal link (and outline entry) must name a destination."""
    data = read_bytes(path)
    chunks = [data]
    for m in re.finditer(rb"stream\r?\n", data):
        end = data.find(b"endstream", m.end())
        try:
            chunks.append(zlib.decompress(data[m.end():end]))
        except zlib.error:
            continue
    blob = b"\n".join(chunks)
    wanted = set(re.findall(rb"/S\s*/GoTo\s*/D\s*\(([^()]*)\)", blob))
    wanted |= set(re.findall(rb"/Dest\s*\(([^()]*)\)", blob))
    known = set()
    for m in re.finditer(rb"/Names\s*\[(.*?)\]", blob, re.S):
        known |= set(re.findall(rb"\(([^()]*)\)\s*\d+\s+\d+\s+R", m.group(1)))
    for m in re.finditer(rb"/Dests\s*<<(.*?)>>", blob, re.S):
        known |= set(re.findall(rb"/([^\s/\[<(]+)\s*\[", m.group(1)))
    dead = sorted(n.decode("latin-1") for n in wanted - known)
    uris = set(re.findall(rb"/URI\s*\(([^()]*)\)", blob))
    bad_uris = sorted(u.decode("latin-1") for u in uris
                      if not re.match(rb"^(https?|mailto):", u))
    return dead, bad_uris, len(wanted)


def in_order(compact, needles, start=0):
    """Positions of the needles found one after another from start, or the
    index of the first needle that is missing."""
    positions, at = [], start
    for i, needle in enumerate(needles):
        found = compact.find(needle, at)
        if found < 0:
            return positions, i
        positions.append(found)
        at = found + len(needle)
    return positions, None


# ------------------------------------------------------------------ EPUB

class Page(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text, self.ids, self.refs = [], set(), []
        self.headings = []     # (level, text) of h1..h3 without the title block
        self._h = None
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for key in ("id", "name"):
            if a.get(key):
                self.ids.add(a[key])
        for key in ("href", "src"):
            if a.get(key) is not None:
                self.refs.append((tag, key, a[key]))
        if tag in ("script", "style"):
            self._skip += 1
        if tag in ("h1", "h2", "h3") and a.get("class", "") not in ("title", "subtitle"):
            self._h = [int(tag[1]), ""]

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        if self._h and tag == "h%d" % self._h[0]:
            self.headings.append((self._h[0], self._h[1]))
            self._h = None

    def handle_data(self, data):
        if self._skip:
            return
        self.text.append(data)
        if self._h is not None:
            self._h[1] += data


def parse_page(data):
    page = Page()
    page.feed(data.decode("utf-8", "replace"))
    return page


NS = {"c": "urn:oasis:names:tc:opendocument:xmlns:container",
      "o": "http://www.idpf.org/2007/opf",
      "dc": "http://purl.org/dc/elements/1.1/"}


class Epub:
    """An EPUB read with zipfile and an XML parser; problems go to `issues`."""

    def __init__(self, path):
        self.path = path
        self.issues = []
        self.members = {}
        self.opf_path = None
        self.manifest = {}   # id -> (href path in zip, media type, properties)
        self.spine = []      # member paths in reading order
        self.meta = {}
        self.pages = {}
        self._load()

    def _load(self):
        try:
            with zipfile.ZipFile(self.path) as zf:
                bad = zf.testzip()
                if bad:
                    self.issues.append("EPUB member is corrupt: %s" % bad)
                names = zf.namelist()
                if not names or names[0] != "mimetype":
                    self.issues.append("EPUB: mimetype is not the first member")
                self.members = {n: zf.read(n) for n in names if not n.endswith("/")}
        except (zipfile.BadZipFile, OSError) as exc:
            self.issues.append("EPUB cannot be read: %s" % exc)
            return
        if self.members.get("mimetype", b"").strip() != b"application/epub+zip":
            self.issues.append("EPUB: mimetype member is wrong")
        try:
            container = ET.fromstring(self.members["META-INF/container.xml"])
            rootfile = container.find(".//c:rootfile", NS)
            self.opf_path = rootfile.get("full-path")
            opf = ET.fromstring(self.members[self.opf_path])
        except (KeyError, ET.ParseError, AttributeError) as exc:
            self.issues.append("EPUB container.xml or package file is unusable: %r" % exc)
            return
        base = posixpath.dirname(self.opf_path)
        for item in opf.findall(".//o:manifest/o:item", NS):
            href = urllib.parse.unquote(item.get("href", ""))
            member = posixpath.normpath(posixpath.join(base, href))
            self.manifest[item.get("id")] = (member, item.get("media-type"),
                                             item.get("properties", ""))
            if member not in self.members:
                self.issues.append("EPUB manifest item %s is not in the archive" % href)
        for ref in opf.findall(".//o:spine/o:itemref", NS):
            idref = ref.get("idref")
            if idref not in self.manifest:
                self.issues.append("EPUB spine item %s is not in the manifest" % idref)
            else:
                self.spine.append(self.manifest[idref][0])
        if not self.spine:
            self.issues.append("EPUB spine is empty")
        for key in ("title", "creator", "language", "rights", "description"):
            el = opf.find(".//dc:%s" % key, NS)
            self.meta[key] = (el.text or "").strip() if el is not None else None
        for member in self.members:
            if member.endswith((".xhtml", ".html")):
                self.pages[member] = parse_page(self.members[member])

    def text(self):
        return "\n".join("".join(self.pages[m].text) for m in self.spine if m in self.pages)

    def headings(self):
        out = []
        for member in self.spine:
            page = self.pages.get(member)
            if page and not member.endswith(("nav.xhtml", "title_page.xhtml", "cover.xhtml")):
                out += page.headings
        return out

    def nav_entries(self):
        nav = [m for m, mt, props in self.manifest.values() if "nav" in props.split()]
        if not nav:
            return None
        entries = []
        toc_depth = [0]

        class Nav(html.parser.HTMLParser):
            def __init__(self):
                super().__init__(convert_charrefs=True)
                self.depth, self.cur = 0, None

            def handle_starttag(self, tag, attrs):
                if tag == "nav":
                    kind = dict(attrs).get("epub:type", "")
                    self.depth += 1 if "toc" in kind.split() else 0
                    toc_depth[0] = self.depth
                if tag == "a" and self.depth:
                    self.cur = ""

            def handle_endtag(self, tag):
                if tag == "a" and self.cur is not None:
                    entries.append(self.cur)
                    self.cur = None
                if tag == "nav":
                    self.depth = 0

            def handle_data(self, data):
                if self.cur is not None:
                    self.cur += data

        Nav().feed(self.members[nav[0]].decode("utf-8", "replace"))
        return entries

    def link_problems(self):
        """Dead hrefs, srcs and fragments in every page, the navigation
        document and the NCX."""
        problems = []
        checked = 0
        for member, page in sorted(self.pages.items()):
            for tag, key, ref in page.refs:
                if re.match(r"^(https?|mailto):", ref):
                    continue
                if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", ref):
                    problems.append("%s: %s=%s uses an unexpected scheme" % (member, key, ref))
                    continue
                checked += 1
                path, _, frag = ref.partition("#")
                path = urllib.parse.unquote(path)
                if path == "":
                    target = member
                else:
                    target = posixpath.normpath(posixpath.join(posixpath.dirname(member), path))
                if target not in self.members:
                    problems.append("%s: %s=%s points to a file that is not in the EPUB"
                                    % (member, key, ref))
                    continue
                if frag and target.endswith((".xhtml", ".html")):
                    if urllib.parse.unquote(frag) not in self.pages[target].ids:
                        problems.append("%s: link %s points to an anchor that does not exist"
                                        % (member, ref))
        for member, data in self.members.items():
            if member.endswith(".ncx"):
                for src in re.findall(rb'src="([^"]+)"', data):
                    path, _, frag = urllib.parse.unquote(src.decode()).partition("#")
                    target = posixpath.normpath(posixpath.join(posixpath.dirname(member), path))
                    if target not in self.members:
                        problems.append("%s: NCX entry %s is not in the EPUB" % (member, src.decode()))
                    elif frag and frag not in self.pages.get(target, Page()).ids:
                        problems.append("%s: NCX entry %s has no anchor" % (member, src.decode()))
        return problems, checked


# ------------------------------------------------------------------ checks

def check_distinct(base, problems):
    seen = {}
    for rel in all_artifacts():
        path = os.path.join(base, rel)
        if not os.path.isfile(path):
            problems.fail("artifact %s is missing" % rel)
            continue
        if os.path.getsize(path) == 0:
            problems.fail("artifact %s is empty" % rel)
            continue
        digest = hashlib.sha256(read_bytes(path)).hexdigest()
        if digest in seen:
            problems.fail("artifact %s is identical to %s" % (rel, seen[digest]))
        seen.setdefault(digest, rel)


def check_epub(volume, epub, expect, problems):
    spec = VOLUMES[volume]
    rel = rel_artifact(volume, "epub")
    for issue in epub.issues:
        problems.fail("%s: %s" % (rel, issue))
    if epub.issues and not epub.pages:
        return
    meta = epub.meta
    if meta.get("title") != spec["title"]:
        problems.fail("%s: title is %r, expected %r" % (rel, meta.get("title"), spec["title"]))
    if meta.get("creator") != AUTHOR:
        problems.fail("%s: author is %r, expected %r" % (rel, meta.get("creator"), AUTHOR))
    if meta.get("language") != LANGUAGE:
        problems.fail("%s: language is %r, expected %r" % (rel, meta.get("language"), LANGUAGE))
    if not meta.get("rights") or "Creative Commons" not in meta["rights"]:
        problems.fail("%s: the rights line is missing the license" % rel)
    # Links.
    dead, checked = epub.link_problems()
    for item in dead:
        problems.fail("%s: %s" % (rel, item))
    if checked < 20:
        problems.fail("%s: only %d internal links were found; expected the volume's own links" % (rel, checked))
    # Navigation and outline order.
    want = [squash(t) for _, t in expect.outline[volume]]
    have = [squash(t) for _, t in epub.headings()]
    if have != want:
        problems.fail("%s: the page headings differ from the source headings (%d against %d)%s"
                      % (rel, len(have), len(want), first_difference(have, want)))
    nav = epub.nav_entries()
    if nav is None:
        problems.fail("%s: no navigation document" % rel)
    else:
        nav_squashed = [squash(t) for t in nav]
        # The navigation lists headings to depth 3; compare the sequence of
        # source headings that it must hold.
        if nav_squashed != want:
            problems.fail("%s: the navigation entries differ from the source headings (%d against %d)%s"
                          % (rel, len(nav_squashed), len(want), first_difference(nav_squashed, want)))
    check_text(volume, "EPUB " + rel, squash(epub.text()), expect, problems, plain=epub.text())


def first_difference(have, want):
    for i, (a, b) in enumerate(zip(have, want)):
        if a != b:
            return "; first difference at entry %d: %r against %r" % (i + 1, a[:40], b[:40])
    return ""


def check_text(volume, label, compact, expect, problems, plain, toc_twice=False):
    """Checks shared by both formats on the compacted text."""
    spec = VOLUMES[volume]
    # Front matter: the three volumes, their file names, the repository and the launcher.
    for need in (BOOK_TITLE, GUIDE_TITLE, CURRICULUM_TITLE, BOOK_NAME, GUIDE_NAME,
                 CURRICULUM_NAME, REPO_URL, LAUNCHER, "docker.sh shell"):
        if squash(need) not in compact:
            problems.fail("%s: the front matter does not name %r" % (label, need))
    # Representative commands.
    missing = [c for c in expect.commands[volume] if squash(c)[:30] not in compact]
    for cmd in missing[:5]:
        problems.fail("%s: example command not found: %s" % (label, cmd))
    if len(missing) > 5:
        problems.fail("%s: %d more example commands not found" % (label, len(missing) - 5))
    if not expect.commands[volume]:
        problems.fail("%s: the sources hold no example commands" % label)
    # Cross-volume references are printed navigation.
    phrases, source_problems = expect.printed_phrases(volume)
    for msg in source_problems:
        problems.fail("source: " + msg)
    for phrase, target in phrases:
        if squash(phrase) not in compact:
            problems.fail("%s: cross-volume link %s is not printed as %r" % (label, target, phrase))
    if re.search(r"\]\((\.\./|[^)\s]*\.md)", plain):
        problems.fail("%s: the text still holds a Markdown link or a link to a .md file" % label)
    if volume == "curriculum":
        for need in ["Capstone", "Expected artifacts", "Rubric", "Evidence log"]:
            if squash(need) not in compact:
                problems.fail("%s: curriculum text is missing %r" % (label, need))
        for need in expect.rubric:  # a wrapped table cell shares its lines with the next column
            if squash(need)[:30] not in compact:
                problems.fail("%s: the rubric row %r is missing" % (label, need))
        if expect.passing and squash(expect.passing) not in compact:
            problems.fail("%s: the rubric's %r is missing" % (label, expect.passing))
        if not expect.rubric:
            problems.fail("source: no rubric rows found in course/curriculum.md")


def check_pdf(volume, path, expect, problems):
    spec = VOLUMES[volume]
    rel = rel_artifact(volume, "pdf")
    data = read_bytes(path)
    if not data.startswith(b"%PDF-"):
        problems.fail("%s: not a PDF" % rel)
        return
    info = pdf_info(path)
    pages = int(info.get("Pages", "0") or 0)
    count = len(expect.units) if volume == "guide" else len(expect.modules)
    if pages < max(count, 10):
        problems.fail("%s: only %d pages for %d units or modules" % (rel, pages, count))
    if info.get("Title") != spec["title"]:
        problems.fail("%s: PDF title is %r, expected %r" % (rel, info.get("Title"), spec["title"]))
    if info.get("Author") != AUTHOR:
        problems.fail("%s: PDF author is %r, expected %r" % (rel, info.get("Author"), AUTHOR))
    text = pdf_text(path)
    if not text or len(text.split()) < 1000:
        problems.fail("%s: the PDF holds almost no text" % rel)
        return
    headers = {squash(t) for level, t in expect.outline[volume] if level == 1}
    compact = squash(pdf_body_text(text, headers))
    # The contents list: early pages hold "Table of Contents".
    early = squash(pdf_text_pages(path, 1, 6))
    if squash("Table of Contents") not in early:
        problems.fail("%s: no table of contents in the first pages" % rel)
    items = expect.units if volume == "guide" else expect.modules
    needles = [squash(full) for _, full in items]
    in_toc, bad = in_order(compact, needles)
    if bad is not None:
        problems.fail("%s: %s is missing from the contents list or out of order" % (rel, items[bad][0]))
    else:
        body, bad = in_order(compact, needles, in_toc[-1] + len(needles[-1]))
        if bad is not None:
            problems.fail("%s: %s is missing from the text or out of order (contents list and text must both follow the source order)"
                          % (rel, items[bad][0]))
    known = {i for i, _ in expect.units} | {i for i, _ in expect.modules}
    for item in split_identifiers(text, known)[:10]:
        problems.fail("%s: an identifier is split across a line break: %s" % (rel, item))
    dead, bad_uris, wanted = pdf_link_problems(path)
    for name in dead:
        problems.fail("%s: internal link to missing destination %r" % (rel, name))
    for uri in bad_uris:
        problems.fail("%s: link to a non-web target %r" % (rel, uri))
    if wanted < 5:
        problems.fail("%s: only %d internal links in the PDF" % (rel, wanted))
    check_text(volume, "PDF " + rel, compact, expect, problems, plain=text)


def pdf_text_pages(path, first, last):
    res = subprocess.run(["pdftotext", "-layout", "-f", str(first), "-l", str(last), path, "-"],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return res.stdout.decode("utf-8", "replace")


def check_metadata_distinct(base, problems):
    titles = {}
    for volume in VOLUMES:
        epub_path = os.path.join(base, rel_artifact(volume, "epub"))
        if os.path.isfile(epub_path):
            titles[volume] = Epub(epub_path).meta.get("title")
    book = os.path.join(ROOT, "build/epub/%s.epub" % BOOK_NAME)
    if os.path.isfile(book):
        titles["book"] = Epub(book).meta.get("title")
    if len(set(titles.values())) != len(titles):
        problems.fail("the volume titles are not distinct: %s" % titles)


def check_volumes(base, expect, problems):
    """All per-volume checks on a tree that holds build/pdf and build/epub."""
    check_distinct(base, problems)
    for volume in VOLUMES:
        epub = os.path.join(base, rel_artifact(volume, "epub"))
        pdf = os.path.join(base, rel_artifact(volume, "pdf"))
        if os.path.isfile(epub) and os.path.getsize(epub):
            check_epub(volume, Epub(epub), expect, problems)
        if os.path.isfile(pdf) and os.path.getsize(pdf):
            check_pdf(volume, pdf, expect, problems)
    check_metadata_distinct(base, problems)


# ------------------------------------------------------------------ shipped copies

def epub_signature(path):
    """A comparison that ignores build times and generated identifiers."""
    epub = Epub(path)
    sig = {"issues": epub.issues, "meta": epub.meta, "spine": epub.spine,
           "members": sorted(epub.members), "nav": epub.nav_entries()}
    sig["pages"] = {m: (re.sub(rb"\s+", b" ", epub.members[m])) for m in epub.pages}
    sig["other"] = {m: hashlib.sha256(d).hexdigest() for m, d in epub.members.items()
                    if m not in epub.pages and not m.endswith((".opf", ".ncx"))}
    return sig


def compare_shipped(shipped, fresh, problems):
    for rel in all_artifacts():
        old = os.path.join(shipped, rel)
        new = os.path.join(fresh, rel)
        if not os.path.isfile(old):
            problems.fail("shipped %s is missing: rebuild with make companions and commit it" % rel)
            continue
        if not os.path.isfile(new):
            continue
        if rel.endswith(".pdf"):
            same = (pdf_text(old) == pdf_text(new)
                    and pdf_info(old).get("Pages") == pdf_info(new).get("Pages")
                    and pdf_info(old).get("Title") == pdf_info(new).get("Title"))
        else:
            a, b = epub_signature(old), epub_signature(new)
            same = a == b
        if not same:
            problems.fail("shipped %s is stale: rebuild with make companions" % rel)


# ------------------------------------------------------------------ scratch

def copy_sources(dest):
    try:
        listed = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True).stdout.decode()
        files = [f for f in listed.split("\0") if f]
    except (OSError, subprocess.CalledProcessError):
        files = []
        for base, dirs, names in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in (".git", "build", "reveal.js", "__pycache__")]
            files += [os.path.relpath(os.path.join(base, n), ROOT) for n in names]
    for rel in files:
        if rel.startswith(SKIP_COPY) or not os.path.isfile(os.path.join(ROOT, rel)):
            continue
        target = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copy2(os.path.join(ROOT, rel), target)


def make_companions(scratch, problems, force=True):
    cmd = ["make"] + (["-B"] if force else []) + ["companions"]
    res = run(cmd, scratch)
    if res.returncode != 0:
        problems.fail("%s failed (exit %d)\n%s" % (" ".join(cmd), res.returncode, res.stdout[-1500:]))
        return False
    for book in ("pdf", "epub", "markdown", "html"):
        stray = os.path.join(scratch, "build", book, "%s.%s" % (BOOK_NAME, "md" if book == "markdown" else book))
        if os.path.exists(stray):
            problems.fail("make companions built the book (%s)" % os.path.relpath(stray, scratch))
    leftovers = [n for n in os.listdir(os.path.join(scratch, "build/pdf"))
                 if n.startswith("work-")]
    if leftovers:
        problems.fail("the build left intermediates in build/pdf: %s" % leftovers)
    return True


def artifact_text(base, volume):
    """Text of both formats of one volume, for the rebuild probes."""
    pdf = pdf_text(os.path.join(base, rel_artifact(volume, "pdf"))) or ""
    epub = Epub(os.path.join(base, rel_artifact(volume, "epub"))).text()
    return squash(pdf), squash(epub)


def probe_rebuild(scratch, problems):
    """Change one source of each companion and rebuild with plain make."""
    cases = (
        ("guide", "course/study-guide/network.md", "curriculum"),
        ("curriculum", "course/curriculum.md", "guide"),
    )
    for volume, source, other in cases:
        marker = "Rebuild probe ZQXJK%s" % volume.upper()
        before_other = {k: hashlib.sha256(read_bytes(os.path.join(scratch, rel_artifact(other, k)))).hexdigest()
                        for k in ("pdf", "epub")}
        path = os.path.join(scratch, source)
        text = read_text(path)
        first = re.search(r"^## .*$", text, re.M)
        if not first:
            problems.fail("probe: %s has no level-2 heading" % source)
            continue
        text = text[:first.start()] + marker + " is a paragraph that the rebuild test adds.\n\n" + text[first.start():]
        os.utime(path, None)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        if not make_companions(scratch, problems, force=False):
            continue
        for kind in ("pdf", "epub"):
            pdf_c, epub_c = artifact_text(scratch, volume)
            got = pdf_c if kind == "pdf" else epub_c
            if squash(marker) not in got:
                problems.fail("rebuild probe: a change to %s did not reach the %s %s"
                              % (source, volume, kind))
            after = hashlib.sha256(read_bytes(os.path.join(scratch, rel_artifact(other, kind)))).hexdigest()
            if after != before_other[kind]:
                problems.fail("rebuild probe: a change to %s rebuilt the %s %s" % (source, other, kind))
            o_pdf, o_epub = artifact_text(scratch, other)
            if squash(marker) in (o_pdf if kind == "pdf" else o_epub):
                problems.fail("rebuild probe: the change to %s appears in the %s %s"
                              % (source, other, kind))


# ------------------------------------------------------------------ main

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--keep", action="store_true", help="keep the scratch folder")
    parser.add_argument("--self-test", action="store_true",
                        help="run the tests that prove this check catches faults")
    args = parser.parse_args(argv)
    if args.self_test:
        try:
            check_tools()
        except CannotRun as exc:
            print("CANNOT RUN: %s" % exc)
            return 2
        sys.path.insert(0, HERE)
        import unittest
        import test_check_editions
        suite = unittest.defaultTestLoader.loadTestsFromModule(test_check_editions)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1
    problems = Problems()
    try:
        check_tools()
        expect = Expect(ROOT)
        scratch = tempfile.mkdtemp(prefix="editions-")
        try:
            print("scratch build in %s" % scratch)
            copy_sources(scratch)
            if not make_companions(scratch, problems):
                return 1
            for rel in all_artifacts():
                path = os.path.join(scratch, rel)
                print("built %s (%d bytes)" % (rel, os.path.getsize(path) if os.path.isfile(path) else 0))
            check_volumes(scratch, expect, problems)
            compare_shipped(ROOT, scratch, problems)
            probe_rebuild(scratch, problems)
        finally:
            if args.keep:
                print("kept scratch folder %s" % scratch)
            else:
                shutil.rmtree(scratch, ignore_errors=True)
    except CannotRun as exc:
        print("CANNOT RUN: %s" % exc)
        return 2
    if len(problems):
        print("%d problem(s)" % len(problems))
        return 1
    print("ok: six artifacts, fresh scratch build equals the shipped editions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
