"""Scenario table of the search lab. Run me when: runner.py imports it.

One scenario is an ordered list of rows. The runner resets ~/practice, applies the
scenario's lessons (prepare.sh), then runs the rows in this order in one learner session,
so the directory and the files carry over. Rows are listed in catalog order.

Row fields (all optional except the id):
  cmd     the command to run; default: the command read from the chapter at the row's
          locator (#cmd rows) or else the catalog `action`
  block   (FIRST_ID, LAST_ID): run the printed lines of a Try it fence as one list
  cwd     directory (below ~/practice) to be in before the command; default: carried
  pre     silent state positioning before the command (not part of the row)
  post    silent clean up after the checks
  lesson  a prepare.sh lesson to apply before the command
  st      expected exit status (default: the catalog's, or 0 for n/a)
  out     exact stdout;  set: stdout lines in any order;  has/hasnot: substrings;  re: regex
  err     exact stderr;  errset: lines in any order;  errre: regex (default: stderr must be empty)
  fn      function (out, err, rc) -> [(description, ok)] for variable output
  probes  [(shell command, exact stdout)] run after the command to prove the file or state change
  pwd     working directory (below ~/practice) afterwards
  diag    the diagnostic recorded for an intended error whose stderr is empty
"""
import re

from runner import R

INV = (
    "Combine brakes  400\n"
    "Combine motor   1500\n"
    "Combine tires   2500\n"
    "Tractor brakes  300\n"
    "Tractor motor   1000\n"
    "Tractor tires   2000\n"
    "Truck   brakes  200\n"
    "Truck   tires   400\n"
    "Truck   tires   400\n"
    "Truck   tires   400\n"
    "Truck   winch   100\n"
)
INV_LINES = INV.rstrip("\n").split("\n")
TRACTOR = INV_LINES[3:6]
TRUCK = INV_LINES[6:11]
STRING_LINE = 'This sequence of characters is called a "string".'
FOO = [".", "./a", "./b", "./c", "./d", "./d/e"]
CHK = ["checked logs/0004/new.dat", "checked logs/0005/new.dat"]
DATS = ["logs/0004/old.dat", "logs/0004/new.dat", "logs/0005/old.dat", "logs/0005/new.dat", "logs/0010/new.dat"]
OTS = "FileCheckers/otschecker:# pdfinfo, too. If pdfinfo thinks it is junk"
PDF = 'FileCheckers/pdfchecker:pdfinfo=`pdfinfo "$1"`'
OTS_DOT = "./" + OTS
PDF_DOT = "./" + PDF
DATA_TEXT = ["This is a", "This is b", "This is c", "This is e"]
CAT_ERRS = ["cat: .: Is a directory", "cat: ./d: Is a directory"]
ISO = r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+"
LS_DATE = r"[A-Z][a-z]{2} [ \d]\d (?:\d\d:\d\d|\s\d{4})"
PASSWD_FIRST = [
    "username: root\t\tuid:0", "username: daemon\t\tuid:1", "username: bin\t\tuid:2",
    "username: sys\t\tuid:3", "username: sync\t\tuid:4", "username: games\t\tuid:5",
    "username: man\t\tuid:6", "username: lp\t\tuid:7", "username: mail\t\tuid:8",
    "username: news\t\tuid:9", "username: uucp\t\tuid:10",
]


def L(*xs):
    """Lines to the exact text of stdout."""
    return "".join(x + "\n" for x in xs)


def printf_report(out, names):
    """Check the -printf "%p\\n%u\\n%TY-%Tm-%TdT%TT\\n\\n" report: four lines per file."""
    blocks = out.split("\n\n")
    parts = [b for b in blocks if b != ""]
    ok_tail = out.endswith("\n\n")
    got = []
    ok_shape = True
    for b in parts:
        f = b.split("\n")
        if len(f) != 3 or f[1] != "learner" or not re.fullmatch(ISO, f[2]):
            ok_shape = False
        got.append(f[0])
    return [
        ("-printf report ends with an empty line", ok_tail),
        ("-printf report: name, user learner and ISO time for each file", ok_shape),
        ("-printf report lists the files %s" % names, sorted(got) == sorted(names)),
        ("-printf report has four lines for each file", len(out.split("\n")) - 1 == 4 * len(names)),
    ]


