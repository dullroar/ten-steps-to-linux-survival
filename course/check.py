#!/usr/bin/env python3
"""Course checks: study guide units and the self-study curriculum.

Run me when: you write or change a study guide file, the curriculum, a chapter
heading that they link to, or a coverage catalog shard.

Usage:
    check.py guide GROUP|all     check course/study-guide/GROUP.md
    check.py curriculum          check course/curriculum.md
    check.py all                 every guide group plus the curriculum

Options: --root DIR          repository root (default: the parent of this folder)
         --catalog-dir DIR   catalog shards (default ROOT/exercises/linux/coverage/catalog)

Exit status (same convention as the coverage checker): 0 every check passed;
1 a problem in the guide or curriculum (printed as `FAIL [scope] message`);
2 the check cannot run (unknown group, missing shard or chapter source),
printed as `CANNOT RUN: reason`.

The format is defined in README.md. Python standard library only. It reads
sources only, never built files. A printed command is not run here: it still
needs execution in the chapter lab or the final walkthrough.
"""
import csv
import os
import re
import sys
import urllib.parse

GROUPS = {
    "start": ["Step-1", "Step00", "Step01", "Colophon"],
    "files": ["Step02"],
    "search": ["Step03", "Step04", "Step05"],
    "editor": ["Step06"],
    "network": ["Step07"],
    "operations": ["Step08", "Step09"],
    "admin": ["Step10", "Appendices"],
}
# Sources that need no unit of their own (production notes). Their bound
# catalog rows still have to be mapped by some unit of the group.
NO_UNIT_REQUIRED = {"Colophon"}
BOUND_KINDS = {"exercise", "error", "script", "keys", "variation", "check"}
BOOK_ORDER = ["Step-1", "Step00"] + ["Step%02d" % n for n in range(1, 11)] + ["Appendices"]
REQUIRED_READINGS = BOOK_ORDER  # orientation, Steps 1-10, appendix practice

BOOK_NAME = "Ten Steps to Linux Survival"
GUIDE_NAME = BOOK_NAME + " Study Guide"
CURRICULUM_NAME = BOOK_NAME + " Curriculum"

UNIT_FIELDS = ["Book", "Objective", "Lab", "Predict", "Trace", "Vary", "Expect",
               "Diagnose", "Reset", "Check", "Covers"]
MODULE_FIELDS = ["Prerequisites", "Time", "Read", "Guide", "Lab", "Checkpoint",
                 "Remediation", "Evidence"]

