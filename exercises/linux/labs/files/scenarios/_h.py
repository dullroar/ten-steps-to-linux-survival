"""Helpers shared by the scenario files. Run me when: a scenario needs a common pattern."""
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
