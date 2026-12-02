#!/usr/bin/env python3
"""Coverage contract: every printed Linux action has a row, and a result.

Run me when: you write or change a coverage catalog shard, a chapter source
that a shard covers, or a replay result report.

Usage:
    check.py audit GROUP|all             check catalog shards against the book
    check.py results GROUP|all REPORT    check a replay report against the shards
    check.py candidates GROUP            print the source candidates (a worksheet)

Options: --catalog-dir DIR  --book-dir DIR  --inventory FILE
         --baseline-ref REF (default b30be8b)  --baseline-dir DIR

`audit` runs on the host. It reads the baseline text from Git (or from
--baseline-dir). `results` needs only the shards, the current chapter files,
the legacy inventory and the report, so it runs in the reader image.

Exit status: 0 all checks pass; 1 a coverage or result problem; 2 the check
cannot run (unknown group, missing shard, missing chapter, missing or
unreadable report, no Git history for `audit`).

The format is defined in README.md. Python standard library only.
"""
import csv
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
BASELINE = "b30be8b"
DEFAULT_CATALOG = os.path.join(HERE, "catalog")
DEFAULT_INVENTORY = os.path.join(HERE, "..", "inventory.tsv")

# Group name -> chapter source stems (from plans/archive/docker-self-study/plan.md).
GROUPS = {
    "start": ["Step-1", "Step00", "Step01", "Colophon"],
    "files": ["Step02"],
    "search": ["Step03", "Step04", "Step05"],
    "editor": ["Step06"],
    "network": ["Step07"],
    "operations": ["Step08", "Step09"],
    "admin": ["Step10", "Appendices"],
}

COLUMNS = [
    "id", "legacy", "base_loc", "cur_loc", "anchor", "heading", "kind",
    "action", "start_state", "tools", "expected_status", "observable",
    "binding", "reason",
]
REPORT_COLUMNS = [
    "row", "status", "assertions", "expected_status", "observed_status",
    "command", "diagnostic", "scenario", "seq", "detail",
]

# Rows that a replay must prove. Each needs a result with a pass status.
BOUND = {"exercise", "error", "script", "keys", "variation", "check"}
# Rows that print or describe but ask the reader to do nothing.
PLAIN = {"output", "artwork", "glossary", "narrative", "syntax"}
KINDS = BOUND | PLAIN | {"platform-excluded", "host-bootstrap", "blocked", "removed"}
TAGS = {"fence", "cmd", "try", "check", "variation", "image", "prose"}
PLATFORMS = {"windows", "cmd", "powershell", "bsd", "macos"}

LOC_RE = re.compile(
    r"^(?P<file>[A-Za-z0-9_-]+\.md):(?P<s>\d+)(?:-(?P<e>\d+))?"
    r"#(?P<tag>[a-z]+)$")
BINDING_RE = re.compile(r"^(legacy:)?[a-z][a-z0-9-]*/[A-Za-z0-9_.-]+$")
STATUS_RE = re.compile(r"^(0|[1-9][0-9]{0,2}|nonzero|n/a)$")
EMPTY = {"", "-"}

# Command words used to recognise a root prompt line "# cmd" (not a comment)
# and an unprompted block that is really a command.
KNOWN_COMMANDS = set("""
ls cd pwd cat cp mv rm mkdir rmdir touch find grep egrep fgrep sed awk sort
uniq wc head tail cut tr tee xargs diff du df file ln chmod chown chgrp
echo printf read set unset export env alias type which man info help apropos
whatis ps top kill killall pkill jobs bg fg nohup sleep date cal time
ssh scp sftp rsync ping traceroute dig host nslookup getent curl wget nc
mount umount sudo su apt apt-get dpkg systemctl service journalctl
vi vim nano less more tar gzip gunzip zip unzip bzip2 xz
bash sh source history id whoami who w uname hostname uptime free
smbclient smbtree mkfifo test tput stty tty yes seq basename dirname
""".split())