# ------------------------------------------------------------------ PTY row (Step05-001)

def keys_cat(child, res):
    """Step05 row 1: `cat`, two typed lines, Ctrl-D, on a real PTY (the reader's bash -i)."""
    import subprocess
    child.expect(r"\$ ")
    child.sendline("cat")
    child.sendline("This shows reading from stdin")
    child.sendline("and writing to stdout.")
    child.sendcontrol("d")
    child.sendline("echo status=$?")
    child.expect(r"status=(\d+)\r\n")
    rc = int(child.match.group(1))
    screen = re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", child.before).replace("\r\n", "\n").replace("\r", "")
    shown = [l for l in screen.split("\n") if l.strip() and not l.startswith("cat") and l.strip() != "^D"]
    shown = [l for l in shown if "echo status" not in l]
    res.eq(shown, ["This shows reading from stdin", "This shows reading from stdin",
                   "and writing to stdout.", "and writing to stdout."],
           "screen: each typed line once typed and once echoed by cat")
    res.eq(rc, 0, "cat after Ctrl-D exits with status")
    child.sendline("exit")
    # the same two lines with a pipe in place of the terminal: stdout is exactly the two typed lines
    from runner import as_learner
    r = as_learner(["bash", "-c", "printf '%s\\n' 'This shows reading from stdin' 'and writing to stdout.' | cat"])
    res.eq(r.stdout, "This shows reading from stdin\nand writing to stdout.\n", "cat from a pipe, stdout")
    res.eq(r.stderr, "", "cat from a pipe, stderr")
    return rc


# ------------------------------------------------------------------ Step03

def ls_line_ok(l):
    return re.fullmatch(r"-rw-r--r-- 1 learner learner 0 " + LS_DATE + r" [abc]", l) is not None


