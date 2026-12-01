#!/usr/bin/env python3
"""Run the exercise cases of a group in an isolated shell and check results.

Run me when: you add or change a case, a chapter example, or a fixture.

Usage:
    verify.py GROUP...        check the named groups
    verify.py --all           check every group in the cases directory
    --cases-dir DIR           cases root (default: exercises/linux/cases)
    --book-dir DIR            folder with the chapter files (default: book root)
    --inventory FILE          inventory.tsv (default: exercises/linux/inventory.tsv)
    --keep                    keep the temporary directories

A group is a folder cases/<group>/ that holds files named NAME.case. The
format is described in exercises/linux/README.md. Each case runs in a new
temporary directory with a temporary HOME, LC_ALL=C and a time limit.
A missing group, a group with no case, an output mismatch and an unexpected
exit status all fail. The exit status of verify.py is 0 only if every case
passes. Python standard library only.
"""
import argparse
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.abspath(os.path.join(HERE, "..", ".."))
DEFAULT_TIMEOUT = 20
MAX_TIMEOUT = 120

# Words that need privilege or change the host. A case that uses one fails.
FORBIDDEN = re.compile(
    r"(?<![\w./-])(sudo|su|doas|apt|apt-get|dpkg|mount|umount|chroot|"
    r"systemctl|service|shutdown|reboot|halt|passwd|useradd|userdel|"
    r"chown|visudo)(?![\w./-])"
)
SECTIONS = {
    "script", "source", "pick", "replace", "fixture", "needs", "keys",
    "exit", "stdout", "stdout-contains", "stdout-not-contains",
    "stderr-contains", "file", "file-contains", "timeout", "no-errexit",
    "inventory", "note",
}
KEYS = {"Esc": "\x1b", "CR": "\n", "Tab": "\t", "BS": "\x7f", "Space": " "}


class CaseError(Exception):
    """A case file is wrong, or its result is wrong."""


# ---------------------------------------------------------------- parsing

def parse_case(path):
    """Return a dict: name, sections (list of (name, arg, body lines))."""
    sections = []
    cur = None
    with open(path, encoding="utf-8") as fh:
        for n, raw in enumerate(fh.read().split("\n"), 1):
            m = re.match(r"^@([a-z-]+)(?:[ \t]+(.*))?$", raw)
            if m:
                if m.group(1) not in SECTIONS:
                    raise CaseError("%s:%d: unknown section @%s" % (path, n, m.group(1)))
                cur = [m.group(1), (m.group(2) or "").strip(), []]
                sections.append(cur)
            elif cur is not None:
                cur[2].append(raw)
            elif raw.strip() and not raw.startswith("#"):
                raise CaseError("%s:%d: text before the first @section" % (path, n))
    for s in sections:
        while s[2] and s[2][-1] == "":  # drop trailing blank lines
            s[2].pop()
    return sections


def get(sections, name):
    return [s for s in sections if s[0] == name]


def one(sections, name):
    found = get(sections, name)
    if len(found) > 1:
        raise CaseError("section @%s appears more than once" % name)
    return found[0] if found else None


def body(section):
    return "\n".join(section[2])


# ---------------------------------------------------------- chapter source

def fenced_blocks(text):
    """Return a list of (open line number, [lines]) for each fenced block."""
    blocks = []
    inside = False
    for num, line in enumerate(text.split("\n"), 1):
        if re.match(r"^\s*```", line):
            if inside:
                blocks.append((start, buf))
                inside = False
            else:
                inside, start, buf = True, num, []
        elif inside:
            buf.append(line)
    return blocks


def chapter_commands(book_dir, ref):
    """Read the learner commands from the chapter block named by REF.

    REF is an inventory ID (Step01-b02: the second fenced block of
    Step01.md) or FILE:LINE (the block that holds or follows that line).
    Only lines that start with "$ " are commands; the rest is output.
    """
    m = re.match(r"^(.+)-b(\d+)$", ref)
    if m:
        name, index = m.group(1) + ".md", int(m.group(2))
    else:
        m = re.match(r"^(.+\.md):(\d+)$", ref)
        if not m:
            raise CaseError("@source %r: use an ID like Step01-b02 or FILE.md:LINE" % ref)
        name, index = m.group(1), None
    path = os.path.join(book_dir, name)
    if not os.path.isfile(path):
        raise CaseError("@source %s: chapter file %s not found" % (ref, name))
    with open(path, encoding="utf-8") as fh:
        blocks = fenced_blocks(fh.read())
    if index is not None:
        if not 1 <= index <= len(blocks):
            raise CaseError("@source %s: %s has %d blocks" % (ref, name, len(blocks)))
        block = blocks[index - 1]
    else:
        line = int(m.group(2))
        block = None
        for start, buf in blocks:
            if start <= line <= start + len(buf) + 1 or start > line:
                block = (start, buf)
                break
        if block is None:
            raise CaseError("@source %s: no block at or after that line" % ref)
    commands = []
    lines = block[1]
    i = 0
    while i < len(lines):
        cm = re.match(r"^\s*\$ (.*)$", lines[i])
        i += 1
        if not cm:
            continue
        cmd = cm.group(1)
        while cmd.endswith("\\") and i < len(lines):
            cmd = cmd + "\n" + lines[i]
            i += 1
        commands.append(cmd)
    if not commands:
        raise CaseError("@source %s: the block has no '$ ' command line" % ref)
    return commands