UNIX_PROMPT = re.compile(r"^\s*([$%])(?: (.*))?$")
# A prompt word never ends with ':' so grep output 'path:# text' is not a prompt.
DECORATED_PROMPT = re.compile(r"^\s*\S*[@~:/]\S*(?<!:)\s*[$#%]\s+(\S.*)$")
ROOT_PROMPT = re.compile(r"^\s*#\s+(\S.*)$")
WIN_PROMPT = re.compile(r"^\s*(?:[A-Za-z]:\\[^>\s]*>|PS [^>]*>|PS>)\s*(.*)$")
FENCE = re.compile(r"^\s*```")
IMAGE = re.compile(r"!\[[^\]]*\]\([^)]+\)")
MARKERS = [
    ("try", re.compile(r"\*\*Try it:?\*\*|(?:^|\s)Try it:")),
    ("check", re.compile(r"(?:^|[.!?)]\s+|\*\*)Check:")),
    ("variation", re.compile(r"\b(?:Variation|Variations|Vary):")),
]
EVIDENCE = {
    "windows": re.compile(r"windows|cmd\.exe|\bcmd\b|powershell|[A-Za-z]:\\|\.exe\b", re.I),
    "cmd": re.compile(r"windows|cmd\.exe|\bcmd\b|[A-Za-z]:\\|\.exe\b", re.I),
    "powershell": re.compile(r"powershell|\bPS\b", re.I),
    "bsd": re.compile(r"bsd", re.I),
    "macos": re.compile(r"macos|mac os|darwin|\bmac\b", re.I),
}


class Unavailable(Exception):
    """The check cannot run (exit status 2)."""


# --------------------------------------------------------------- sources

def norm(text):
    return re.sub(r"\s+", " ", text.strip())


def first_word(cmd):
    cmd = cmd.strip()
    while True:
        m = re.match(r"^[A-Za-z_][A-Za-z0-9_]*=\S*\s+(.*)$", cmd)
        if not m:
            break
        cmd = m.group(1)
    m = re.match(r"^(\S+)", cmd)
    return os.path.basename(m.group(1)) if m else ""


def enumerate_candidates(text):
    """Return the candidate locators of one chapter, in source order.

    Each candidate is a dict: line, end, tag, text, platform, looks_command.
    The tags are fence (every fenced block), cmd (every prompted command
    line, with its continuation lines), try, check, variation (inline
    markers outside fences) and image. The prose tag is never enumerated:
    the audit author adds it for an action that only prose names.
    """
    lines = text.split("\n")
    cands = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if FENCE.match(line):
            start = i
            j = i + 1
            while j < n and not FENCE.match(lines[j]):
                j += 1
            end = min(j, n - 1)
            body = lines[start + 1:j]
            first = next((b.strip() for b in body if b.strip()), "")
            toks = first.split()
            looks = bool(
                len(toks) > 1 and first_word(first) in KNOWN_COMMANDS
                and not UNIX_PROMPT.match(first) and not WIN_PROMPT.match(first)
                and not first.startswith("#"))
            cands.append({"line": start + 1, "end": end + 1, "tag": "fence",
                          "text": first, "platform": "", "looks_command": looks})
            k = 0
            while k < len(body):
                b = body[k]
                cmd, platform = None, ""
                m = UNIX_PROMPT.match(b)
                w = WIN_PROMPT.match(b)
                r = ROOT_PROMPT.match(b)
                d = DECORATED_PROMPT.match(b)
                if m:
                    cmd = m.group(2) or ""
                elif w:
                    cmd, platform = w.group(1), "windows"
                elif d:
                    cmd = d.group(1)
                elif r and first_word(r.group(1)) in KNOWN_COMMANDS:
                    cmd = r.group(1)
                if cmd is not None:
                    s = k
                    while cmd.endswith("\\") and k + 1 < len(body):
                        k += 1
                        cmd += "\n" + body[k]
                    cands.append({"line": start + 2 + s, "end": start + 2 + k,
                                  "tag": "cmd", "text": cmd, "platform": platform,
                                  "looks_command": False})
                k += 1
            i = j + 1
            continue
        for tag, rx in MARKERS:
            if rx.search(line):
                cands.append({"line": i + 1, "end": i + 1, "tag": tag,
                              "text": line.strip(), "platform": "",
                              "looks_command": False})
        if IMAGE.search(line):
            cands.append({"line": i + 1, "end": i + 1, "tag": "image",
                          "text": line.strip(), "platform": "",
                          "looks_command": False})
        i += 1
    return cands