find_lab = [
    R("C-Step03-001", cwd="Foo", set=FOO, st=0),
    R("C-Step03-002", cwd=".", block=("C-Step03-003", "C-Step03-007"), set=FOO + FOO + ["./a", "./b", "./c", "./d/e"] + [".", "./d"], pwd="Foo"),
    R("C-Step03-003", cwd=".", out="", pwd="Foo"),
    R("C-Step03-004", cwd="Foo", set=FOO),
    R("C-Step03-005", set=FOO),
    R("C-Step03-006", set=["./a", "./b", "./c", "./d/e"]),
    R("C-Step03-007", set=[".", "./d"]),
    R("C-Step03-008", cmd="diff <(find | sort) <(find . -true -print | sort)", out=""),
    R("C-Step03-009", cmd="find . -name e", out=L("./d/e")),
    R("C-Step03-010", cwd=".", out="", errre=r"find: ‘logchecker\.csv’: No such file or directory\n",
      diag="No such file or directory"),
    R("C-Step03-011", cwd="Foo", block=("C-Step03-012", "C-Step03-017"), set=CHK, post="cd ~/practice/Foo && rm -rf Lab"),
    R("C-Step03-012", cwd="Foo", out="", pwd="Foo/Lab",
      probes=[("ls logs", L("0004", "0005", "0010"))]),
    R("C-Step03-013", out="", probes=[("stat -c %y logs/0004/old.dat logs/0005/old.dat | cut -c1-16",
                                       L("2020-01-01 10:00", "2020-01-01 10:00"))]),
    R("C-Step03-014", out="", probes=[("stat -c %y logchecker.csv | cut -c1-16", L("2020-01-02 10:00"))]),
    R("C-Step03-015", out="", probes=[("stat -c %y logs/0004/new.dat logs/0005/new.dat logs/0010/new.dat | cut -c1-16",
                                       L("2020-01-03 10:00", "2020-01-03 10:00", "2020-01-03 10:00"))]),
    R("C-Step03-016", out="", probes=[("cat checker", '#!/bin/bash\necho "checked $1"\n'),
                                      ("test -x checker && echo executable", L("executable"))]),
    R("C-Step03-017", set=CHK),
    R("C-Step03-018", cmd=r"find logs/000[4-9] -name \*.dat -newer logchecker.csv -exec ./checker \{\} \; | sort",
      out=L(*CHK)),
    R("C-Step03-019", cmd=r"find logs/000[4-9] -name \*.dat -exec ./checker \{\} \;",
      set=["checked logs/0004/new.dat", "checked logs/0004/old.dat",
           "checked logs/0005/new.dat", "checked logs/0005/old.dat"]),
    R("C-Step03-020", cmd=r"find logs/000[4-9] -name new.\* -newer logchecker.csv -exec ./checker \{\} \;", set=CHK),
    R("C-Step03-021", cwd=".", out="", errre=r"find: ‘logchecker\.csv’: No such file or directory\n",
      diag="No such file or directory"),
    R("C-Step03-022", cwd="Foo/Lab", block=("C-Step03-023", "C-Step03-027"),
      set=DATS + DATS,
      errre=r"find: paths must precede expression: `other\.dat'\n"
            r"find: possible unquoted pattern after predicate `-name'\?\n",
      probes=[("ls", L("checker", "logchecker.csv", "logs"))]),
    R("C-Step03-023", out="", probes=[("ls *.dat", L("here.dat", "other.dat"))]),
    R("C-Step03-024", set=DATS),
    R("C-Step03-025", set=DATS),
    R("C-Step03-026", out="", st=1,
      errre=r"find: paths must precede expression: `other\.dat'\n"
            r"find: possible unquoted pattern after predicate `-name'\?\n"),
    R("C-Step03-027", out="", probes=[("ls", L("checker", "logchecker.csv", "logs"))]),
    R("C-Step03-028", cmd=r"diff <(find logs -name \*.dat | sort) <(find logs -name '*.dat' | sort)", out=""),
    R("C-Step03-029", cmd="find logs -name new.dat -exec echo {} ';'",
      set=["logs/0004/new.dat", "logs/0005/new.dat", "logs/0010/new.dat"]),
    R("C-Step03-030", cmd=r"find logs -name new.dat -exec echo {}\;", out="", st=1,
      errre=r"find: missing argument to `-exec'\n"),
    R("C-Step03-034", cwd="Foo/Lab", block=("C-Step03-035", "C-Step03-041"), post="cd ~/practice/Foo/Lab && rm -rf lab",
      fn=lambda out, err, rc: [
          ("umbrella: 20 lines (3 names, 12 report lines, 3 -ls lines, 2 names)", len(out.split("\n")) - 1 == 20),
          ("umbrella: the last two lines are ./a and ./c", sorted(out.split("\n")[-3:-1]) == ["./a", "./c"]),
          ("umbrella: -ls prints one line for ./b", len([l for l in out.split("\n") if l.endswith(" ./b")]) == 1),
      ]),
    R("C-Step03-035", cwd="Foo/Lab", out="", pwd="Foo/Lab/lab"),
    R("C-Step03-036", out="", probes=[("ls -A; wc -c a b c", L("a", "b", "c", "0 a", "0 b", "0 c", "0 total"))]),
    R("C-Step03-037", set=["./a", "./b", "./c"]),
    R("C-Step03-038", fn=lambda out, err, rc: printf_report(out, ["./a", "./b", "./c"])),
    R("C-Step03-039", fn=lambda out, err, rc: [
        ("-ls: three lines", len(out.split("\n")) - 1 == 3),
        ("-ls: inode, blocks, mode, links, owner, group, size 0, date, name for each file",
         all(re.fullmatch(r"\s*\d+\s+\d+ -rw-r--r--\s+1 learner\s+learner\s+0 " + LS_DATE + r" \./[abc]", l)
             for l in out.split("\n")[:-1])),
        ("-ls names ./a ./b ./c", sorted(l.split()[-1] for l in out.split("\n")[:-1]) == ["./a", "./b", "./c"]),
    ]),
    R("C-Step03-040", out="", probes=[("ls", L("a", "c"))]),
    R("C-Step03-041", set=["./a", "./c"]),
    R("C-Step03-042", cmd="diff <(find . -type f -print | sort) <(find . -type f | sort)", out=""),
    R("C-Step03-043", cmd="find . -delete", out="", probes=[("ls -A | wc -l; test -d . && echo dir-stays", L("0", "dir-stays"))]),
    R("C-Step03-044", cmd="ls -A", out=""),
    R("C-Step03-045", cmd="cd ..", out="", pwd="Foo/Lab"),
]

