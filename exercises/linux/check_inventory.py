#!/usr/bin/env python3
"""Check that every worked example in the book has an inventory entry.

Run me when: the inventory changes, or a chapter or slide source changes.

The checker reads the sources from the baseline commit, finds every fenced
block and every image reference, and compares them with inventory.tsv.
Use --dump to print the enumerated blocks. Use --self-test to prove that
the checker rejects an inventory with a missing entry.
"""
import csv
import os
import re
import shutil
import subprocess
import sys
import tempfile

BASELINE = "8fa3620"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TSV = os.path.join(HERE, "inventory.tsv")

SOURCES = (
    ["Step-1.md", "Step00.md"]
    + ["Step%02d.md" % n for n in range(1, 11)]
    + ["Appendices.md"]
    + ["Slides-1.md", "Slides00.md"]
    + ["Slides%02d.md" % n for n in range(1, 11)]
)

KINDS = {
    "exercise",  # the reader practises it; mapped to an exercise
    "shared",  # covered by another entry's exercise (named in `exercise`)
    "narrative",  # shows prose, a quotation or a table, not a command
    "reference",  # lists syntax or options for lookup
    "artwork",  # teaching image or badge
    "slide-duplicate",  # repeats a chapter example
    "intentional-failure",  # shows an error on purpose; exercise checks the error
}
COLUMNS = [
    "id", "source", "line", "heading", "kind", "purpose", "fixture",
    "observable", "owner", "exercise", "reason", "defect",
]
OWNERS = {
    "Step-1": "04-intro", "Step00": "04-intro", "Step01": "05-shell",
    "Step02": "06-files", "Step03": "07-find", "Step04": "08-grep",
    "Step05": "09-pipes", "Step06": "10-vi", "Step07": "11-network",
    "Step08": "12-process", "Step09": "13-help", "Step10": "14-scripts",
    "Appendices": "15-appendix",
    "Slides-1": "04-intro", "Slides00": "04-intro", "Slides01": "05-shell",
    "Slides02": "06-files", "Slides03": "07-find", "Slides04": "08-grep",
    "Slides05": "09-pipes", "Slides06": "10-vi", "Slides07": "11-network",
    "Slides08": "12-process", "Slides09": "13-help", "Slides10": "14-scripts",
}


def baseline_text(name):
    out = subprocess.run(
        ["git", "-C", ROOT, "show", "%s:%s" % (BASELINE, name)],
        capture_output=True, text=True, check=True,
    )
    return out.stdout


def enumerate_blocks(name):
    """Return a list of (id, line, heading, kind-of-block, first line)."""
    stem = name[:-3]
    lines = baseline_text(name).split("\n")
    heading = ""
    in_block = False
    start = 0
    buf = []
    found = []
    nb = ni = 0
    for num, line in enumerate(lines, 1):
        if in_block:
            if re.match(r"^\s*```", line):
                in_block = False
                nb += 1
                found.append(("%s-b%02d" % (stem, nb), start, heading,
                              "block", buf[0] if buf else "", len(buf)))
            else:
                buf.append(line)
            continue
        if re.match(r"^\s*```", line):
            in_block = True
            start = num
            buf = []
            continue
        m = re.match(r"^#+\s+(.*)", line)
        if m:
            heading = m.group(1).strip()
        for img in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)", line):
            ni += 1
            found.append(("%s-i%02d" % (stem, ni), num, heading, "image",
                          img.group(1), 0))
    return found


def all_blocks():
    out = {}
    for name in SOURCES:
        for item in enumerate_blocks(name):
            out[item[0]] = (name,) + item[1:]
    return out