def anchor_line(lines, start, tag):
    """The source line a row's anchor must be found in (start is 1-based)."""
    if not 1 <= start <= len(lines):
        return None
    if tag != "fence":
        return lines[start - 1]
    for k in range(start, len(lines)):
        if FENCE.match(lines[k]):
            break
        if lines[k].strip():
            return lines[k]
    return lines[start - 1]


# --------------------------------------------------------------- catalog

def read_tsv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rdr = csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)
        rows = list(rdr)
    return rows


def load_shard(group, catalog_dir, errors):
    path = os.path.join(catalog_dir, group + ".tsv")
    if not os.path.isfile(path):
        raise Unavailable("catalog shard is missing: %s" % path)
    raw = read_tsv(path)
    if not raw or raw[0] != COLUMNS:
        errors.append("%s.tsv: header must be exactly: %s" % (group, "\t".join(COLUMNS)))
        return []
    rows = []
    for n, cells in enumerate(raw[1:], 2):
        if not cells or all(not c.strip() for c in cells):
            continue
        if len(cells) != len(COLUMNS):
            errors.append("%s.tsv:%d: %d columns, expected %d" % (group, n, len(cells), len(COLUMNS)))
            continue
        row = dict(zip(COLUMNS, [c.strip() for c in cells]))
        row["_line"] = n
        rows.append(row)
    return rows


def empty(value):
    return value.strip() in EMPTY


def parse_loc(value):
    m = LOC_RE.match(value)
    if not m:
        return None
    s = int(m.group("s"))
    e = int(m.group("e")) if m.group("e") else s
    return {"file": m.group("file"), "s": s, "e": e, "tag": m.group("tag")}


def read_chapters(group, book_dir, groups):
    texts = {}
    for stem in groups[group]:
        path = os.path.join(book_dir, stem + ".md")
        if not os.path.isfile(path):
            raise Unavailable("chapter source is missing: %s" % path)
        with open(path, encoding="utf-8") as fh:
            texts[stem + ".md"] = fh.read()
    return texts