find_report = [
    R("C-Step03-031", cwd="scratch", out="", probes=[("ls -A; wc -c a b c", L("a", "b", "c", "0 a", "0 b", "0 c", "0 total"))]),
    R("C-Step03-032", fn=lambda out, err, rc: [
        ("ls -l starts with total 0", out.startswith("total 0\n")),
        ("ls -l has three lines for a, b and c with size 0",
         [l.split()[-1] for l in out.split("\n")[1:-1]] == ["a", "b", "c"] and all(ls_line_ok(l) for l in out.split("\n")[1:-1])),
    ]),
    R("C-Step03-033", fn=lambda out, err, rc: printf_report(out, ["./a", "./b", "./c"])),
]

# ------------------------------------------------------------------ Step04

grep_first = [
    R("C-Step04-001", cwd="scratch", out="", probes=[("ls; wc -c a b c", L("a", "b", "c", "0 a", "0 b", "0 c", "0 total"))]),
    R("C-Step04-002", out="", probes=[("cat d", L(STRING_LINE))]),
    R("C-Step04-003", out=L(STRING_LINE)),
    R("C-Step04-004", out=L("a", "b", "c", "d")),
    R("C-Step04-005", out=L("d:" + STRING_LINE)),
]

grep_demo = [
    R("C-Step04-006", cwd=".", block=("C-Step04-007", "C-Step04-015"),
      out=L("d:" + STRING_LINE, "cart", "cat", "0", "1"), post="cd ~/practice && rm -rf grepdemo", pwd="grepdemo"),
    R("C-Step04-007", cwd="Foo", out="", pwd="."),
    R("C-Step04-008", out="", pwd="grepdemo"),
    R("C-Step04-009", out="", probes=[("ls", L("a", "b", "c"))]),
    R("C-Step04-010", out="", probes=[("cat d", L(STRING_LINE))]),
    R("C-Step04-011", out=L("d:" + STRING_LINE)),
    R("C-Step04-012", out="", probes=[("ls cat cart; wc -c cat cart", L("cart", "cat", "0 cat", "0 cart", "0 total"))]),
    R("C-Step04-013", out=L("cart", "cat")),
    R("C-Step04-014", out=L("0"), st=1,
      diag="no match: grep -c prints 0 and exits 1; stderr empty"),
    R("C-Step04-015", out=L("1")),
    R("C-Step04-016", cmd="grep is *", out=L("d:" + STRING_LINE)),
    R("C-Step04-017", cmd="echo ca*t", out=L("cart cat")),
    R("C-Step04-018", cmd="echo 'ca*t'", out=L("ca*t")),
    R("C-Step04-019", cmd="cd ..", out="", pwd="."),
]

grep_invoices_listing = [
    R("C-Step04-022", cwd=".", out=INV),
]