ID_RE = r"C-[A-Za-z]+-?\d*-\d{3,}"
RANGE_RE = re.compile("(%s)\\.\\.(%s)" % (ID_RE, ID_RE))
ID_FIND = re.compile(ID_RE)
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
LABEL_RE = re.compile(r"^\*(Host shell|Container Bash|Output):\*$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
ATTR_RE = re.compile(r"\s*\{([^{}]*)\}\s*$")
FIELD_RE = re.compile(r"^\*\*([A-Za-z]+):\*\*\s*(.*)$")
LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
UNIT_HEAD_RE = re.compile(r"^Unit (U-[A-Za-z0-9-]+): (.+?)$")
MODULE_HEAD_RE = re.compile(r"^Module (M\d\d): (.+?)$")
TIME_RE = re.compile(r"\b\d+(?:\.\d+)?\s*(?:minutes?|mins?|hours?|hrs?|h)\b", re.I)


class CannotRun(Exception):
    pass


class Report:
    def __init__(self):
        self.problems = []

    def fail(self, scope, msg):
        self.problems.append("FAIL [%s] %s" % (scope, msg))


# ---------------------------------------------------------------- Markdown

def read_text(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError as exc:
        raise CannotRun("cannot read %s: %s" % (path, exc.strerror))


def scan(text):
    """Yield (lineno, line, in_fence) for every line. Fence marker lines are
    reported with in_fence True."""
    fence = None
    for n, line in enumerate(text.split("\n"), 1):
        m = FENCE_RE.match(line)
        if fence is None:
            if m:
                fence = m.group(1)
                yield n, line, True
                continue
            yield n, line, False
        else:
            yield n, line, True
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) \
                    and line.strip() == m.group(1):
                fence = None


def plain(text):
    """Heading or link text without Markdown decoration, for comparison."""
    text = re.sub(r"\\[A-Za-z]+(\{[^}]*\})*", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[`*_]", "", text)
    text = text.replace("\\", "")
    return re.sub(r"\s+", " ", text).strip().casefold()


def slug(text):
    """Approximate Pandoc's auto identifier."""
    t = plain(text).replace("\u2019", "").replace("'", "")
    t = re.sub(r"[^\w\s.\-]", "", t)
    t = re.sub(r"\s+", "-", t.strip())
    t = re.sub(r"^[^a-z]+", "", t)
    return t or "section"


def headings(text):
    """List of dicts: level, text, id, line. Auto IDs get Pandoc's -1, -2."""
    out, seen = [], {}
    for n, line, infence in scan(text):
        if infence:
            continue
        m = HEADING_RE.match(line)
        if not m:
            continue
        body, explicit = m.group(2), None
        am = ATTR_RE.search(body)
        if am:
            idm = re.search(r"#([^\s}]+)", am.group(1))
            explicit = idm.group(1) if idm else None
            body = body[:am.start()]
        body = body.rstrip("#").strip()
        if explicit:
            hid = explicit
        else:
            base = slug(body)
            k = seen.get(base, 0)
            seen[base] = k + 1
            hid = base if k == 0 else "%s-%d" % (base, k)
        out.append({"level": len(m.group(1)), "text": body, "id": hid, "line": n})
    return out


def links(lines):
    """Inline links outside fences and code spans: (lineno, text, target)."""
    res = []
    for n, line, infence in lines:
        if infence:
            continue
        clean = re.sub(r"`[^`]*`", "", line)
        for m in LINK_RE.finditer(clean):
            res.append((n, m.group(2), m.group(3)))
    return res


# ---------------------------------------------------------------- Context

class Ctx:
    def __init__(self, root, catalog_dir):
        self.root = os.path.abspath(root)
        self.catalog_dir = catalog_dir or os.path.join(
            self.root, "exercises", "linux", "coverage", "catalog")
        self._heads = {}
        self._shards = {}
        self.report = Report()
        self.notes = []
        self.defer_curriculum = False  # set by `guide` mode only

    def path(self, *parts):
        return os.path.join(self.root, *parts)

    def heads(self, relpath):
        if relpath not in self._heads:
            self._heads[relpath] = headings(read_text(self.path(relpath)))
        return self._heads[relpath]

    def chapter(self, stem):
        p = stem + ".md"
        if not os.path.isfile(self.path(p)):
            raise CannotRun("missing chapter source %s" % p)
        return p

    def shard(self, group):
        """List of (id, kind) in file order."""
        if group not in self._shards:
            p = os.path.join(self.catalog_dir, group + ".tsv")
            if not os.path.isfile(p):
                raise CannotRun("missing catalog shard %s" % p)
            rows = []
            with open(p, encoding="utf-8", newline="") as fh:
                rd = csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)
                header = next(rd, [])
                if "id" not in header or "kind" not in header:
                    raise CannotRun("shard %s lacks the id and kind columns" % p)
                i, k = header.index("id"), header.index("kind")
                for r in rd:
                    if len(r) > max(i, k):
                        rows.append((r[i], r[k]))
            self._shards[group] = rows
        return self._shards[group]


def id_stem(cid):
    return cid[2:].rsplit("-", 1)[0]


def id_num(cid):
    return int(cid.rsplit("-", 1)[1])


# ---------------------------------------------------------------- Links

def check_links(ctx, relfile, text, scope):
    """Resolve every relative link and anchor of one source file."""
    lns = list(scan(text))
    base = os.path.dirname(ctx.path(relfile))
    own = None
    for n, ltext, target in links(lns):
        if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target) or target.startswith("//"):
            continue  # external: not checked here
        path, _, frag = target.partition("#")
        path = urllib.parse.unquote(path)
        if path == "":
            full, rel = ctx.path(relfile), relfile
        else:
            full = os.path.normpath(os.path.join(base, path))
            rel = os.path.relpath(full, ctx.root)
            if rel.startswith(".."):
                ctx.report.fail(scope, "%s:%d link leaves the repository: %s" % (relfile, n, target))
                continue
        if rel.replace(os.sep, "/").startswith("build/"):
            ctx.report.fail(scope, "%s:%d link depends on a built file: %s" % (relfile, n, target))
            continue
        if not os.path.exists(full):
            if ctx.defer_curriculum and rel.replace(os.sep, "/") == "course/curriculum.md":
                note = ("NOTE [%s] %s:%d link to the curriculum is not checked in guide mode "
                        "because course/curriculum.md does not exist yet; `curriculum` and `all` "
                        "check it" % (scope, relfile, n))
                if note not in ctx.notes:
                    ctx.notes.append(note)
                continue
            ctx.report.fail(scope, "%s:%d unresolved link target: %s" % (relfile, n, target))
            continue
        if frag and full.endswith(".md") and os.path.isfile(full):
            if rel == relfile:
                own = own if own is not None else {h["id"] for h in headings(text)}
                ids = own
            else:
                ids = {h["id"] for h in ctx.heads(rel)}
            if urllib.parse.unquote(frag) not in ids:
                ctx.report.fail(scope, "%s:%d unresolved anchor #%s in %s" % (relfile, n, frag, target))


def resolve_book_link(ctx, relfile, ltext, target):
    """For a link into a chapter source, return (stem, problem or None).
    The text must be a real heading of that file and the anchor its id.
    Returns (None, None) when the target is not a chapter source."""
    path, _, frag = target.partition("#")
    full = os.path.normpath(os.path.join(os.path.dirname(ctx.path(relfile)), urllib.parse.unquote(path)))
    rel = os.path.relpath(full, ctx.root).replace(os.sep, "/")
    stem = rel[:-3] if rel.endswith(".md") else None
    if stem not in BOOK_ORDER and stem not in NO_UNIT_REQUIRED:
        return None, None
    if not os.path.isfile(full):
        return stem, "chapter source %s does not exist" % rel
    heads = ctx.heads(rel)
    want = plain(ltext)
    match = [h for h in heads if plain(h["text"]) == want]
    if not match:
        return stem, "%r is not a heading of %s" % (ltext, rel)
    if not frag:
        return stem, "book link to %s needs the heading anchor" % rel
    if not any(h["id"] == frag for h in match):
        return stem, "anchor #%s is not the id of heading %r in %s (expected #%s)" % (
            frag, ltext, rel, match[0]["id"])
    return stem, None


# ---------------------------------------------------------------- Fields

def split_sections(text, level):
    """Split into [(heading dict or None, [(n, line, infence)])] at ATX headings of `level`."""
    hs = {h["line"]: h for h in headings(text) if h["level"] == level}
    secs, cur, buf = [], None, []
    for n, line, infence in scan(text):
        if n in hs:
            secs.append((cur, buf))
            cur, buf = hs[n], []
        else:
            buf.append((n, line, infence))
    secs.append((cur, buf))
    return secs


def fields_of(buf, names):
    """{label: [(n, line, infence)]} for **Label:** lines outside fences."""
    out, cur = {}, None
    for n, line, infence in buf:
        m = None if infence else FIELD_RE.match(line)
        if m and m.group(1) in names:
            cur = m.group(1)
            if cur in out:
                out[cur + "#dup"] = []
            out[cur] = [(n, m.group(2), False)]
        elif cur is not None:
            out[cur].append((n, line, infence))
    return out


def ftext(field):
    return "\n".join(l for _, l, _ in field)


def fences(buf):
    """[(open line no, label or None, body text)] for fenced blocks in buf."""
    res, prev, cur = [], "", None
    for n, line, infence in buf:
        if infence:
            if cur is None:
                cur = [n, prev, []]
                continue
            if FENCE_RE.match(line) and line.strip() and set(line.strip()) <= {"`", "~"}:
                m = LABEL_RE.match(cur[1].strip())
                res.append((cur[0], m.group(1) if m else None, "\n".join(cur[2])))
                cur, prev = None, ""
                continue
            cur[2].append(line)
        else:
            if line.strip():
                prev = line
    if cur is not None:
        m = LABEL_RE.match(cur[1].strip())
        res.append((cur[0], m.group(1) if m else None, "\n".join(cur[2])))
    return res


def check_fences(ctx, scope, where, buf):
    for n, label, body in fences(buf):
        if label is None:
            ctx.report.fail(scope, "%s: fenced block at line %d has no label line "
                            "(*Host shell:*, *Container Bash:* or *Output:*) before it" % (where, n))
        elif label == "Container Bash" and re.search(r"(^|[\s/])docker(\.sh)?\b", body):
            ctx.report.fail(scope, "%s: block at line %d is labeled Container Bash but runs a host "
                            "command (docker); label it Host shell" % (where, n))


# ---------------------------------------------------------------- Guide

def load_guide(ctx, group):
    """Parse a guide file. Returns (text, units) or (None, []) if missing.
    unit: dict id, anchor, title, heading line, fields, buf, book (stem, heading)"""
    rel = "course/study-guide/%s.md" % group
    if not os.path.isfile(ctx.path(rel)):
        return rel, None, []
    text = read_text(ctx.path(rel))
    units = []
    for h, buf in split_sections(text, 2):
        if h is None or not h["text"].startswith("Unit "):
            continue
        units.append({"h": h, "buf": buf})
    return rel, text, units


def expand_ids(ctx, scope, group, where, text, rows_by_id, rows):
    """Cited IDs of `text` as a set. Reports unknown and out-of-group IDs."""
    cited = set()
    allowed = {s for s in GROUPS[group]}

    def known(cid, how):
        if id_stem(cid) not in allowed:
            ctx.report.fail(scope, "%s: out-of-group coverage ID %s (group %s owns %s)" % (
                where, cid, group, ", ".join(GROUPS[group])))
            return False
        if cid not in rows_by_id:
            ctx.report.fail(scope, "%s: unknown coverage ID %s (not in the %s shard)" % (where, cid, group))
            return False
        return True

    for m in RANGE_RE.finditer(text):
        a, b = m.group(1), m.group(2)
        ok = known(a, "start") & known(b, "end")
        if ok and id_stem(a) != id_stem(b):
            ctx.report.fail(scope, "%s: range %s..%s crosses chapters" % (where, a, b))
        elif ok and id_num(a) > id_num(b):
            ctx.report.fail(scope, "%s: range %s..%s is reversed" % (where, a, b))
        elif ok:
            for cid, _ in rows:
                if id_stem(cid) == id_stem(a) and id_num(a) <= id_num(cid) <= id_num(b):
                    cited.add(cid)
    rest = RANGE_RE.sub(" ", text)
    for m in ID_FIND.finditer(rest):
        cid = m.group(0)
        if known(cid, "id"):
            cited.add(cid)
    return cited


def check_guide(ctx, group):
    scope = group
    sources = GROUPS[group]
    for s in sources:
        ctx.chapter(s)
    rows = ctx.shard(group)
    rows_by_id = dict(rows)
    rel, text, units = load_guide(ctx, group)
    if text is None:
        ctx.report.fail(scope, "missing guide file %s" % rel)
        return
    heads = headings(text)
    if len([h for h in heads if h["level"] == 1]) != 1:
        ctx.report.fail(scope, "%s needs exactly one level-1 heading (the guide title)" % rel)
    if BOOK_NAME not in text:
        ctx.report.fail(scope, "%s must name the book %r for offline readers" % (rel, BOOK_NAME))
    if CURRICULUM_NAME not in text or not any(
            os.path.normpath(os.path.join("course", "study-guide", t.partition("#")[0])) ==
            os.path.join("course", "curriculum.md") for _, _, t in links(list(scan(text)))):
        ctx.report.fail(scope, "%s must name %r and link to ../curriculum.md" % (rel, CURRICULUM_NAME))
    check_links(ctx, rel, text, scope)

    # headings that claim to be units but are not well formed, duplicates
    seen_ids, seen_anchor = set(), set()
    mapped, covered_sources, parsed = set(), set(), []
    for u in units:
        h, buf = u["h"], u["buf"]
        where = "%s:%d" % (rel, h["line"])
        m = UNIT_HEAD_RE.match(h["text"])
        if not m:
            ctx.report.fail(scope, "%s malformed unit heading %r (use: Unit U-STEM: Title)" % (where, h["text"]))
            continue
        uid = m.group(1)
        if h["id"] != uid.lower():
            ctx.report.fail(scope, "%s unit %s needs the anchor {#%s}, found #%s" % (
                where, uid, uid.lower(), h["id"]))
        if uid in seen_ids:
            ctx.report.fail(scope, "%s duplicate unit ID %s" % (where, uid))
        seen_ids.add(uid)
        fl = fields_of(buf, UNIT_FIELDS)
        for name in UNIT_FIELDS:
            if name + "#dup" in fl:
                ctx.report.fail(scope, "%s unit %s repeats field %s" % (where, uid, name))
            if name not in fl:
                ctx.report.fail(scope, "%s unit %s lacks the %s field" % (where, uid, name))
            elif not ftext(fl[name]).strip():
                ctx.report.fail(scope, "%s unit %s has an empty %s field" % (where, uid, name))
        # Book field: a real heading of a chapter of this group
        stem = None
        if "Book" in fl:
            btext = ftext(fl["Book"])
            if BOOK_NAME not in btext:
                ctx.report.fail(scope, "%s unit %s: Book field must name %r" % (where, uid, BOOK_NAME))
            blinks = links([(n, l, False) for n, l, _ in fl["Book"]])
            if len(blinks) != 1:
                ctx.report.fail(scope, "%s unit %s: Book field needs exactly one link to a chapter "
                                "heading" % (where, uid))
            else:
                _, lt, tg = blinks[0]
                stem, prob = resolve_book_link(ctx, rel, lt, tg)
                if stem is None:
                    ctx.report.fail(scope, "%s unit %s: Book link %s is not a book chapter source"
                                    % (where, uid, tg))
                elif stem not in sources:
                    ctx.report.fail(scope, "%s unit %s: incorrect chapter target %s.md (group %s owns %s)"
                                    % (where, uid, stem, group, ", ".join(s + ".md" for s in sources)))
                    stem = None
                elif prob:
                    ctx.report.fail(scope, "%s unit %s: incorrect chapter heading: %s" % (where, uid, prob))
                else:
                    covered_sources.add(stem)
                    if not (uid == "U-" + stem or re.match(r"^U-%s-[a-z][a-z0-9-]*$" % re.escape(stem), uid)):
                        ctx.report.fail(scope, "%s unit ID %s must be U-%s or U-%s-suffix"
                                        % (where, uid, stem, stem))
                    parsed.append((uid, stem, lt, tg))
        # Lab: directory, a Container Bash block
        if "Lab" in fl:
            if not re.search(r"\bDirectory:", ftext(fl["Lab"])):
                ctx.report.fail(scope, "%s unit %s: Lab field needs a 'Directory:' line" % (where, uid))
            if not any(lb == "Container Bash" for _, lb, _ in fences(fl["Lab"])):
                ctx.report.fail(scope, "%s unit %s: Lab field needs a *Container Bash:* block" % (where, uid))
        check_fences(ctx, scope, "%s unit %s" % (where, uid), buf)
        if "Trace" in fl:
            if not fences(fl["Trace"]):
                ctx.report.fail(scope, "%s unit %s: Trace needs a fenced worked example" % (where, uid))
            if not ID_FIND.search(ftext(fl["Trace"])):
                ctx.report.fail(scope, "%s unit %s: Trace cites no coverage ID" % (where, uid))
        if "Vary" in fl and not fences(fl["Vary"]):
            ctx.report.fail(scope, "%s unit %s: Vary needs a fenced variation or failure" % (where, uid))
        if "Check" in fl and not re.search(r"\b(Answer|Evidence):", ftext(fl["Check"])):
            ctx.report.fail(scope, "%s unit %s: Check needs an 'Answer:' or 'Evidence:' line" % (where, uid))
        body = "\n".join(l for _, l, _ in buf)
        mapped |= expand_ids(ctx, scope, group, "%s unit %s" % (where, uid), body, rows_by_id, rows)

    # one unit per instructional source
    for s in sources:
        if s in NO_UNIT_REQUIRED:
            continue
        if s not in covered_sources:
            ctx.report.fail(scope, "missing unit for %s.md in %s" % (s, rel))
    # appendix practice: a unit must teach from the Examples section
    if "Appendices" in sources:
        ah = ctx.heads("Appendices.md")
        ex = next((i for i, h in enumerate(ah) if h["text"] == "Examples"), None)
        ok = False
        if ex is not None:
            tail = {h["id"] for h in ah[ex:]}
            for _, stem, lt, tg in parsed:
                if stem == "Appendices" and tg.partition("#")[2] in tail:
                    ok = True
        if not ok:
            ctx.report.fail(scope, "no unit for appendix practice: one Appendices unit must link to the "
                            "Examples heading or a heading under it")
    # coverage: every bound row mapped
    for cid, kind in rows:
        if kind in BOUND_KINDS and cid not in mapped:
            ctx.report.fail(scope, "coverage ID %s (%s) is not mapped to any unit" % (cid, kind))
    return parsed


# ---------------------------------------------------------------- Curriculum

def check_curriculum(ctx):
    scope = "curriculum"
    rel = "course/curriculum.md"
    if not os.path.isfile(ctx.path(rel)):
        ctx.report.fail(scope, "missing curriculum file %s" % rel)
        return
    for g in GROUPS:
        for s in GROUPS[g]:
            ctx.chapter(s)
    text = read_text(ctx.path(rel))
    check_links(ctx, rel, text, scope)
    hs = headings(text)
    if len([h for h in hs if h["level"] == 1]) != 1:
        ctx.report.fail(scope, "%s needs exactly one level-1 heading" % rel)
    for name in (BOOK_NAME, GUIDE_NAME):
        if name not in text:
            ctx.report.fail(scope, "%s must name %r for offline readers" % (rel, name))

    # all guide units, by group file
    units = {}
    for g in GROUPS:
        grel, gtext, gunits = load_guide(ctx, g)
        if gtext is None:
            ctx.report.fail(scope, "guide file %s is missing, so its units cannot resolve" % grel)
            continue
        for u in gunits:
            m = UNIT_HEAD_RE.match(u["h"]["text"])
            if m:
                units[m.group(1)] = g
    all_ids = {r for g in GROUPS for r, _ in _safe_shard(ctx, g)}
    sections = {}
    for h, buf in split_sections(text, 2):
        if h is not None:
            sections[plain(h["text"])] = buf
    required = ["audience and prerequisites", "outcomes", "route", "evidence log", "capstone"]
    for name in required:
        if name not in sections:
            ctx.report.fail(scope, "missing section '%s' (level-2 heading)" % name)
        elif not "".join(l for _, l, _ in sections[name]).strip():
            ctx.report.fail(scope, "section '%s' is empty" % name)

    # modules
    route = sections.get("route", [])
    mods = []
    rtext = "\n".join(l for _, l, _ in route)
    rsecs = split_sections(rtext, 3) if route else []
    # line numbers inside split_sections of a slice restart; use heading text only
    for h, buf in rsecs:
        if h is None:
            continue
        mods.append((h, buf))
    if not mods:
        ctx.report.fail(scope, "the Route section has no modules (### Module M01: Title)")
    read_stems, referenced, first_seen = [], set(), []
    for i, (h, buf) in enumerate(mods, 1):
        m = MODULE_HEAD_RE.match(h["text"])
        if not m:
            ctx.report.fail(scope, "malformed module heading %r (use: Module M01: Title)" % h["text"])
            continue
        mid = m.group(1)
        if mid != "M%02d" % i:
            ctx.report.fail(scope, "module %s is out of order (expected M%02d)" % (mid, i))
        if h["id"] != mid.lower():
            ctx.report.fail(scope, "module %s needs the anchor {#%s}" % (mid, mid.lower()))
        fl = fields_of(buf, MODULE_FIELDS)
        for name in MODULE_FIELDS:
            if name not in fl:
                ctx.report.fail(scope, "module %s lacks the %s field" % (mid, name))
            elif not ftext(fl[name]).strip():
                ctx.report.fail(scope, "module %s has an empty %s field" % (mid, name))
        if "Time" in fl and ftext(fl["Time"]).strip() and not TIME_RE.search(ftext(fl["Time"])):
            ctx.report.fail(scope, "module %s: Time needs an estimate such as '90 minutes' or '2 hours'" % mid)
        if "Read" in fl:
            n_book = 0
            for _, lt, tg in links([(n, l, False) for n, l, _ in fl["Read"]]):
                stem, prob = resolve_book_link(ctx, rel, lt, tg)
                if stem is None:
                    continue
                n_book += 1
                if prob:
                    ctx.report.fail(scope, "module %s: incorrect reading: %s" % (mid, prob))
                else:
                    read_stems.append(stem)
                    if stem not in first_seen:
                        first_seen.append(stem)
            if n_book == 0 and ftext(fl["Read"]).strip():
                ctx.report.fail(scope, "module %s: Read cites no book chapter heading link" % mid)
        if "Guide" in fl:
            glinks = links([(n, l, False) for n, l, _ in fl["Guide"]])
            n_units = 0
            for _, lt, tg in glinks:
                um = re.search(r"U-[A-Za-z0-9-]+", lt)
                if not um:
                    continue
                uid = um.group(0)
                n_units += 1
                path, _, frag = tg.partition("#")
                if uid not in units:
                    ctx.report.fail(scope, "module %s: guide unit %s does not exist" % (mid, uid))
                    continue
                if os.path.basename(path) != units[uid] + ".md" or frag != uid.lower():
                    ctx.report.fail(scope, "module %s: link for %s must target study-guide/%s.md#%s"
                                    % (mid, uid, units[uid], uid.lower()))
                referenced.add(uid)
            for um in re.finditer(r"U-[A-Za-z0-9-]+", ftext(fl["Guide"])):
                if um.group(0) not in units:
                    ctx.report.fail(scope, "module %s: guide unit %s does not exist" % (mid, um.group(0)))
            if n_units == 0 and ftext(fl["Guide"]).strip():
                ctx.report.fail(scope, "module %s: Guide cites no unit link" % mid)
        if "Lab" in fl and ftext(fl["Lab"]).strip():
            lab = fl["Lab"]
            has_id = any(cid in all_ids for cid in ID_FIND.findall(ftext(lab)))
            if not has_id and not any(lb == "Container Bash" for _, lb, _ in fences(lab)):
                ctx.report.fail(scope, "module %s: Lab needs a lab action (*Container Bash:* block) or "
                                "an existing coverage ID" % mid)
            for cid in ID_FIND.findall(ftext(lab)):
                if cid not in all_ids:
                    ctx.report.fail(scope, "module %s: unknown coverage ID %s" % (mid, cid))
        check_fences(ctx, scope, "module %s" % mid, buf)
    for s in REQUIRED_READINGS:
        if s not in read_stems:
            ctx.report.fail(scope, "no module reads %s.md (orientation, Steps 1-10 and appendix practice "
                            "all need a module)" % s)
    order = [BOOK_ORDER.index(s) for s in first_seen if s in BOOK_ORDER]
    if order != sorted(order):
        ctx.report.fail(scope, "modules are out of book order (first readings: %s)" % ", ".join(first_seen))
    for uid in sorted(units):
        if uid not in referenced:
            ctx.report.fail(scope, "guide unit %s is not used by any module" % uid)

    # evidence log
    elog = sections.get("evidence log", [])
    etext = "\n".join(l for _, l, _ in elog)
    rows = [l for l in etext.split("\n") if l.strip().startswith("|")]
    hdr = next((r for r in rows if "prediction" in r.lower() and "observed" in r.lower()), None)
    if hdr is None:
        ctx.report.fail(scope, "Evidence log needs a table with Prediction and Observed columns")
    else:
        data = [r for r in rows if r is not hdr and not re.match(r"^\|[\s:|-]+\|?$", r.strip())]
        filled = [r for r in data if all(c.strip() for c in r.strip().strip("|").split("|"))]
        if not filled or "filled example" not in etext.lower():
            ctx.report.fail(scope, "Evidence log needs a 'Filled example' with a fully filled table row")

    # capstone
    cap = sections.get("capstone", [])
    csub = {plain(h["text"]): b for h, b in split_sections("\n".join(l for _, l, _ in cap), 3) if h}
    for name in ("expected artifacts", "rubric"):
        if name not in csub:
            ctx.report.fail(scope, "Capstone lacks the '%s' subsection (level-3 heading)" % name)
        elif not "".join(l for _, l, _ in csub[name]).strip():
            ctx.report.fail(scope, "Capstone '%s' is empty" % name)
    if "rubric" in csub:
        rt = "\n".join(l for _, l, _ in csub["rubric"])
        trs = [r for r in rt.split("\n") if r.strip().startswith("|")]
        head = trs[0].lower() if trs else ""
        body = [r for r in trs[1:] if not re.match(r"^\|[\s:|-]+\|?$", r.strip())]
        if "points" not in head or "criterion" not in head or len(body) < 3:
            ctx.report.fail(scope, "Capstone rubric needs a table with Criterion and Points columns "
                            "and at least three criteria")
        if not re.search(r"Passing score:\s*\d+", rt):
            ctx.report.fail(scope, "Capstone rubric needs a 'Passing score: N' line")
    if "expected artifacts" in csub and not any(
            l.strip().startswith(("*", "-", "|")) for _, l, _ in csub["expected artifacts"]):
        ctx.report.fail(scope, "Capstone expected artifacts must be a list or table")


def _safe_shard(ctx, g):
    try:
        return ctx.shard(g)
    except CannotRun:
        return []


# ---------------------------------------------------------------- Main

def run(argv, out=None):
    out = out or sys.stdout
    args, opts, i = [], {"root": None, "catalog_dir": None}, 0
    default_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    while i < len(argv):
        a = argv[i]
        if a in ("--root", "--catalog-dir"):
            if i + 1 >= len(argv):
                print("CANNOT RUN: %s needs a value" % a, file=out)
                return 2
            opts[a[2:].replace("-", "_")] = argv[i + 1]
            i += 2
        else:
            args.append(a)
            i += 1
    ctx = Ctx(opts["root"] or default_root, opts["catalog_dir"])
    usage = "usage: check.py guide GROUP|all | curriculum | all"
    if not args:
        print("CANNOT RUN: " + usage, file=out)
        return 2
    cmd = args[0]
    try:
        if cmd == "guide" and len(args) == 2:
            ctx.defer_curriculum = True
            if args[1] != "all" and args[1] not in GROUPS:
                raise CannotRun("unknown group %r (groups: %s)" % (args[1], ", ".join(GROUPS)))
            for g in (GROUPS if args[1] == "all" else [args[1]]):
                check_guide(ctx, g)
        elif cmd == "curriculum" and len(args) == 1:
            check_curriculum(ctx)
        elif cmd == "all" and len(args) == 1:
            for g in GROUPS:
                check_guide(ctx, g)
            check_curriculum(ctx)
        else:
            raise CannotRun(usage)
    except CannotRun as exc:
        print("CANNOT RUN: %s" % exc, file=out)
        return 2
    for note in ctx.notes:
        print(note, file=out)
    for p in ctx.report.problems:
        print(p, file=out)
    if ctx.report.problems:
        print("%d problem(s)" % len(ctx.report.problems), file=out)
        return 1
    print("%s ok" % " ".join(args), file=out)
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