# ------------------------------------------------------------------ running

def expand_keys(text):
    def one_key(m):
        key = m.group(1)
        if key in KEYS:
            return KEYS[key]
        if re.match(r"^C-[a-zA-Z]$", key):
            return chr(ord(key[2].upper()) - 64)
        return m.group(0)
    return re.sub(r"<([A-Za-z-]+)>", one_key, text)


def build_script(sections, book_dir):
    src = one(sections, "source")
    scr = one(sections, "script")
    if src and scr:
        raise CaseError("use @source or @script, not both")
    if not src and not scr:
        raise CaseError("case has no @source and no @script")
    if src:
        commands = chapter_commands(book_dir, src[1])
        pick = one(sections, "pick")
        if pick:
            chosen = []
            for tok in pick[1].replace(",", " ").split():
                if not tok.isdigit() or not 1 <= int(tok) <= len(commands):
                    raise CaseError("@pick %s: the block has %d commands" % (tok, len(commands)))
                chosen.append(commands[int(tok) - 1])
            commands = chosen
        text = "\n".join(commands)
    else:
        text = body(scr)
    for rep in get(sections, "replace"):
        old, sep, new = rep[1].partition(" => ")
        if not sep or not old:
            raise CaseError("@replace needs 'OLD => NEW'")
        if old not in text:
            raise CaseError("@replace: %r not found in the commands" % old)
        text = text.replace(old, new)
    bad = FORBIDDEN.search(text)
    if bad:
        raise CaseError("refused: the commands use %r (privileged or host operation)" % bad.group(1))
    if not one(sections, "no-errexit"):
        text = "set -e\n" + text
    return text + "\n"