grep_invoices = [
    R("C-Step04-023", cwd=".", block=("C-Step04-024", "C-Step04-026"), out=INV, post="rm -f ~/practice/invoices"),
    R("C-Step04-024", cwd="Foo", out="", pwd="."),
    R("C-Step04-025", out="", probes=[("wc -l < invoices", L("11"))]),
    R("C-Step04-026", out=INV),
    R("C-Step04-027", cmd="cat invoices", out=INV),
    R("C-Step04-028", cmd="wc -l invoices", out=L("11 invoices")),
    R("C-Step04-029", out="", st=1, diag="no match: status 1, stdout and stderr empty (search is case sensitive)"),
    R("C-Step04-030", out=L(*TRACTOR)),
    R("C-Step04-031", out=L(*TRACTOR)),
    R("C-Step04-032", out=L(*TRACTOR)),
    R("C-Step04-033", out=L("4:" + TRACTOR[0], "5:" + TRACTOR[1], "6:" + TRACTOR[2])),
    R("C-Step04-034", block=("C-Step04-035", "C-Step04-039"),
      out=L(*(TRACTOR * 3 + ["4:" + TRACTOR[0], "5:" + TRACTOR[1], "6:" + TRACTOR[2]]))),
    R("C-Step04-035", out="", st=1, diag="no match: status 1, stdout and stderr empty"),
    R("C-Step04-036", out=L(*TRACTOR)),
    R("C-Step04-037", out=L(*TRACTOR)),
    R("C-Step04-038", out=L(*TRACTOR)),
    R("C-Step04-039", out=L("4:" + TRACTOR[0], "5:" + TRACTOR[1], "6:" + TRACTOR[2])),
    R("C-Step04-040", cmd="grep -i -n tractor invoices",
      fn=lambda out, err, rc: [("the lines start with 4:, 5: and 6:",
                                [l.split(":")[0] for l in out.split("\n")[:-1]] == ["4", "5", "6"])]),
    R("C-Step04-041", cmd="grep -i -c tractor invoices", out=L("3")),
    R("C-Step04-042", out=L(*(TRACTOR + TRUCK))),
    R("C-Step04-043", out=L("Combine brakes  400", "Truck   tires   400", "Truck   tires   400", "Truck   tires   400")),
    R("C-Step04-044", block=("C-Step04-045", "C-Step04-048"),
      out=L(*(TRACTOR + TRUCK + ["Combine brakes  400"] + ["Truck   tires   400"] * 3 + TRUCK + ["3"]))),
    R("C-Step04-045", out=L(*(TRACTOR + TRUCK))),
    R("C-Step04-046", out=L("Combine brakes  400", "Truck   tires   400", "Truck   tires   400", "Truck   tires   400")),
    R("C-Step04-047", out=L(*TRUCK)),
    R("C-Step04-048", out=L("3")),
    R("C-Step04-049", cmd='grep -E "Tractor|Truck" invoices | wc -l', out=L("8")),
    R("C-Step04-050", cmd='grep -c -E "00$" invoices', out=L("11")),
    R("C-Step04-051", cmd='grep -E "[ny]" invoices',
      out=L("Combine brakes  400", "Combine motor   1500", "Combine tires   2500", "Truck   winch   100")),
]

grep_recursive = [
    R("C-Step04-052", cwd=".", set=[OTS, PDF]),
    R("C-Step04-056", cwd=".", pre="rm -rf FileCheckers", block=("C-Step04-057", "C-Step04-062"), set=[OTS, PDF]),
    R("C-Step04-057", cwd="Foo", out="", pwd="."),
    R("C-Step04-058", pre="rm -rf FileCheckers", out="", probes=[("test -d FileCheckers && ls -A FileCheckers | wc -l", L("0"))]),
    R("C-Step04-059", out="", probes=[("cat FileCheckers/otschecker", L("# pdfinfo, too. If pdfinfo thinks it is junk"))]),
    R("C-Step04-060", out="", probes=[("cat FileCheckers/pdfchecker", L('pdfinfo=`pdfinfo "$1"`'))]),
    R("C-Step04-061", out="", probes=[("cat FileCheckers/README.md", L("nothing to see"))]),
    R("C-Step04-062", set=[OTS, PDF]),
    R("C-Step04-063", cmd="grep -R -i pdfinfo *",
      fn=lambda out, err, rc: [
          ("every hit has the file name in front and starts with FileCheckers/",
           all(l.startswith("FileCheckers/") for l in out.split("\n")[:-1]) and out != ""),
          ("hits come from otschecker and pdfchecker only, none from README.md",
           sorted(l.split(":")[0] for l in out.split("\n")[:-1]) == ["FileCheckers/otschecker", "FileCheckers/pdfchecker"]),
      ]),
    R("C-Step04-064", cmd="grep -R -i pdfinfo .", set=[OTS_DOT, PDF_DOT]),
    R("C-Step04-065", cmd="grep -R -i -l pdfinfo *", set=["FileCheckers/otschecker", "FileCheckers/pdfchecker"]),
    R("C-Step04-066", set=[OTS_DOT, PDF_DOT]),
    R("C-Step04-067", block=("C-Step04-068", "C-Step04-069"), set=[OTS, PDF]),
    R("C-Step04-068", set=[OTS, PDF]),
    R("C-Step04-069", out=""),
    R("C-Step04-070", cmd=r"diff <(find FileCheckers -type f -exec grep -H -i pdfinfo \{\} \; | sort) <(grep -R -i pdfinfo FileCheckers | sort)", out=""),
    R("C-Step04-071", cmd=r"find FileCheckers -type f -exec grep -l -H -i pdfinfo \{\} \;",
      set=["FileCheckers/otschecker", "FileCheckers/pdfchecker"]),
    R("C-Step04-072", pre="rm -f pdfinfo.log", out="", probes=[("wc -c < pdfinfo.log", L("0"))]),
    R("C-Step04-073", out="", probes=[("sort pdfinfo.log", L(OTS_DOT, PDF_DOT))]),
    R("C-Step04-074", block=("C-Step04-075", "C-Step04-081"), set=[OTS_DOT, PDF_DOT, OTS_DOT, PDF_DOT, "./FileCheckers/newchecker:one more pdfinfo line"],
      post="rm -f pdfinfo.log FileCheckers/newchecker"),
    R("C-Step04-075", cwd="Foo", out="", pwd="."),
    R("C-Step04-076", out="", probes=[("sort pdfinfo.log", L(OTS_DOT, PDF_DOT))]),
    R("C-Step04-077", set=[OTS_DOT, PDF_DOT]),
    R("C-Step04-078", out=""),
    R("C-Step04-079", out="", probes=[("cat FileCheckers/newchecker", L("one more pdfinfo line"))]),
    R("C-Step04-080", out="", probes=[("wc -l < pdfinfo.log; sort pdfinfo.log", L("3", "./FileCheckers/newchecker:one more pdfinfo line", OTS_DOT, PDF_DOT))]),
    R("C-Step04-081", fn=lambda out, err, rc: [
        ("the log has three lines", len(out.split("\n")) - 1 == 3),
        ("the two earlier hits come first, in the order of the first run",
         sorted(out.split("\n")[:2]) == sorted([OTS_DOT, PDF_DOT])),
        ("the new hit is last", out.split("\n")[2] == "./FileCheckers/newchecker:one more pdfinfo line"),
    ]),
    R("C-Step04-082", cmd="wc -l < pdfinfo.log", out=L("3"),
      probes=[("grep -c 'otschecker' pdfinfo.log; grep -c 'pdfchecker' pdfinfo.log", L("1", "1"))]),
    R("C-Step04-083", cmd=r"find . ! -name pdfinfo.log -newer pdfinfo.log -type f -exec grep -H -i pdfinfo \{\} \; > pdfinfo.log",
      out="", probes=[("wc -c < pdfinfo.log", L("0"))]),
]