def legacy_ids(inventory_path):
    if not os.path.isfile(inventory_path):
        raise Unavailable("legacy inventory is missing: %s" % inventory_path)
    out = {}
    with open(inventory_path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            out[r["id"]] = r
    return out


def cand_key(c, f):
    return (f, c["line"], c["tag"])


def validate_rows(group, rows, texts, groups, legacy, errors):
    """Check each row alone and against the current chapter text.

    Returns the list of rows with parsed locators under keys cur and base.
    """
    stems = groups[group]
    files = {s + ".md" for s in stems}
    cands = {f: enumerate_candidates(t) for f, t in texts.items()}
    cand_by_key = {}
    for f, lst in cands.items():
        for c in lst:
            cand_by_key[cand_key(c, f)] = c
    seen_ids = {}
    seen_loc = {}
    for row in rows:
        rid = row["id"]
        where = "%s.tsv:%d %s" % (group, row["_line"], rid)
        kind = row["kind"]
        if rid in seen_ids:
            errors.append("%s: duplicate id (first at line %d)" % (where, seen_ids[rid]))
        seen_ids[rid] = row["_line"]
        if kind not in KINDS:
            errors.append("%s: unknown kind %r" % (where, kind))
            continue
        cur = None if row["cur_loc"] == "-" else parse_loc(row["cur_loc"])
        base = None if row["base_loc"] in ("new", "-") else parse_loc(row["base_loc"])
        row["cur"], row["base"] = cur, base
        if row["cur_loc"] != "-" and cur is None:
            errors.append("%s: bad cur_loc %r (use FILE.md:S[-E]#TAG)" % (where, row["cur_loc"]))
            continue
        if row["base_loc"] not in ("new", "-") and base is None:
            errors.append("%s: bad base_loc %r (use FILE.md:S[-E]#TAG or new)" % (where, row["base_loc"]))
            continue
        if kind == "removed":
            if cur is not None or base is None:
                errors.append("%s: a removed row needs cur_loc '-' and a base_loc" % where)
            if empty(row["reason"]):
                errors.append("%s: a removed row needs a reason" % where)
        elif cur is None:
            errors.append("%s: cur_loc '-' is only for kind removed" % where)
            continue
        loc = cur or base
        stem = loc["file"][:-3] if loc else ""
        if loc is None:
            continue
        if not re.match(r"^C-%s-\d{3,}$" % re.escape(stem), rid):
            errors.append("%s: id must look like C-%s-NNN" % (where, stem))
        for part in (cur, base):
            if part and part["file"] not in files:
                errors.append("%s: %s is not a source of group %s" % (where, part["file"], group))
            if part and (part["tag"] not in TAGS or part["e"] < part["s"]):
                errors.append("%s: bad tag or range in locator" % where)
        if empty(row["anchor"]):
            errors.append("%s: anchor is empty" % where)
        if cur is not None and cur["file"] in texts:
            lines = texts[cur["file"]].split("\n")
            if cur["e"] > len(lines):
                errors.append("%s: stale locator: %s has %d lines" % (where, cur["file"], len(lines)))
            else:
                src = anchor_line(lines, cur["s"], cur["tag"])
                if src is None or norm(row["anchor"]) not in norm(src):
                    errors.append("%s: stale locator: anchor %r not found at %s:%d"
                                  % (where, row["anchor"], cur["file"], cur["s"]))
            if cur["tag"] != "prose":
                if cand_key({"line": cur["s"], "tag": cur["tag"]}, cur["file"]) not in cand_by_key:
                    errors.append("%s: no %s candidate at %s:%d" % (where, cur["tag"], cur["file"], cur["s"]))
                key = (cur["file"], cur["s"], cur["tag"])
            else:
                key = (cur["file"], cur["s"], "prose", norm(row["anchor"]))
            if key in seen_loc:
                errors.append("%s: duplicate locator, already row %s" % (where, seen_loc[key]))
            seen_loc[key] = rid
        # legacy link
        if not empty(row["legacy"]):
            for lid in row["legacy"].replace(",", " ").split():
                if lid not in legacy:
                    errors.append("%s: legacy id %s is not in the legacy inventory" % (where, lid))
                elif loc and legacy[lid]["source"] != loc["file"]:
                    errors.append("%s: legacy id %s belongs to %s" % (where, lid, legacy[lid]["source"]))
        check_fields(where, row, errors)
        if cur is not None and cur["file"] in texts:
            check_disposition(where, row, cur, cands[cur["file"]], texts[cur["file"]], errors)
    return rows


def check_fields(where, row, errors):
    kind = row["kind"]
    status = row["expected_status"]
    if kind in BOUND:
        for col in ("action", "start_state", "tools", "expected_status", "observable"):
            if empty(row[col]):
                errors.append("%s: kind %s needs %s" % (where, kind, col))
        if not empty(status) and not STATUS_RE.match(status):
            errors.append("%s: expected_status %r must be 0, 1-255, nonzero or n/a" % (where, status))
        if kind == "error":
            if status in ("0", "n/a"):
                errors.append("%s: an error row needs a failing expected_status" % where)
        elif status not in ("0", "n/a", ""):
            errors.append("%s: only an error row may expect a failing status" % where)
        if not empty(row["reason"]) and not row["reason"].startswith("adapted:"):
            errors.append("%s: a bound row's reason must start with 'adapted:'" % where)
    else:
        if empty(row["reason"]):
            errors.append("%s: kind %s needs a reason" % (where, kind))
    if kind == "blocked":
        if not row["reason"].startswith("blocked:") or "decision" not in row["reason"]:
            errors.append("%s: a blocked row's reason must start 'blocked:' and name the decision" % where)
    if kind == "platform-excluded":
        if row["tools"] not in PLATFORMS:
            errors.append("%s: platform-excluded needs the platform in tools (%s)"
                          % (where, "|".join(sorted(PLATFORMS))))
    if not empty(row["binding"]) and not BINDING_RE.match(row["binding"]):
        errors.append("%s: binding %r must look like GROUP/NAME or legacy:GROUP/NAME" % (where, row["binding"]))
    if row["binding"] and kind not in BOUND and not empty(row["binding"]):
        errors.append("%s: only a bound kind may carry a binding" % where)


def check_disposition(where, row, cur, cands, text, errors):
    """Reject an exclusion that hides a Linux action."""
    kind = row["kind"]
    if kind not in PLAIN and kind not in ("platform-excluded", "host-bootstrap"):
        return
    end = cur["e"]
    for c in cands:
        if c["line"] == cur["s"] and c["tag"] == cur["tag"]:
            end = max(end, c["end"])
    inside = [c for c in cands if cur["s"] <= c["line"] <= end]
    lines = text.split("\n")
    scope = "\n".join(lines[max(0, cur["s"] - 7):end])
    for c in inside:
        if c["tag"] == "cmd":
            word = first_word(c["text"])
            if kind in PLAIN:
                errors.append("%s: excludes the command at line %d (%r); give it an executable kind"
                              % (where, c["line"], word))
            elif kind == "host-bootstrap":
                if not (word.startswith("docker") or word.endswith("docker.sh")):
                    errors.append("%s: host-bootstrap hides the Linux command %r at line %d"
                                  % (where, word, c["line"]))
            else:
                plat = row["tools"]
                if c["platform"] == "windows":
                    if plat not in ("windows", "cmd", "powershell"):
                        errors.append("%s: line %d is a Windows prompt but platform is %s" % (where, c["line"], plat))
                elif plat not in ("bsd", "macos") or not EVIDENCE[plat].search(scope):
                    errors.append("%s: platform-excluded hides the Linux command %r at line %d"
                                  % (where, word, c["line"]))
        elif c["tag"] in ("try", "check", "variation"):
            if kind in PLAIN or kind == "host-bootstrap":
                errors.append("%s: excludes the %s marker at line %d; give it an executable kind"
                              % (where, c["tag"], c["line"]))
            elif row["tools"] in EVIDENCE and not EVIDENCE[row["tools"]].search(scope):
                errors.append("%s: no %s evidence near the %s marker at line %d"
                              % (where, row["tools"], c["tag"], c["line"]))
        elif c["tag"] == "fence" and c["looks_command"] and kind in ("output", "artwork", "glossary", "narrative", "syntax"):
            errors.append("%s: the block at line %d starts with a command with operands (%r)"
                          % (where, c["line"], c["text"][:40]))
    if kind == "platform-excluded" and row["tools"] in EVIDENCE:
        if not EVIDENCE[row["tools"]].search(scope):
            errors.append("%s: no %s evidence in or just before lines %d-%d"
                          % (where, row["tools"], cur["s"], end))


def check_coverage(group, rows, texts, groups, errors, baseline=None):
    """Every candidate of the current text, and of the baseline, has a row."""
    cur_keys, cur_spans = set(), {}
    base_keys = set()
    for row in rows:
        c = row.get("cur")
        if c:
            cur_keys.add((c["file"], c["s"], c["tag"]))
            cur_spans.setdefault(c["file"], []).append((c["s"], c["e"]))
        b = row.get("base")
        if b:
            base_keys.add((b["file"], b["s"], b["tag"]))
    for f, text in texts.items():
        for c in enumerate_candidates(text):
            key = (f, c["line"], c["tag"])
            if key in cur_keys:
                continue
            if c["tag"] == "fence" and any(
                    c["line"] <= s <= c["end"] for s, _ in cur_spans.get(f, [])):
                continue
            errors.append("missing row for %s at %s:%d (%s)" % (c["tag"], f, c["line"], c["text"][:50]))
    if baseline is not None:
        for f, text in baseline.items():
            for c in enumerate_candidates(text):
                key = (f, c["line"], c["tag"])
                if key in base_keys:
                    continue
                if c["tag"] == "fence" and any(
                        k[0] == f and c["line"] <= k[1] <= c["end"] and k[2] != "fence"
                        for k in base_keys):
                    continue
                errors.append("baseline %s:%d (%s) has no row; add one with its base_loc or a removed row"
                              % (f, c["line"], c["tag"]))
        for row in rows:
            b = row.get("base")
            if b and b["file"] in baseline:
                lines = baseline[b["file"]].split("\n")
                src = anchor_line(lines, b["s"], b["tag"])
                if src is None or norm(row["anchor"]) not in norm(src):
                    errors.append("%s.tsv:%d %s: stale base_loc: anchor %r not found at baseline %s:%d"
                                  % (group, row["_line"], row["id"], row["anchor"], b["file"], b["s"]))


def check_legacy_links(rows, legacy, groups, group, errors):
    files = {s + ".md" for s in groups[group]}
    linked = set()
    for row in rows:
        linked.update(row["legacy"].replace(",", " ").split())
    for lid, r in legacy.items():
        if r["source"] in files and lid not in linked:
            errors.append("legacy entry %s (%s line %s) is linked by no row" % (lid, r["source"], r["line"]))


# ----------------------------------------------------------------- audit

def baseline_reader(ref, baseline_dir):
    def read(name):
        if baseline_dir:
            path = os.path.join(baseline_dir, name)
            if not os.path.isfile(path):
                raise Unavailable("baseline file is missing: %s" % path)
            with open(path, encoding="utf-8") as fh:
                return fh.read()
        try:
            out = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (ref, name)],
                                 capture_output=True, text=True, check=True)
        except (subprocess.CalledProcessError, OSError) as exc:
            raise Unavailable("cannot read %s:%s from Git (%s); audit needs the full history"
                              % (ref, name, str(exc).strip()[:80]))
        return out.stdout
    return read