def run_case(path, book_dir, inventory_ids, repo_root, keep):
    sections = parse_case(path)
    for sec in sections:
        if sec[0] == "inventory":
            for ident in sec[1].split():
                if inventory_ids is not None and ident not in inventory_ids:
                    raise CaseError("@inventory %s is not in inventory.tsv" % ident)
    if not get(sections, "inventory"):
        raise CaseError("case has no @inventory line")
    script = build_script(sections, book_dir)
    fixture = (one(sections, "fixture") or ["", "none"])[1] or "none"
    if fixture not in ("none", "practice"):
        raise CaseError("@fixture %s: use 'none' or 'practice'" % fixture)
    tsec = one(sections, "timeout")
    timeout = int(tsec[1]) if tsec and tsec[1].isdigit() else DEFAULT_TIMEOUT
    timeout = min(timeout, MAX_TIMEOUT)
    exp = one(sections, "exit")
    want_exit = int(exp[1]) if exp and exp[1].lstrip("-").isdigit() else 0

    tmp = tempfile.mkdtemp(prefix="verify-")
    try:
        home = os.path.join(tmp, "home")
        work = os.path.join(tmp, "work")
        os.makedirs(home)
        os.makedirs(work)
        if fixture == "practice":
            work = os.path.join(home, "practice")
            r = subprocess.run(
                ["bash", os.path.join(repo_root, "samples", "setup"), work],
                capture_output=True, text=True, env=clean_env(home))
            if r.returncode != 0:
                raise CaseError("fixture setup failed: " + r.stderr.strip())
        for need in get(sections, "needs"):
            for rel in need[1].split():
                if not os.path.exists(os.path.join(work, rel)):
                    raise CaseError("missing fixture: %s is not in the working directory" % rel)
        keys = one(sections, "keys")
        stdin_text = expand_keys(body(keys) + "\n") if keys else ""
        script_path = os.path.join(tmp, "case.sh")
        with open(script_path, "w", encoding="utf-8") as fh:
            fh.write(script)
        proc = subprocess.Popen(
            ["bash", "--noprofile", "--norc", script_path],
            cwd=work, env=clean_env(home), stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            start_new_session=True)
        try:
            out, err = proc.communicate(stdin_text, timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.communicate()
            raise CaseError("timed out after %d s" % timeout)
        finally:
            try:
                os.killpg(proc.pid, signal.SIGKILL)  # stray background jobs
            except (ProcessLookupError, PermissionError):
                pass
        check_results(sections, proc.returncode, want_exit, out, err, work)
    finally:
        if keep:
            print("  kept %s" % tmp)
        else:
            shutil.rmtree(tmp, ignore_errors=True)


def clean_env(home):
    return {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "HOME": home, "LC_ALL": "C", "LANG": "C", "TERM": "dumb",
        "TZ": "UTC", "USER": "learner", "LOGNAME": "learner",
        "PS1": "$ ", "TMPDIR": home,
    }


def check_results(sections, code, want_exit, out, err, work):
    problems = []
    if code != want_exit:
        problems.append("exit status %d, expected %d%s" % (
            code, want_exit, ("; stderr: " + err.strip()[:200]) if err.strip() else ""))
    exact = one(sections, "stdout")
    if exact is not None and out.rstrip("\n") != body(exact):
        problems.append("stdout differs\n    expected: %r\n    actual:   %r" % (body(exact), out.rstrip("\n")))
    for sec in get(sections, "stdout-contains"):
        for line in sec[2]:
            if line and line not in out:
                problems.append("stdout lacks %r" % line)
    for sec in get(sections, "stdout-not-contains"):
        for line in sec[2]:
            if line and line in out:
                problems.append("stdout has %r" % line)
    for sec in get(sections, "stderr-contains"):
        for line in sec[2]:
            if line and line not in err:
                problems.append("stderr lacks %r" % line)
    for sec in get(sections, "file") + get(sections, "file-contains"):
        rel = sec[1]
        target = os.path.realpath(os.path.join(work, rel))
        if not rel or not target.startswith(os.path.realpath(work) + os.sep):
            problems.append("@%s %r must name a file inside the working directory" % (sec[0], rel))
            continue
        if not os.path.isfile(target):
            problems.append("file %s was not created" % rel)
            continue
        with open(target, encoding="utf-8", errors="replace") as fh:
            actual = fh.read()
        if sec[0] == "file":
            if actual.rstrip("\n") != body(sec):
                problems.append("file %s differs\n    expected: %r\n    actual:   %r" % (
                    rel, body(sec), actual.rstrip("\n")))
        else:
            for line in sec[2]:
                if line and line not in actual:
                    problems.append("file %s lacks %r" % (rel, line))
    if problems:
        raise CaseError("; ".join(problems))


# --------------------------------------------------------------------- main

def load_inventory_ids(path):
    if not os.path.isfile(path):
        return None
    ids = set()
    with open(path, encoding="utf-8") as fh:
        next(fh, None)
        for line in fh:
            ids.add(line.split("\t", 1)[0])
    return ids


def verify_group(group, cases_dir, book_dir, inventory_ids, repo_root, keep):
    gdir = os.path.join(cases_dir, group)
    if not os.path.isdir(gdir):
        print("FAIL group %s: no such group (%s)" % (group, gdir))
        return False
    cases = sorted(f for f in os.listdir(gdir) if f.endswith(".case"))
    if not cases:
        print("FAIL group %s: zero cases executed" % group)
        return False
    ok = True
    for name in cases:
        label = "%s/%s" % (group, name[:-5])
        try:
            run_case(os.path.join(gdir, name), book_dir, inventory_ids, repo_root, keep)
            print("ok   %s" % label)
        except CaseError as exc:
            ok = False
            print("FAIL %s: %s" % (label, exc))
    return ok


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("groups", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--cases-dir", default=os.path.join(HERE, "cases"))
    ap.add_argument("--book-dir", default=BOOK)
    ap.add_argument("--inventory", default=os.path.join(HERE, "inventory.tsv"))
    ap.add_argument("--keep", action="store_true")
    args = ap.parse_args(argv)
    if args.all == bool(args.groups):
        ap.error("name one or more groups, or use --all (not both)")
    groups = args.groups
    if args.all:
        if not os.path.isdir(args.cases_dir):
            print("FAIL no cases directory: %s" % args.cases_dir)
            return 1
        groups = sorted(d for d in os.listdir(args.cases_dir)
                        if os.path.isdir(os.path.join(args.cases_dir, d)))
        if not groups:
            print("FAIL no groups found: zero cases executed")
            return 1
    ids = load_inventory_ids(args.inventory)
    results = [verify_group(g, args.cases_dir, args.book_dir, ids, BOOK, args.keep)
               for g in groups]
    print("%d of %d groups passed" % (sum(results), len(results)))
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