grep_awk = [
    R("C-Step04-084", cwd=".", fn=lambda out, err, rc: [
        ("the first eleven accounts of the base image", out.split("\n")[:11] == PASSWD_FIRST),
        ("one line per /etc/passwd record, all in the username/uid format",
         all(re.fullmatch(r"username: [^\t]+\t\tuid:\d+", l) for l in out.split("\n")[:-1])),
        ("every record of /etc/passwd got a line", len(out.split("\n")) - 1 == len(open("/etc/passwd").read().splitlines())),
    ]),
    R("C-Step04-085", cwd=".", block=("C-Step04-086", "C-Step04-090"),
      out=L("username: root\t\tuid:0", "username: daemon\t\tuid:1", "9200", "1500"), post="rm -f passwd.txt"),
    R("C-Step04-086", cwd="Foo", out="", pwd="."),
    R("C-Step04-087", out="", probes=[("cat passwd.txt", L("root:x:0:0:root:/root:/bin/bash",
                                                              "daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin"))]),
    R("C-Step04-088", out=L("username: root\t\tuid:0", "username: daemon\t\tuid:1")),
    R("C-Step04-089", out=L("9200")),
    R("C-Step04-090", out=L("1500")),
    R("C-Step04-091", cmd="""awk '$1 == "Truck" { total += $3 } END { print total }' invoices""", out=L("1500")),
    R("C-Step04-092", cmd="""awk '$1 == "Tractor" { total += $3 } END { print total }' invoices""", out=L("3300")),
    R("C-Step04-093", cmd="""awk -F":" '{ print "username: " $1 "\\t\\tuid:" $3 }' /etc/passwd""",
      fn=lambda out, err, rc: [
          ("the first account is root with uid 0", out.split("\n")[0] == "username: root\t\tuid:0"),
          ("one line per account, name then two tabs then uid:N",
           all(re.fullmatch(r"username: [^\t]+\t\tuid:\d+", l) for l in out.split("\n")[:-1])),
      ]),
]