def audit_group(group, catalog_dir, book_dir, inventory, reader, groups=GROUPS):
    errors = []
    rows = load_shard(group, catalog_dir, errors)
    texts = read_chapters(group, book_dir, groups)
    legacy = legacy_ids(inventory)
    baseline = {}
    for stem in groups[group]:
        try:
            baseline[stem + ".md"] = reader(stem + ".md")
        except Unavailable:
            if stem + ".md" in baseline_new(rows):
                continue
            raise
    validate_rows(group, rows, texts, groups, legacy, errors)
    check_coverage(group, rows, texts, groups, errors, baseline)
    check_legacy_links(rows, legacy, groups, group, errors)
    return rows, errors


def baseline_new(rows):
    """Files whose rows are all new (a chapter added after the baseline)."""
    files = {}
    for r in rows:
        loc = parse_loc(r["cur_loc"]) if r["cur_loc"] != "-" else None
        if loc:
            files.setdefault(loc["file"], []).append(r["base_loc"] == "new")
    return {f for f, flags in files.items() if flags and all(flags)}


# --------------------------------------------------------------- results

def read_report(path):
    if not os.path.isfile(path):
        raise Unavailable("report is missing: %s" % path)
    try:
        raw = read_tsv(path)
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        raise Unavailable("report is unreadable: %s" % exc)
    raw = [r for r in raw if r and not (len(r) == 1 and not r[0].strip()) and not r[0].startswith("#")]
    if not raw:
        raise Unavailable("report is empty: %s" % path)
    header = [h.strip() for h in raw[0]]
    missing = [c for c in REPORT_COLUMNS if c not in header]
    if missing:
        raise Unavailable("report header lacks: %s" % ", ".join(missing))
    out = []
    for n, cells in enumerate(raw[1:], 2):
        if len(cells) != len(header):
            out.append({"_line": n, "_bad": "%d cells, expected %d" % (len(cells), len(header))})
            continue
        d = dict(zip(header, [c.strip() for c in cells]))
        d["_line"] = n
        out.append(d)
    return out


