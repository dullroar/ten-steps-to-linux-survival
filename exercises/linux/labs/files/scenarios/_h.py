"""Helpers shared by the scenario files. Run me when: a scenario needs a common pattern."""
import os
import re

USER = "learner"
HOME = "/home/learner"
DATE = r"[A-Z][a-z]{2} +\d{1,2} +(?:\d\d:\d\d|\d{4})"


def ls_row(mode, name, links=r"\d+", owner=USER, group=USER, size=r"\d+", target=None):
    """Regex for one `ls -l` line. mode is a literal like -rw-r--r-- or a regex."""
    tail = re.escape(name) + ((" -> " + re.escape(target)) if target else "")
    return r"^%s +%s %s +%s +%s %s %s$" % (mode, links, owner, group, size, DATE, tail)


def has_line(r, pattern):
    return any(re.search(pattern, l) for l in r.lines)


def numbered(prefix, a, b):
    return ["%s%d" % (prefix, i) for i in range(a, b + 1)]


BOOK_FILE = os.path.join(os.environ.get("LAB_BOOK", "/book"), "Step02.md")
_PROMPT = re.compile(r"^(?:~\S*|/\S+|\S+@\S+:\S*) \$ ?(.*)$|^# (.*)$|^\$ (.*)$")


def printed(cmd, after=None, nth=1, book=BOOK_FILE):
    """The output lines the book prints under the prompt line that holds CMD.

    after: text of an earlier line; the search starts there. nth: which match.
    The output stops at the next prompt line or the end of the fence."""
    lines = open(book).read().split("\n")
    start = 0
    if after:
        start = next(i for i, l in enumerate(lines) if after in l)
    found = 0
    for i in range(start, len(lines)):
        m = _PROMPT.match(lines[i])
        if not m:
            continue
        text = next(g for g in m.groups() if g is not None)
        if text.rstrip() == cmd:
            found += 1
            if found == nth:
                out = []
                for l in lines[i + 1:]:
                    if l.startswith("```") or _PROMPT.match(l):
                        break
                    out.append(l.rstrip())
                return out
    raise LookupError("the book does not print %r" % cmd)