# ------------------------------------------------------------------ Step05

stdin_rows = [
    R("C-Step05-001", cmd="cat", keys=keys_cat),
    R("C-Step05-002", cwd=".", out=L("This shows reading from stdin")),
    R("C-Step05-003", out=L("first line", "second line")),
    R("C-Step05-004", out=L("other words")),
]

redirect_rows = [
    R("C-Step05-005", cwd=".", out="", probes=[("cat hw; stat -c %s hw", L("Hello, world", "13"))]),
    R("C-Step05-006", fn=lambda out, err, rc: [
        ("ls -l starts with a total line", re.match(r"total \d+\n", out) is not None),
        ("a line for hw: mode, one link, learner, size 13",
         any(re.fullmatch(r"-rw-r--r-- 1 learner learner\s+13 " + LS_DATE + " hw", l) for l in out.split("\n"))),
    ]),
    R("C-Step05-007", out=L("Hello, world")),
    R("C-Step05-008", cmd="echo Hello, world > hw; cat hw", out=L("Hello, world")),
    R("C-Step05-009", cmd="echo Hello again > hw; cat hw", out=L("Hello again"), probes=[("wc -l < hw", L("1"))]),
    # The fence of row 10 follows the Hello, world file; row 9 replaced it, so put it back (silent).
    R("C-Step05-010", pre="echo Hello, world > hw", out=L("Hello, world")),
    R("C-Step05-017", cwd=".", cmd="mkdir data && cd data", out="", pwd="data"),
    R("C-Step05-011", out="", probes=[("cat a", L("This is a"))]),
    R("C-Step05-012", out="", probes=[("cat b", L("This is b"))]),
    R("C-Step05-013", out="", probes=[("cat c", L("This is c"))]),
    R("C-Step05-014", out="", probes=[("test -d d && echo dir", L("dir"))]),
    R("C-Step05-015", out="", probes=[("cat d/e", L("This is e"))]),
    R("C-Step05-016", set=DATA_TEXT, errset=CAT_ERRS, st=0),
    R("C-Step05-018", cmd=r"find . -exec cat \{\} \; 2>/dev/null | sort", out=L(*DATA_TEXT)),
    R("C-Step05-019", set=DATA_TEXT),
    R("C-Step05-020", set=DATA_TEXT,
      probes=[("sort /tmp/finderrors.log", L("cat: ./d: Is a directory", "cat: .: Is a directory"))]),
    R("C-Step05-021", set=CAT_ERRS),
    R("C-Step05-022", cmd=r"find . -exec cat \{\} \; 2>../finderrors.log | sort", out=L(*DATA_TEXT),
      probes=[("sort ../finderrors.log", L("cat: ./d: Is a directory", "cat: .: Is a directory"))]),
    R("C-Step05-023", cmd="sort ../finderrors.log", out=L("cat: ./d: Is a directory", "cat: .: Is a directory")),
    R("C-Step05-024", out="", probes=[("wc -l < /tmp/find.log", L("6")),
                                       ("grep -c 'Is a directory' /tmp/find.log", L("2"))]),
    R("C-Step05-025", fn=lambda out, err, rc: [
        ("six lines: the four texts and the two cat: errors, all in one file",
         sorted(out.split("\n")[:-1]) == sorted(DATA_TEXT + CAT_ERRS)),
    ]),
    R("C-Step05-026", cmd=r"find . -exec cat \{\} \; >../find.log 2>&1", out="", probes=[("wc -l < ../find.log", L("6"))]),
    R("C-Step05-027", cmd="wc -l < ../find.log", out=L("6")),
    R("C-Step05-028", cmd=r"find . -exec cat \{\} \; >../out.log 2>../err.log", out="",
      probes=[("sort ../out.log", L(*DATA_TEXT)), ("sort ../err.log", L("cat: ./d: Is a directory", "cat: .: Is a directory"))]),
    R("C-Step05-029", cmd="grep -c 'Is a directory' ../out.log ../err.log", out=L("../out.log:0", "../err.log:2")),
    R("C-Step05-030", out="", probes=[("sort /tmp/find.log", L(*DATA_TEXT)),
                                       ("sort /tmp/finderrors.log", L("cat: ./d: Is a directory", "cat: .: Is a directory"))]),
    R("C-Step05-031", set=DATA_TEXT),
    R("C-Step05-032", set=CAT_ERRS),
    R("C-Step05-033", pre="echo stale > /tmp/find.log", out="", errset=CAT_ERRS,
      probes=[("sort /tmp/find.log", L(*DATA_TEXT))]),
    R("C-Step05-034", out="", errset=CAT_ERRS, probes=[("wc -l < /tmp/find.log; sort /tmp/find.log | uniq -c | awk '{print $1}' | sort -u", L("8", "2"))],
      post="rm -f /tmp/find.log /tmp/finderrors.log"),
]