def related(command, action, source_cmd):
    tokens = [t for t in re.split(r"[\s|;&()`$<>]+", action) if t]
    if not tokens and action.strip():
        # A key-only action such as the vi key $ has no word to compare.
        # The report command must then hold the exact action as a token.
        act = action.strip()
        cmd = command.strip()
        return cmd.startswith(act) or act in cmd.split()
    word = first_word(command)
    if not word:
        return False
    tokens = {os.path.basename(t) for t in re.split(r"[\s|;&()`$<>]+", action) if t}
    if source_cmd:
        tokens.add(first_word(source_cmd))
    return word in tokens


def check_results(group, rows, report, texts, groups, errors):
    by_id = {}
    for r in rows:
        by_id.setdefault(r["id"], r)
    stems = {s for s in groups[group]}
    seen = {}
    scen = {}
    report_by_id = {}
    for rep in report:
        where = "report:%d" % rep["_line"]
        if "_bad" in rep:
            errors.append("%s: %s" % (where, rep["_bad"]))
            continue
        rid = rep["row"]
        if rid not in by_id:
            m = re.match(r"^C-(.+)-\d{3,}$", rid)
            others = {s for g in groups.values() for s in g} - stems
            if m and m.group(1) in others:
                continue  # a row of another group
            errors.append("%s: unknown row %r (no such row in the %s shard)" % (where, rid, group))
            continue
        if rid in seen:
            errors.append("%s: duplicate result for %s (first at line %d)" % (where, rid, seen[rid]))
        seen[rid] = rep["_line"]
        report_by_id.setdefault(rid, rep)
    ordered = [r for r in rows if r["kind"] in BOUND | {"blocked"}]
    for row in ordered:
        rid = row["id"]
        if row["kind"] == "blocked":
            errors.append("%s: BLOCKED, owner decision needed (%s)" % (rid, row["reason"][:80]))
            continue
        rep = report_by_id.get(rid)
        if rep is None:
            errors.append("%s: missing result" % rid)
            continue
        where = "%s (report:%d)" % (rid, rep["_line"])
        if rep["status"] != "pass":
            errors.append("%s: status %r, expected pass" % (where, rep["status"]))
            continue
        if not rep["assertions"].isdigit() or int(rep["assertions"]) < 1:
            errors.append("%s: passed with %r assertions; a pass needs at least 1" % (where, rep["assertions"]))
        if rep["expected_status"] != row["expected_status"]:
            errors.append("%s: report expects status %r but the catalog says %r"
                          % (where, rep["expected_status"], row["expected_status"]))
        obs = rep["observed_status"]
        exp = row["expected_status"]
        if exp == "n/a":
            pass
        elif not obs.isdigit() or int(obs) > 255:
            errors.append("%s: observed_status %r is not an exit status" % (where, obs))
        elif exp == "nonzero":
            if int(obs) == 0:
                errors.append("%s: the command succeeded but the row is an intended error" % where)
        elif int(obs) != int(exp):
            errors.append("%s: observed status %s, expected %s" % (where, obs, exp))
        if row["kind"] == "error" and not rep["diagnostic"].strip():
            errors.append("%s: an error row needs the observed diagnostic" % where)
        src_cmd = ""
        cur = row.get("cur")
        if cur and cur["tag"] == "cmd" and cur["file"] in texts:
            cl = [c for c in enumerate_candidates(texts[cur["file"]])
                  if c["line"] == cur["s"] and c["tag"] == "cmd"]
            src_cmd = cl[0]["text"] if cl else ""
        if not related(rep["command"], row["action"], src_cmd):
            errors.append("%s: command %r is unrelated to the row's action %r"
                          % (where, rep["command"], row["action"]))
        if not empty(row["binding"]) and rep["scenario"] != row["binding"]:
            errors.append("%s: scenario %r differs from the catalog binding %r"
                          % (where, rep["scenario"], row["binding"]))
        if empty(rep["scenario"]):
            errors.append("%s: scenario is empty" % where)
        elif not rep["seq"].isdigit():
            errors.append("%s: seq %r is not a number" % (where, rep["seq"]))
        else:
            scen.setdefault(rep["scenario"], []).append((int(rep["seq"]), rid))
    for name, items in scen.items():
        seqs = [s for s, _ in items]
        if len(set(seqs)) != len(seqs):
            errors.append("scenario %s: repeated seq numbers" % name)
        elif seqs != sorted(seqs):
            errors.append("scenario %s: rows ran out of catalog order" % name)


