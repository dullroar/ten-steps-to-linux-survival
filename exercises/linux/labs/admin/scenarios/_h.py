"""Helpers shared by the scenario files. Run me when: a scenario needs a common pattern."""
import re

# The reader's own shell as a prefix: empty capability sets and no_new_privs. Run it with sudo
# (the root exercise environment) to prove that a denial is the learner's own.
STRICT = ("setpriv --reuid=learner --regid=learner --init-groups --bounding-set=-all "
          "--inh-caps=-all --no-new-privs --")


def ls_long(mode, name, owner="learner", group="learner"):
    """Regex for one `ls -l` line of NAME."""
    return r"^%s +1 %s %s +\d+ [A-Z][a-z]{2} +\d{1,2} +[\d:]+ %s$" % (re.escape(mode), owner, group, re.escape(name))