append_rows = [
    R("C-Step05-055", cwd=".", out="", pwd="scratch"),
    R("C-Step05-035", out="", probes=[("cat a", L("This is a"))]),
    R("C-Step05-036", out="", probes=[("cat b", L("This is b"))]),
    R("C-Step05-037", cmd=r"find . -type f -name '[ab]' -exec cat \{\} \; >find.log",
      pre=r"find . -type f -name '[ab]' -exec cat \{\} \; >find.log", out="",
      probes=[("sort find.log", L("This is a", "This is b"))]),
    R("C-Step05-038", out=L("2")),
    R("C-Step05-039", out="", probes=[("sort find.log", L("This is a", "This is a", "This is b", "This is b"))]),
    R("C-Step05-040", out=L("4")),
]

chain_rows = [
    R("C-Step05-041", cwd="scratch", out=L("mycmd got: dir/one", "mycmd got: dir/two")),
    R("C-Step05-042", pre="rm -f a.txt", out="", probes=[("cat a.txt", L("dir\\one"))]),
    R("C-Step05-043", pre="rm -f b.txt", out="", probes=[("cat b.txt", L("dir\\two"))]),
    R("C-Step05-044", pre="rm -f mycmd", out="", probes=[("cat mycmd", '#!/bin/bash\necho "mycmd got: $1"\n')]),
    R("C-Step05-045", pre="chmod u-x mycmd", out="", probes=[("test -x mycmd && echo executable", L("executable"))]),
    R("C-Step05-046", out=L("dir\\one", "dir\\two")),
    R("C-Step05-047", out=L("dir/one", "dir/two")),
    R("C-Step05-048", out=L("mycmd got: dir/one", "mycmd got: dir/two")),
]

tee_rows = [
    R("C-Step05-050", cwd="scratch", out="", probes=[("test -d x/y && echo dirs", L("dirs"))]),
    R("C-Step05-051", out="", probes=[("find . -name error.log | sort", L("./error.log", "./x/error.log", "./x/y/error.log"))]),
    R("C-Step05-049", set=["./error.log", "./x/error.log", "./x/y/error.log"],
      probes=[("sort errorlogs.txt", L("./error.log", "./x/error.log", "./x/y/error.log"))]),
    R("C-Step05-052", out=L("./error.log", "./x/error.log", "./x/y/error.log"),
      probes=[("cat errorlogs.txt", L("./error.log", "./x/error.log", "./x/y/error.log"))]),
    R("C-Step05-053", out=L("./error.log", "./x/error.log", "./x/y/error.log")),
    R("C-Step05-054", out="", probes=[("sort errorlogs.txt", L("./error.log", "./x/error.log", "./x/y/error.log"))]),
]

SCENARIOS = [
    dict(name="find-lab", rows=find_lab),
    dict(name="find-report", lessons=["scratch"], rows=find_report),
    dict(name="grep-first", lessons=["scratch"], rows=grep_first),
    dict(name="grep-demo", rows=grep_demo),
    dict(name="grep-invoices-listing", lessons=["invoices"], rows=grep_invoices_listing),
    dict(name="grep-invoices", rows=grep_invoices),
    dict(name="grep-recursive", lessons=["filecheckers"], rows=grep_recursive),
    dict(name="grep-awk", lessons=["invoices"], rows=grep_awk),
    dict(name="stdin", rows=stdin_rows),
    dict(name="redirect", rows=redirect_rows),
    dict(name="append", rows=append_rows),
    dict(name="pipeline", lessons=["chain"], rows=chain_rows),
    dict(name="tee", lessons=["scratch"], rows=tee_rows),
]