def results_group(group, catalog_dir, book_dir, inventory, report, groups=GROUPS):
    errors = []
    rows = load_shard(group, catalog_dir, errors)
    texts = read_chapters(group, book_dir, groups)
    legacy = legacy_ids(inventory)
    validate_rows(group, rows, texts, groups, legacy, errors)
    check_coverage(group, rows, texts, groups, errors)
    check_results(group, rows, report, texts, groups, errors)
    return rows, errors


# ------------------------------------------------------------------- CLI

def parse_args(argv):
    opts = {"catalog-dir": DEFAULT_CATALOG, "book-dir": ROOT,
            "inventory": DEFAULT_INVENTORY, "baseline-ref": BASELINE,
            "baseline-dir": ""}
    pos = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a.startswith("--") and a[2:] in opts:
            if i + 1 >= len(argv):
                raise Unavailable("%s needs a value" % a)
            opts[a[2:]] = argv[i + 1]
            i += 2
        else:
            pos.append(a)
            i += 1
    return opts, pos


def selected(name, groups):
    if name == "all":
        return list(groups)
    if name not in groups:
        raise Unavailable("unknown group %r (use one of: %s, all)" % (name, ", ".join(groups)))
    return [name]


def run(argv, groups=GROUPS):
    opts, pos = parse_args(argv)
    if not pos or pos[0] not in ("audit", "results", "candidates"):
        raise Unavailable("usage: check.py audit GROUP|all | results GROUP|all REPORT | candidates GROUP")
    cmd = pos[0]
    if cmd == "candidates":
        if len(pos) != 2:
            raise Unavailable("usage: check.py candidates GROUP")
        for g in selected(pos[1], groups):
            texts = read_chapters(g, opts["book-dir"], groups)
            for f, t in texts.items():
                lines = t.split("\n")
                for c in enumerate_candidates(t):
                    src = anchor_line(lines, c["line"], c["tag"]) or ""
                    rng = "%d-%d" % (c["line"], c["end"]) if c["end"] != c["line"] else str(c["line"])
                    print("%s:%s#%s\t%s" % (f, rng, c["tag"], norm(src)[:70]))
        return 0
    if cmd == "audit" and len(pos) != 2 or cmd == "results" and len(pos) != 3:
        raise Unavailable("wrong number of arguments for %s" % cmd)
    names = selected(pos[1], groups)
    if pos[1] == "all":
        missing = [g for g in names if not os.path.isfile(os.path.join(opts["catalog-dir"], g + ".tsv"))]
        if missing:
            raise Unavailable("audit all needs all %d shards; missing: %s" % (len(names), ", ".join(missing)))
    report = read_report(pos[2]) if cmd == "results" else None
    reader = baseline_reader(opts["baseline-ref"], opts["baseline-dir"])
    total_rows, problems = 0, 0
    for g in names:
        if cmd == "audit":
            rows, errors = audit_group(g, opts["catalog-dir"], opts["book-dir"],
                                       opts["inventory"], reader, groups)
        else:
            rows, errors = results_group(g, opts["catalog-dir"], opts["book-dir"],
                                         opts["inventory"], report, groups)
        total_rows += len(rows)
        for e in errors[:80]:
            print("FAIL [%s] %s" % (g, e))
        if len(errors) > 80:
            print("FAIL [%s] ... %d more" % (g, len(errors) - 80))
        problems += len(errors)
        kinds = {}
        for r in rows:
            kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
        print("%s %s: %d rows (%s), %d problem(s)" % (
            cmd, g, len(rows), ", ".join("%s %d" % kv for kv in sorted(kinds.items())), len(errors)))
        if cmd == "audit":
            blocked = [r["id"] for r in rows if r["kind"] == "blocked"]
            if blocked:
                print("NOTE [%s] %d blocked row(s) await an owner decision: %s"
                      % (g, len(blocked), " ".join(blocked)))
    if problems:
        print("%d problem(s)" % problems)
        return 1
    print("%s ok: %s, %d rows" % (cmd, pos[1], total_rows))
    return 0


def main(argv):
    try:
        return run(argv)
    except Unavailable as exc:
        print("CANNOT RUN: %s" % exc)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