def read_inventory(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def check(path, blocks=None, rows=None):
    errors = []
    if blocks is None:
        blocks = all_blocks()
    if rows is None:
        if not os.path.exists(path):
            return ["inventory file is missing: %s" % path]
        rows = read_inventory(path)
    seen = {}
    for n, row in enumerate(rows, 2):
        if None in row or any(v is None for v in row.values()):
            errors.append("line %d: expected %d columns (%s)" % (n, len(COLUMNS), row.get("id")))
            continue
        rid = (row.get("id") or "").strip()
        if not rid:
            errors.append("line %d: empty id" % n)
            continue
        if rid in seen:
            errors.append("line %d: duplicate id %s" % (n, rid))
        seen[rid] = row
        if rid not in blocks:
            errors.append("line %d: unknown source block %s" % (n, rid))
            continue
        src = blocks[rid]
        if row["source"] != src[0]:
            errors.append("%s: source %s, expected %s" % (rid, row["source"], src[0]))
        if row["line"] != str(src[1]):
            errors.append("%s: line %s, expected %s" % (rid, row["line"], src[1]))
        kind = row["kind"]
        if kind not in KINDS:
            errors.append("%s: unclassified kind %r" % (rid, kind))
            continue
        for col in ("purpose", "owner"):
            if not row[col].strip():
                errors.append("%s: empty %s" % (rid, col))
        if kind in ("exercise", "intentional-failure"):
            for col in ("fixture", "observable", "exercise"):
                if not row[col].strip():
                    errors.append("%s: kind %s needs %s" % (rid, kind, col))
        if row["owner"] != OWNERS[row["source"][:-3]]:
            errors.append("%s: owner %s, expected %s" % (rid, row["owner"], OWNERS[row["source"][:-3]]))
        if kind == "slide-duplicate" and row["exercise"].strip() not in ids_with_exercise(rows):
            errors.append("%s: slide duplicate names no defined exercise" % rid)
        if kind == "shared":
            target = row["exercise"].strip()
            if not target:
                errors.append("%s: shared entry names no exercise" % rid)
            elif target not in ids_with_exercise(rows):
                errors.append("%s: shared exercise %s is not defined" % (rid, target))
        if kind in ("narrative", "reference", "artwork", "slide-duplicate") and not row["reason"].strip():
            errors.append("%s: kind %s needs a reason" % (rid, kind))
    for rid in blocks:
        if rid not in seen:
            errors.append("missing entry for %s (%s line %s)" % (rid, blocks[rid][0], blocks[rid][1]))
    return errors


def ids_with_exercise(rows):
    return {r["exercise"].strip() for r in rows
            if r["kind"] in ("exercise", "intentional-failure") and r["exercise"].strip()}


def self_test(blocks=None, rows=None):
    """Drop one entry in a temporary copy and require a failure."""
    if rows is None:
        rows = read_inventory(TSV)
    if len(rows) < 2:
        return ["self-test needs at least two entries"]
    if blocks is None:
        blocks = all_blocks()
    tmpdir = tempfile.mkdtemp(prefix="inventory-test-")
    try:
        copy = os.path.join(tmpdir, "inventory.tsv")
        with open(copy, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
            w.writeheader()
            w.writerows(rows[1:])
        errs = check(copy, blocks)
        if not any(e.startswith("missing entry for %s" % rows[0]["id"]) for e in errs):
            return ["self-test: omitted entry %s was not detected" % rows[0]["id"]]
        with open(copy, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
            w.writeheader()
            w.writerows(rows + [rows[0]])
        errs = check(copy, blocks)
        if not any("duplicate id" in e for e in errs):
            return ["self-test: duplicate id was not detected"]
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
    return []


def main(argv):
    if "--dump" in argv:
        for rid, b in all_blocks().items():
            print("%s\t%s\t%s\t%s\t%s\t%d\t%s" % (rid, b[0], b[1], b[2][:40], b[3], b[5], b[4][:70]))
        return 0
    blocks = all_blocks()
    if os.path.exists(TSV):
        rows = read_inventory(TSV)
        errors = check(TSV, blocks, rows)
    else:
        rows = None
        errors = ["inventory file is missing: %s" % TSV]
    if not errors:
        errors = self_test(blocks, rows)
    if errors:
        for e in errors[:60]:
            print("FAIL:", e)
        print("%d problem(s)" % len(errors))
        return 1
    print("inventory ok: %d entries" % len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
