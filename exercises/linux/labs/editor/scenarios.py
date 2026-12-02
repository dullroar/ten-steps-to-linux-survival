"""Scenario table of the editor lab. Run me when: runner.py imports it.

One scenario is an ordered list of rows (catalog order). The runner resets ~/practice, applies the
scenario's lessons (prepare.sh), then runs the rows in this order, so files carry over.

  R(id, ...)       a plain row: the printed shell command in the learner session
                   (cmd, cwd, pre, post, lesson, st, out, has, re, err, errre, probes, files, pwd, diag)
  K(id, fn, ...)   an editor row: fn(c) types into the real vi / view / nano on a PTY and asserts the
                   screen, the file bytes and the exit status (cmd: the keys, for the report;
                   lesson/pre: silent state positioning before the row)

The helpers of `c` (runner.Ctx): open, type, esc, exits, shell, sh, buf, at, msg, mode, screen_has,
screen_lacks, file, missing, t.up().
"""
from runner import R, K


def L(*xs):
    return "".join(x + "\n" for x in xs)


def B(*xs):
    return L(*xs).encode()


SENT = "This is a word and so is this."
SENT_FILE = L(SENT)
WOAND = "This is a woand so is this."
MOVE = [SENT, "This is a new line.", "A last line, with foo and foo."]
THIS = ["This is a new line", "This is a word", "and so is this", "This and thus", "This and this and this"]
THIS_S = ["This is a new line", "This is a word", "and so is that", "This and thus", "This and that and this"]
THIS_I = ["that is a new line", "that is a word", "and so is that", "that and thus", "that and this and this"]
FINALLY = ["that is a new line", "that is a word", "and so is that", "that and thus", "that and that and that"]
ANCH0 = FINALLY
ANCH1 = ["That is a new line", "That is a word", "and so is that", "That and thus", "That and that and that"]
ANCH2 = ["That is a new line", "That is a word", "and so is that.", "That and thus", "That and that and that."]
ANCH3 = ["That is a new line,", "That is a word,", "and so is that.", "That and thus,", "That and that and that."]
ANCH4 = ["That is a new line,,", "That is a word,,", "and so is that.", "That and thus,,", "That and that and that."]
MARKS0 = ["This is a line", "This is also a line", "This, too", "This is next", "This is last"]
MARKS1 = ["That is a line", "That is also a line", "That, too", "This is next", "This is last"]
FRUIT0 = ["pear", "cherry", "banana", "apple", "zebra", "melon"]
PRINTF_THIS = "printf '%s\\n' 'This is a new line' 'This is a word' 'and so is this' 'This and thus' 'This and this and this' > this.txt"
PRINTF_MARKS = "printf '%s\\n' 'This is a line' 'This is also a line' 'This, too' 'This is next' 'This is last' > marks.txt"
PRINTF_FRUIT = "printf '%s\\n' pear cherry banana apple zebra melon > fruit.txt"


def esc(c):
    c.esc()


def quit_discard(c, name=None, data=None):
    """Leave with :q! and check the editor's own status (and that the file on disk is untouched)."""
    c.type(":q!\r")
    c.exits(0)
    if name:
        c.file(name, data)


# =================================================================== Command Me: insert, dw, 3dw, rw, cw, 3rx

def k001(c):
    c.open("vi insert.txt")
    c.msg(r'"insert.txt" \[New\]', "new file message")
    c.buf([""], "empty buffer")
    c.at(0, 0, "empty buffer: Vim's ruler says 0,0-1", cell=(0, 0))
    c.mode(None)                       # vi starts in command mode
    c.type("i")
    c.mode("INSERT")
    c.type("hello")
    c.buf(["hello"], "typed text appears at once")
    c.at(1, 6)
    c.esc()
    c.mode(None)                       # ESC: command mode again
    c.at(1, 5)                         # and the cursor steps back onto the last character
    c.type(":wq\r")
    c.exits(0)
    c.file("insert.txt", b"hello\n")


def k002(c):
    c.open("vi pos.txt")
    c.buf(["abc def"])
    c.type("4l")
    c.at(1, 5)
    c.type("0")
    c.at(1, 1, "0 jumps to the start of the line")
    c.type("i")
    c.mode("INSERT")
    c.type("X")
    c.buf(["Xabc def"])
    c.esc()
    c.mode(None)
    c.type(":wq\r")
    c.exits(0)
    c.file("pos.txt", b"Xabc def\n")


def k003(c):
    c.open("vi dw.txt")
    c.at(1, 1)
    c.type("13|")
    c.at(1, 13, "13| puts the cursor on the r of word")
    c.type("dw")
    c.buf([WOAND], "r, d and the space are gone")
    c.at(1, 13)
    c.type(":wq\r")
    c.exits(0)
    c.file("dw.txt", L(WOAND).encode())


def k006(c):
    c.open("vi 3dw.txt")
    c.type("13|")
    c.at(1, 13)
    c.type("dw")                         # the book's 3dw starts from the buffer after dw
    c.buf([WOAND])
    c.type("3dw")
    c.buf(["This is a wothis."], "three words deleted")
    c.at(1, 13)
    c.type(":wq\r")
    c.exits(0)
    c.file("3dw.txt", B("This is a wothis."))


def k008(c):                           # umbrella: the whole Try it at the reader's prompt
    c.shell("cd ~/practice")
    c.shell("echo 'This is a word and so is this.' > word.txt")
    c.file("word.txt", SENT_FILE.encode())
    c.open("vi word.txt")
    c.type("13|")
    c.type("dw")
    c.buf([WOAND])
    c.type(":wq\r")
    c.exits(0)
    out = c.shell("cat word.txt")
    c.res.eq(out, [WOAND], "cat word.txt prints the edited sentence")
    c.rc = c.status_of_last()


def k011(c):
    c.open("vi word.txt")
    c.msg(r'"word.txt" 1L, 31B', "file message")
    c.buf([SENT])
    c.at(1, 1)
    c.mode(None)


def k012(c):
    c.type("13|")
    c.at(1, 13)
    c.type("dw")
    c.buf([WOAND])
    c.type(":wq\r")
    c.exits(0)
    c.file("word.txt", L(WOAND).encode())


def k015(c):
    c.open("vi word.txt")
    c.type("13|")
    c.type("dw")
    c.buf([WOAND])
    c.type("3dw")
    c.buf(["This is a wothis."])
    c.type(":wq\r")
    c.exits(0)
    out = c.shell("cat word.txt")
    c.res.eq(out, ["This is a wothis."], "cat word.txt after dw and 3dw")
    c.rc = c.status_of_last()


def k016(c):
    c.open("vi word.txt")
    c.type("13|")
    c.type("dw")
    c.type("3dw")
    c.buf(["This is a wothis."])
    c.type("3rx")
    c.buf(["This is a woxxxs."])
    c.type(":wq\r")
    c.exits(0)
    out = c.shell("cat word.txt")
    c.res.eq(out, ["This is a woxxxs."], "cat word.txt shows woxxxs.")
    c.rc = c.status_of_last()


def k018(c):
    c.open("vi word.txt")
    c.buf([WOAND], "the change is still there")
    c.type(":q\r")
    c.exits(0)
    c.file("word.txt", L(WOAND).encode())


def k019(c):
    c.open("vi rw.txt")
    c.type("13|")
    c.type("rw")
    c.buf(["This is a wowd and so is this."], "rw replaced one character, not the word")
    c.at(1, 13)
    c.type(":wq\r")
    c.exits(0)
    c.file("rw.txt", B("This is a wowd and so is this."))


def k020(c):
    c.open("vi cw.txt")
    c.type("11|")
    c.at(1, 11)
    c.type("cw")
    c.mode("INSERT")
    c.buf(["This is a  and so is this."], "cw deleted the word and entered insert mode")
    c.type("text")
    c.esc()
    c.mode(None)
    c.buf(["This is a text and so is this."])
    c.type(":wq\r")
    c.exits(0)
    c.file("cw.txt", B("This is a text and so is this."))


def k021(c):
    c.open("vi rx.txt")
    c.type("13|")
    c.at(1, 13)
    c.type("3rx")
    c.buf(["This is a woxxxs."])
    c.at(1, 15, "cursor on the last x")
    c.type(":wq\r")
    c.exits(0)
    c.file("rx.txt", B("This is a woxxxs."))


# =================================================================== quit, write, undo, view, arrows

def k024(c):
    c.open("vi q.txt")
    c.buf(["abcd"])
    c.type(":q\r")                       # unmodified: quits
    c.exits(0)
    c.file("q.txt", B("abcd"))
    # the book says :q "quits without saving": on a MODIFIED buffer Vim refuses
    c.open("vi q.txt")
    c.type("x")
    c.buf(["bcd"])
    c.type(":q\r")
    c.msg(r"E37: No write since last change \(add ! to override\)", "E37 on :q with unsaved changes")
    c.buf(["bcd"], "vi is still open on the changed buffer")
    c.type(":q!\r")
    c.exits(0)
    c.file("q.txt", B("abcd"))


def k025(c):
    c.open("vi q.txt")
    c.type("x")
    c.buf(["bcd"])
    c.file("q.txt", B("abcd"))           # nothing written yet
    c.type(":w\r")
    c.msg(r'"q.txt" 1L, 4B written', "write message")
    c.file("q.txt", B("bcd"))
    c.buf(["bcd"], "vi stays open")
    c.type(":q\r")                       # saved, so :q is allowed
    c.exits(0)


def k026(c):
    c.open("vi q.txt")
    c.type("x")
    c.type(":wq\r")
    c.exits(0)
    c.file("q.txt", B("bcd"))


def k027(c):
    c.open("vi undo.txt")
    c.type("x")
    c.type("jx")
    c.type("jx")
    c.buf(["ne", "wo", "hree", "four"], "three separate changes")
    c.type("u")
    c.buf(["ne", "wo", "three", "four"], "u undoes the last change only")
    c.type("x")                          # make the third change again
    c.buf(["ne", "wo", "hree", "four"])
    c.type("3u")
    c.buf(["one", "two", "three", "four"], "3u undoes the last three changes")
    c.msg(r"3 changes; before #\d+", "undo message")
    c.type(":q!\r")
    c.exits(0)
    c.file("undo.txt", B("one", "two", "three", "four"))


def k028(c):
    c.open("vi q2.txt")
    c.type("x")
    c.buf(["bc"])
    c.type(":q!\r")
    c.exits(0)
    c.file("q2.txt", B("abc"))


def k029(c):
    c.open("view word.txt")
    c.msg(r'"word.txt" \[readonly\] 1L, 31B', "read-only mark")
    c.type("x")
    c.msg(r"W10: Warning: Changing a readonly file", "view lets you type, with a warning")
    c.buf(["his is a word and so is this."], "the buffer changed in view")
    c.type(":w\r")
    c.msg(r"E45: 'readonly' option is set \(add ! to override\)", "E45: the write is refused")
    c.file("word.txt", SENT_FILE.encode())
    c.type(":q!\r")
    c.exits(0)
    c.file("word.txt", SENT_FILE.encode())


def k030(c):
    c.open("vi arrow.txt")
    c.type("o")
    c.mode("INSERT")
    c.type("This is a new line")
    c.buf([SENT, "This is a new line"])
    c.at(2, 19)
    for _ in range(5):
        c.t.up()
    # today's Vim reads the arrow key: the cursor goes up and no `A` line appears
    c.buf([SENT, "This is a new line"], "no stray A lines in the buffer")
    c.mode("INSERT")
    c.at(1, 19, "the up arrow moved the cursor (and stops on line 1)")
    c.esc()
    c.mode(None)
    c.type("u")
    c.buf([SENT], "u removes the new line")
    c.type(":q!\r")
    c.exits(0)
    c.file("arrow.txt", SENT_FILE.encode())


# =================================================================== moving around

def k032(c):
    c.open("vi move.txt")
    c.buf(MOVE)
    c.at(1, 1)
    c.type("$")
    c.at(1, 30)
    c.type("0")
    c.at(1, 1, "0 jumps to the start of the line")
    c.buf(MOVE)


def k033(c):
    c.type("$")
    c.at(1, 30, "$ jumps to the final period")
    c.buf(MOVE)


def k034(c):
    c.type("0")
    c.type("w")
    c.at(1, 6, "w: one word forward")
    c.type("0")
    c.type("3w")
    c.at(1, 11, "3w: three words forward, on the w of word")
    c.buf(MOVE)


def k035(c):
    c.type("b")
    c.at(1, 9, "b: one word back, on the a")
    c.buf(MOVE)


def k036(c):
    c.type("G")
    c.at(3, 1, "G: last line")
    c.buf(MOVE)


def k037(c):
    c.type(":0\r")
    c.at(1, 1, ":0: first line")
    c.buf(MOVE)


def k038(c):
    c.type("/foo\r")
    c.at(3, 19, "/foo: the first foo")
    c.buf(MOVE)


def k039(c):
    c.type("n")
    c.at(3, 27, "start: second foo")
    c.type("?foo\r")
    c.at(3, 19, "?foo: back to the first foo")
    c.buf(MOVE)


def k040(c):
    c.type(":0\r")
    c.type("/foo\r")
    c.at(3, 19)
    c.type("n")
    c.at(3, 27, "n: the second foo")
    c.buf(MOVE)
    c.type(":q\r")
    c.exits(0)
    c.file("move.txt", B(*MOVE))


def k041(c):                           # umbrella
    c.shell("printf '%s\\n' 'This is a word and so is this.' 'This is a new line.' 'A last line, with foo and foo.' > move.txt")
    c.file("move.txt", B(*MOVE))
    c.open("vi move.txt")
    for keys, pos in (("$", (1, 30)), ("0", (1, 1)), ("3w", (1, 11)), ("b", (1, 9)), ("G", (3, 1)),
                      (":0\r", (1, 1)), ("/foo\r", (3, 19)), ("n", (3, 27)), ("?foo\r", (3, 19))):
        c.type(keys)
        c.at(*pos, what="after %s" % keys.strip())
    c.type(":q\r")
    c.exits(0)
    out = c.shell("cat move.txt")
    c.res.eq(out, MOVE, "cat move.txt: unchanged")
    c.rc = c.status_of_last()


def k043(c):
    c.open("vi move.txt")
    c.buf(MOVE)
    c.at(1, 1)


def k044(c):
    for keys, pos in (("$", (1, 30)), ("0", (1, 1)), ("3w", (1, 11)), ("b", (1, 9)), ("G", (3, 1)),
                      (":0\r", (1, 1)), ("/foo\r", (3, 19)), ("n", (3, 27)), ("?foo\r", (3, 19))):
        c.type(keys)
        c.at(*pos, what="after %s" % keys.strip())
        c.buf(MOVE)
    c.type(":q\r")
    c.exits(0)
    c.file("move.txt", B(*MOVE))


def k045(c):
    c.open("vi move.txt")
    steps = (("$", (1, 30), 33), ("0", (1, 1), 33), ("3w", (1, 11), 33), ("b", (1, 9), 33), ("G", (3, 1), 100),
             (":0\r", (1, 1), 33), ("/foo\r", (3, 19), 100), ("n", (3, 27), 100), ("?foo\r", (3, 19), 100))
    for keys, pos, pct in steps:
        c.type(keys)
        c.type(vt_ctrl_g())
        c.msg(r'"move.txt" 3 lines --%d%%--' % pct, "Ctrl-G after %s" % keys.strip())
        c.at(*pos, what="ruler after %s" % keys.strip())
    c.type(":q\r")
    c.exits(0)


def vt_ctrl_g():
    return "\x07"


def k046(c):
    c.open("vi move.txt")
    c.type("3w")
    c.at(1, 11)
    c.buf(MOVE)
    c.res.check(MOVE[0][10:14] == "word", "column 11 is the w of word")
    c.type("b")
    c.at(1, 9)
    c.res.check(MOVE[0][8] == "a", "column 9 is the a")
    c.type("G")
    c.at(3, 1)
    c.type(":0\r")
    c.at(1, 1)
    c.type("/foo\r")
    c.at(3, 19)
    c.res.check(MOVE[2][18:21] == "foo", "3:19 is the first foo")
    c.type("n")
    c.at(3, 27)
    c.res.check(MOVE[2][26:29] == "foo", "3:27 is the second foo")
    c.type("?foo\r")
    c.at(3, 19)
    c.type(":q\r")
    c.exits(0)


def k047(c):
    c.open("vi move.txt")
    c.type("2w")
    c.at(1, 9)
    c.type("$")
    c.at(1, 30, "$ ends at the same place as from column 1")
    c.type(":q\r")
    c.exits(0)


# =================================================================== insert modes

def ins_row(keys, mode_text, result, prefix="6l"):
    def fn(c):
        c.open("vi ins.txt")
        c.buf(["alpha beta", "gamma delta"])
        c.type(prefix)
        c.at(1, 7)
        c.type(keys)
        c.mode("INSERT")
        c.esc()
        c.mode(None)
        c.buf(result)
        c.type(":wq\r")
        c.exits(0)
        c.file("ins.txt", B(*result))
    return fn


def k049(c):
    c.open("vi ins.txt")
    c.type("6l")
    c.at(1, 7)
    c.type("i")
    c.mode("INSERT")
    c.type("ZZ")
    c.buf(["alpha ZZbeta", "gamma delta"])
    c.esc()
    c.mode(None)
    c.at(1, 8, "ESC steps the cursor one column left")
    c.type("x")                          # keys are commands again: x deletes a character
    c.buf(["alpha Zbeta", "gamma delta"])
    c.type(":q!\r")
    c.exits(0)
    c.file("ins.txt", B("alpha beta", "gamma delta"))


# =================================================================== cut, copy and paste

def k055(c):
    c.open("vi dd.txt")
    c.type("2G")
    c.at(2, 1)
    c.type("dd")
    c.buf([SENT], "the second line is gone")
    c.at(1, 1)


def k058(c):
    c.type("P")
    c.buf(["This is a new line.", SENT], "P puts the line back above the cursor line")
    c.at(1, 1)
    c.type(":q!\r")
    c.exits(0)
    c.file("dd.txt", B(SENT, "This is a new line."))


def k060(c):
    c.open("vi p.txt")
    c.type("yy")
    c.type("p")
    c.buf(["line one", "line one", "line two"], "p puts a copy below the cursor line")
    c.at(2, 1)
    c.type(":wq\r")
    c.exits(0)
    c.file("p.txt", B("line one", "line one", "line two"))


def k061(c):
    c.open("vi d3.txt")
    c.type("3dd")
    c.buf(["d", "e"], "3dd cut three lines")
    c.type("p")
    c.buf(["d", "a", "b", "c", "e"], "p pastes them below line 1")
    c.type(":wq\r")
    c.exits(0)
    c.file("d3.txt", B("d", "a", "b", "c", "e"))


def k062(c):
    c.open("vi y5.txt")
    c.type("5yw")
    c.buf(["one two three four five six seven"], "yank copies, it does not remove")
    c.type("P")
    c.buf(["one two three four five one two three four five six seven"])
    c.type(":wq\r")
    c.exits(0)
    c.file("y5.txt", B("one two three four five one two three four five six seven"))


def k063(c):                           # umbrella
    c.shell("printf '%s\\n' 'This is a word and so is this.' 'This is a new line.' > lines.txt")
    c.open("vi lines.txt")
    c.type("2G")
    c.at(2, 1)
    c.type("dd")
    c.type("P")
    c.buf(["This is a new line.", SENT])
    c.type(":wq\r")
    c.exits(0)
    out = c.shell("cat lines.txt")
    c.res.eq(out, ["This is a new line.", SENT], "cat lines.txt: the lines swapped")
    c.rc = c.status_of_last()


def k065(c):
    c.open("vi lines.txt")
    c.buf([SENT, "This is a new line."])
    c.at(1, 1)


def k066(c):
    c.type("2G")
    c.at(2, 1)
    c.type("dd")
    c.buf([SENT])
    c.type("P")
    c.buf(["This is a new line.", SENT])
    c.type(":wq\r")
    c.exits(0)
    c.file("lines.txt", B("This is a new line.", SENT))


def k069(c):
    c.open("vi lines.txt")
    c.at(1, 1)
    c.type("yy")
    c.type("p")
    c.buf(["This is a new line.", "This is a new line.", SENT])
    c.type(":wq\r")
    c.exits(0)
    out = c.shell("cat lines.txt")
    c.res.eq(out, ["This is a new line.", "This is a new line.", SENT], "cat lines.txt: first line twice")
    c.rc = c.status_of_last()


# =================================================================== substitute

def k072(c):
    c.open("vi this.txt")
    c.buf(THIS)
    c.type(":1,$s/this/that/\r")
    c.buf(THIS_S, "case sensitive, one change per line")


def k074(c):
    c.type("u")
    c.buf(THIS, "u restores the five original lines")


def k075(c):
    c.type(":1,$s/this/that/i\r")
    c.buf(THIS_I)
    c.msg(r"5 substitutions on 5 lines", "substitution report")


def k077(c):
    c.type("u")
    c.buf(THIS)


def k078(c):
    c.type(":1,$s/this/that/gi\r")
    c.buf(FINALLY)
    c.msg(r"7 substitutions on 5 lines", "substitution report")
    c.type(":q!\r")
    c.exits(0)
    c.file("this.txt", B(*THIS))


def k080(c):
    c.open("vi gen.txt")
    c.buf(["from here", "From there", "from from"])
    c.type(":1,$s/from/to/gi\r")
    c.buf(["to here", "to there", "to to"])
    c.msg(r"4 substitutions on 3 lines", "substitution report")
    c.type(":q!\r")
    c.exits(0)


def k081(c):                           # umbrella
    c.shell(PRINTF_THIS)
    c.open("vi this.txt")
    for cmd, want in ((":1,$s/this/that/\r", THIS_S), ("u", THIS), (":1,$s/this/that/i\r", THIS_I), ("u", THIS),
                      (":1,$s/this/that/gi\r", FINALLY)):
        c.type(cmd)
        c.buf(want, "after %s" % cmd.strip())
    c.type(":wq\r")
    c.exits(0)
    out = c.shell("cat this.txt")
    c.res.eq(out, FINALLY, "cat this.txt prints the Finally! text")
    c.rc = c.status_of_last()


def k083(c):
    c.open("vi this.txt")
    c.buf(THIS)
    c.at(1, 1)


def k084(c):
    for cmd, want in ((":1,$s/this/that/\r", THIS_S), ("u", THIS), (":1,$s/this/that/i\r", THIS_I), ("u", THIS),
                      (":1,$s/this/that/gi\r", FINALLY)):
        c.type(cmd)
        c.buf(want, "after %s" % cmd.strip())
    c.type(":wq\r")
    c.exits(0)
    c.file("this.txt", B(*FINALLY))


def k087(c):
    c.open("vi this.txt")
    c.type(":%s/this/that/gi\r")
    c.buf(FINALLY)
    c.type(":wq\r")
    c.exits(0)
    out = c.shell("cat this.txt")
    c.res.eq(out, FINALLY, "same result as 1,$")
    c.rc = c.status_of_last()


def k088(c):
    c.open("vi this.txt")
    c.type(":0,$s/this/that/gi\r")
    c.buf(FINALLY, "Vim reads 0,$ as 1,$")
    c.msg(r"7 substitutions on 5 lines", "no error, same report as 1,$")
    c.screen_lacks("E16", "(no invalid-range error)")
    c.type(":q!\r")
    c.exits(0)


def k090(c):
    c.open("vi this.txt")
    c.type(":%s/this/that/\r")
    c.buf(THIS_S, "% is the same range as 1,$")
    c.type(":q!\r")
    c.exits(0)


def k092(c):
    c.open("vi anchors.txt")
    c.buf(ANCH0)
    c.type(":1,$s/^t/T/\r")
    c.buf(ANCH1, "only line-initial t changes")


def k094(c):
    c.type(":1,$s/that$/that./\r")
    c.buf(ANCH2, "only end-of-line that gets a period")


def k096(c):
    c.type(":1,$s/\\([^.]$\\)/\\1,/\r")
    c.buf(ANCH3, "a comma on the lines that do not end in a period")
    c.type(":q!\r")
    c.exits(0)
    c.file("anchors.txt", B(*ANCH0))


def k099(c):                           # umbrella
    c.shell("printf '%s\\n' 'that is a new line' 'that is a word' 'and so is that' 'that and thus' 'that and that and that' > anchors.txt")
    c.open("vi anchors.txt")
    for cmd, want in ((":1,$s/^t/T/\r", ANCH1), (":1,$s/that$/that./\r", ANCH2), (":1,$s/\\([^.]$\\)/\\1,/\r", ANCH3)):
        c.type(cmd)
        c.buf(want)
    c.type(":wq\r")
    c.exits(0)
    out = c.shell("cat anchors.txt")
    c.res.eq(out, ANCH3, "cat anchors.txt: Nicely punctuated")
    c.rc = c.status_of_last()


def k101(c):
    c.open("vi anchors.txt")
    c.buf(ANCH0)
    c.at(1, 1)


def k102(c):
    for cmd, want in ((":1,$s/^t/T/\r", ANCH1), (":1,$s/that$/that./\r", ANCH2), (":1,$s/\\([^.]$\\)/\\1,/\r", ANCH3)):
        c.type(cmd)
        c.buf(want, "after %s" % cmd.strip())
    c.type(":wq\r")
    c.exits(0)
    c.file("anchors.txt", B(*ANCH3))


def k105(c):
    c.open("vi anchors.txt")
    c.buf(ANCH3)
    c.type(":1,$s/\\([^.]$\\)/\\1,/\r")
    c.buf(ANCH4, "lines ending in a comma gain a second comma")
    c.type(":wq\r")
    c.exits(0)
    out = c.shell("cat anchors.txt")
    c.res.eq(out, ANCH4, "cat anchors.txt")
    c.rc = c.status_of_last()


# =================================================================== marks

def k107(c):
    c.open("vi marks.txt")
    c.buf(MARKS0)
    c.type("mm")
    c.type("G")
    c.at(5, 1)
    c.type("'m")
    c.at(1, 1, "'m jumps back to the marked line 1")
    c.buf(MARKS0)


def k108(c):
    c.type("3G")
    c.at(3, 1)
    c.type("mn")
    c.type("G")
    c.at(5, 1)
    c.type("'n")
    c.at(3, 1, "'n jumps to the marked line 3")


def k109(c):
    c.type(":'m,'ns/This/That/\r")
    c.buf(MARKS1, "lines 1 to 3 changed, 4 and 5 not")
    c.type(":q!\r")
    c.exits(0)
    c.file("marks.txt", B(*MARKS0))


def k110(c):
    c.open("vi marks.txt")
    c.type(":1,3s/This/That/\r")
    c.buf(MARKS1, "same buffer as with the marks")
    c.type(":q!\r")
    c.exits(0)


def k111(c):                           # umbrella
    c.shell(PRINTF_MARKS)
    c.open("vi marks.txt")
    c.type("mm")
    c.type("3G")
    c.type("mn")
    c.type(":'m,'ns/This/That/\r")
    c.buf(MARKS1)
    c.type(":wq\r")
    c.exits(0)
    out = c.shell("cat marks.txt")
    c.res.eq(out, MARKS1, "cat marks.txt")
    c.rc = c.status_of_last()


def k113(c):
    c.open("vi marks.txt")
    c.buf(MARKS0)
    c.at(1, 1)


def k114(c):
    c.type("mm")
    c.type("3G")
    c.at(3, 1)
    c.type("mn")
    c.type(":'m,'ns/This/That/\r")
    c.buf(MARKS1)
    c.type(":wq\r")
    c.exits(0)
    c.file("marks.txt", B(*MARKS1))


def k117(c):
    c.open("vi marks.txt")
    c.type(":1,3s/This/That/\r")
    c.buf(MARKS1)
    c.type(":wq\r")
    c.exits(0)
    out = c.shell("cat marks.txt")
    c.res.eq(out, MARKS1, "same five lines as the marks version")
    c.rc = c.status_of_last()


# =================================================================== external commands

def k119(c):
    c.open("vi fruit.txt")
    c.buf(FRUIT0)
    c.type(":1,$!sort\r")
    c.buf(sorted(FRUIT0), "sorted by sort")
    c.msg(r"6 lines filtered", "filter message")
    c.type(":q!\r")
    c.exits(0)
    c.file("fruit.txt", B(*FRUIT0))


def k120(c):
    c.open("vi fruit.txt")
    c.type("2G")
    c.type("mm")
    c.type("5G")
    c.type("mn")
    c.type(":'m,'n!sort\r")
    c.buf(["pear", "apple", "banana", "cherry", "zebra", "melon"], "only lines 2 to 5 sorted")
    c.msg(r"4 lines filtered", "filter message")
    c.type(":q!\r")
    c.exits(0)


def k122(c):                           # umbrella
    c.shell(PRINTF_FRUIT)
    c.open("vi fruit.txt")
    c.type(":1,$!sort\r")
    c.buf(sorted(FRUIT0))
    c.type(":wq\r")
    c.exits(0)
    out = c.shell("cat fruit.txt")
    c.res.eq(out, sorted(FRUIT0), "cat fruit.txt")
    c.rc = c.status_of_last()


def k124(c):
    c.open("vi fruit.txt")
    c.buf(FRUIT0)
    c.at(1, 1)


def k125(c):
    c.type(":1,$!sort\r")
    c.buf(sorted(FRUIT0))
    c.type(":wq\r")
    c.exits(0)
    c.file("fruit.txt", B(*sorted(FRUIT0)))


def k128(c):
    c.open("vi fruit.txt")
    c.type("2G")
    c.type("mm")
    c.type("5G")
    c.type("mn")
    c.type(":'m,'n!sort\r")
    want = ["pear", "apple", "banana", "cherry", "zebra", "melon"]
    c.buf(want)
    c.type(":wq\r")
    c.exits(0)
    out = c.shell("cat fruit.txt")
    c.res.eq(out, want, "cat fruit.txt")
    c.rc = c.status_of_last()


# =================================================================== the unseen world

def k129(c):
    c.open("vi Agenda.md")
    c.msg(r'"Agenda.md" \[dos\] 2L, 6B', "Vim's own CRLF note")
    c.buf(["a", "b"])
    c.screen_lacks("^M", "(Vim detected the dos format)")
    # the same file read as unix format shows the ^M the book describes
    c.type(":e! ++ff=unix\r")
    c.buf(["a^M", "b^M"], "as unix format every line ends in ^M")
    c.type(":q!\r")
    c.exits(0)
    c.file("Agenda.md", b"a\r\nb\r\n")


def k130(c):
    c.open("vi Agenda.md")
    c.msg(r'"Agenda.md" \[dos\]')
    c.type(":set ff=unix\r")
    c.type(":set ff?\r")
    c.msg(r"\s+fileformat=unix", ":set ff? says unix")
    c.type(":wq\r")
    c.exits(0)
    c.file("Agenda.md", b"a\nb\n")


def k131(c):
    c.open("vi tabs.txt")
    c.buf(["name    value", "        indented", "plain"], "tabs show as blanks to the next multiple of 8")
    c.type(":1,$s/\\t/    /g\r")
    c.buf(["name    value", "    indented", "plain"], "the tab of line 2 is four spaces now")
    c.type(":wq\r")
    c.exits(0)
    c.file("tabs.txt", b"name    value\n    indented\nplain\n")


def k132(c):                           # umbrella
    c.shell("printf 'name\\tvalue\\n\\tindented\\nplain\\n' > tabs.txt")
    c.file("tabs.txt", b"name\tvalue\n\tindented\nplain\n")
    out = c.shell('grep -c "$(printf \'\\t\')" tabs.txt')
    c.res.eq(out, ["2"], "first count: 2 lines hold a tab")
    c.open("vi tabs.txt")
    c.type(":1,$s/\\t/    /g\r")
    c.type(":wq\r")
    c.exits(0)                          # the row's status is the editor's; grep's own status is checked below
    out = c.shell('grep -c "$(printf \'\\t\')" tabs.txt')
    c.res.eq(out, ["0"], "second count: 0")
    c.res.eq(c.status_of_last(), 1, "grep -c exits 1 when no line matches")


def k135(c):
    c.open("vi tabs.txt")
    c.buf(["name    value", "        indented", "plain"])


def k136(c):
    c.type(":1,$s/\\t/    /g\r")
    c.buf(["name    value", "    indented", "plain"])
    c.type(":wq\r")
    c.exits(0)
    c.file("tabs.txt", b"name    value\n    indented\nplain\n")


def k139(c):
    before, after = "tabs.txt.before", "tabs.txt.after"
    c.sh("cp tabs.txt %s && printf 'name\\tvalue\\n\\tindented\\nplain\\n' > tabs.txt" % after)
    rc, out, err = c.sh("cat -A tabs.txt")
    c.res.eq((rc, out, err), (0, "name^Ivalue$\n^Iindented$\nplain$\n", ""), "cat -A before the edit shows ^I")
    c.sh("mv %s tabs.txt" % after)
    rc, out, err = c.sh("cat -A tabs.txt")
    c.res.eq((rc, out, err), (0, "name    value$\n    indented$\nplain$\n", ""), "cat -A after the edit shows blanks")
    c.rc = rc


# =================================================================== nano

def k142(c):
    c.shell("rm -f nano.txt")
    c.open("nano nano.txt", wait="nano")
    c.screen_has("GNU nano", "title bar")
    c.screen_has("[ New File ]")
    c.screen_has("^G Help")
    c.screen_has("^O Write Out")
    c.screen_has("^X Exit")
    c.type("hello")                     # no mode key: the text appears at once
    c.expect(lambda t: t.row(1) == "hello", "typed text on the first buffer row")
    c.expect(lambda t: "nano.txt *" in t.row(0), "title bar marks the buffer modified")
    c.type("\x18")                      # Ctrl-X
    c.screen_has("Save modified buffer?")
    c.type("n")
    c.exits(0, "nano")
    c.missing("nano.txt")


def k143(c):
    c.open("nano nano.txt", wait="nano")
    c.type("hello")
    c.type("\x0f")                      # Ctrl-O
    c.screen_has("File Name to Write: nano.txt")
    c.type("\r")
    c.screen_has("[ Wrote 1 line ]")
    c.file("nano.txt", b"hello\n")
    c.type("\x18")                      # Ctrl-X: saved, so it exits at once
    c.exits(0, "nano")
    c.file("nano.txt", b"hello\n")


def k144(c):
    c.open("nano notes.txt", wait="nano")
    c.expect(lambda t: t.row(1) == "line one", "nano shows the file's line")
    c.type("\x18")
    c.exits(0, "nano")
    c.file("notes.txt", b"line one\n")


# =================================================================== scenarios

SQL1 = "INSERT INTO options VALUES ('siteurl','http://www.mysite.com');"
SQL2 = "-- odd name wwwXmysiteYcom"
SQLD1 = "INSERT INTO options VALUES ('siteurl','http://dev.mysite.com');"
SQLD2 = "-- odd name dev.mysite.com"

SCENARIOS = [
    {"name": "insert-mode", "rows": [
        K("C-Step06-001", k001, cmd="vi insert.txt; i, hello, ESC, :wq, Enter"),
    ]},
    {"name": "command-me", "lessons": ["words", "quit"], "rows": [
        K("C-Step06-002", k002, cmd="vi pos.txt; 4l, 0, i, X, ESC, :wq, Enter"),
        K("C-Step06-003", k003, cmd="dw (vi dw.txt: 13|, dw, :wq)"),
        K("C-Step06-006", k006, cmd="3dw (vi 3dw.txt: 13|, dw, 3dw, :wq)"),
        K("C-Step06-008", k008, pre="rm -f word.txt",
          cmd="cd ~/practice; echo 'This is a word and so is this.' > word.txt; vi word.txt (13| dw :wq); cat word.txt"),
        R("C-Step06-009", cmd="cd ~/practice", out="", pwd="."),
        R("C-Step06-010", pre="rm -f word.txt", files=[("word.txt", SENT_FILE.encode())], out=""),
        K("C-Step06-011", k011, cmd="vi word.txt"),
        K("C-Step06-012", k012, cmd="13| dw :wq Enter"),
        R("C-Step06-013", out=L(WOAND)),
        R("C-Step06-014", out=L(WOAND)),
        K("C-Step06-015", k015, pre="printf '%s\\n' 'This is a word and so is this.' > word.txt",
          cmd="vi word.txt; 13| dw 3dw :wq Enter; cat word.txt"),
        K("C-Step06-016", k016, pre="printf '%s\\n' 'This is a word and so is this.' > word.txt",
          cmd="vi word.txt; 13| dw 3dw 3rx :wq Enter; cat word.txt"),
        R("C-Step06-017", pre="printf '%s\\n' 'This is a word and so is this.' > word.txt",
          cmd="printf '%s\\n' 'normal! 13|dw' 'wq' | vim -u NONE -N -es word.txt", out="",
          files=[("word.txt", L(WOAND).encode())]),
        K("C-Step06-018", k018, pre="printf '%s\\n' 'This is a woand so is this.' > word.txt", cmd="vi word.txt; :q Enter"),
        K("C-Step06-019", k019, cmd="rw (vi rw.txt: 13|, rw, :wq)"),
        K("C-Step06-020", k020, cmd="cw (vi cw.txt: 11|, cw, text, ESC, :wq)"),
        K("C-Step06-021", k021, cmd="3rx (vi rx.txt: 13|, 3rx, :wq)"),
        K("C-Step06-024", k024, cmd=":q and Enter (vi q.txt)"),
        K("C-Step06-025", k025, lesson="quit", cmd=":w and Enter (vi q.txt, x)"),
        K("C-Step06-026", k026, lesson="quit", cmd=":wq and Enter (vi q.txt, x)"),
        K("C-Step06-027", k027, cmd="u (vi undo.txt: x, jx, jx, u, x, 3u)"),
        K("C-Step06-028", k028, cmd="x (vi q2.txt), :q! and Enter"),
        K("C-Step06-029", k029, pre="printf '%s\\n' 'This is a word and so is this.' > word.txt",
          cmd="view word.txt, x, :w and Enter, :q! and Enter"),
        K("C-Step06-030", k030, cmd="vi arrow.txt; o, This is a new line, Up arrow x5, ESC, u, :q!"),
    ]},
    {"name": "moving", "lessons": ["move"], "rows": [
        K("C-Step06-032", k032, cmd="0 (vi move.txt: $, 0)"),
        K("C-Step06-033", k033, cmd="$ (vi move.txt)"),
        K("C-Step06-034", k034, cmd="w and 3w (vi move.txt)"),
        K("C-Step06-035", k035, cmd="b (vi move.txt)"),
        K("C-Step06-036", k036, cmd="G (vi move.txt)"),
        K("C-Step06-037", k037, cmd=":0 and Enter (vi move.txt)"),
        K("C-Step06-038", k038, cmd="/foo and Enter (vi move.txt)"),
        K("C-Step06-039", k039, cmd="?foo and Enter (vi move.txt)"),
        K("C-Step06-040", k040, cmd="n (vi move.txt; /foo and Enter first)"),
        K("C-Step06-041", k041, pre="rm -f move.txt",
          cmd="printf ... > move.txt; vi move.txt ($ 0 3w b G :0 /foo n ?foo :q); cat move.txt"),
        R("C-Step06-042", files=[("move.txt", B(*MOVE))], out=""),
        K("C-Step06-043", k043, cmd="vi move.txt"),
        K("C-Step06-044", k044, cmd="$, 0, 3w, b, G, :0 and Enter, /foo and Enter, n, ?foo and Enter, :q and Enter"),
        K("C-Step06-045", k045, cmd="Ctrl-G (0x07) after each move (vi move.txt)"),
        K("C-Step06-046", k046, cmd="3w, b, G, :0 and Enter, /foo and Enter, n, ?foo and Enter (vi move.txt)"),
        K("C-Step06-047", k047, cmd="2w then $ (vi move.txt)"),
        R("C-Step06-048", out=L(*MOVE)),
    ]},
    {"name": "insert-keys", "lessons": ["insert"], "rows": [
        K("C-Step06-049", k049, cmd="ESC (vi ins.txt: 6l, i, ZZ, ESC, x)"),
        K("C-Step06-050", ins_row("iX", "i", ["alpha Xbeta", "gamma delta"]), lesson="insert", cmd="iX then ESC then :wq (vi ins.txt, 6l first)"),
        K("C-Step06-051", ins_row("IX", "I", ["Xalpha beta", "gamma delta"]), lesson="insert", cmd="IX then ESC then :wq (vi ins.txt, 6l first)"),
        K("C-Step06-052", ins_row("AX", "A", ["alpha betaX", "gamma delta"]), lesson="insert", cmd="AX then ESC then :wq (vi ins.txt, 6l first)"),
        K("C-Step06-053", ins_row("oX", "o", ["alpha beta", "X", "gamma delta"]), lesson="insert", cmd="oX then ESC then :wq (vi ins.txt, 6l first)"),
        K("C-Step06-054", ins_row("OX", "O", ["X", "alpha beta", "gamma delta"]), lesson="insert", cmd="OX then ESC then :wq (vi ins.txt, 6l first)"),
    ]},
    {"name": "cut-paste", "lessons": ["registers", "lines"], "rows": [
        K("C-Step06-055", k055, cmd="dd (vi dd.txt: 2G, dd)"),
        K("C-Step06-058", k058, cmd="P (vi dd.txt, after dd)"),
        K("C-Step06-060", k060, cmd="yy then p (vi p.txt; :wq)"),
        K("C-Step06-061", k061, cmd="3dd then p (vi d3.txt; :wq)"),
        K("C-Step06-062", k062, cmd="5yw then P (vi y5.txt; :wq)"),
        K("C-Step06-063", k063, pre="rm -f lines.txt",
          cmd="printf ... > lines.txt; vi lines.txt (2G dd P :wq); cat lines.txt"),
        R("C-Step06-064", files=[("lines.txt", B(SENT, "This is a new line."))], out=""),
        K("C-Step06-065", k065, cmd="vi lines.txt"),
        K("C-Step06-066", k066, cmd="2G, dd, P, then :wq and Enter"),
        R("C-Step06-067", out=L("This is a new line.", SENT)),
        R("C-Step06-068", out=L("This is a new line.", SENT)),
        K("C-Step06-069", k069, cmd="vi lines.txt; yy, p, :wq and Enter; cat lines.txt"),
    ]},
    {"name": "substitute", "lessons": ["this", "template", "anchors", "marks", "fruit"], "rows": [
        K("C-Step06-072", k072, cmd=":1,$s/this/that/ then Enter (vi this.txt)"),
        K("C-Step06-074", k074, cmd="u (vi this.txt)"),
        K("C-Step06-075", k075, cmd=":1,$s/this/that/i then Enter (vi this.txt)"),
        K("C-Step06-077", k077, cmd="u (vi this.txt)"),
        K("C-Step06-078", k078, cmd=":1,$s/this/that/gi then Enter (vi this.txt)"),
        K("C-Step06-080", k080, cmd=":1,$s/from/to/gi then Enter (vi gen.txt: from, to filled in)"),
        K("C-Step06-081", k081, pre="rm -f this.txt",
          cmd="printf ... > this.txt; vi this.txt (three substitutes with u between, :wq); cat this.txt"),
        R("C-Step06-082", files=[("this.txt", B(*THIS))], out=""),
        K("C-Step06-083", k083, cmd="vi this.txt"),
        K("C-Step06-084", k084, cmd=":1,$s/this/that/ Enter, u, :1,$s/this/that/i Enter, u, :1,$s/this/that/gi Enter, :wq Enter"),
        R("C-Step06-085", out=L(*FINALLY)),
        R("C-Step06-086", out=L(*FINALLY), has=["that and thus\n"]),
        K("C-Step06-087", k087, pre=PRINTF_THIS, cmd="vi this.txt; :%s/this/that/gi Enter; :wq Enter; cat this.txt"),
        K("C-Step06-088", k088, pre=PRINTF_THIS, cmd=":0,$s/this/that/gi Enter (vi this.txt)"),
        K("C-Step06-090", k090, pre=PRINTF_THIS, cmd=":%s/this/that/ Enter (vi this.txt)"),
        K("C-Step06-092", k092, cmd=":1,$s/^t/T/ then Enter (vi anchors.txt)"),
        K("C-Step06-094", k094, cmd=":1,$s/that$/that./ then Enter (vi anchors.txt)"),
        K("C-Step06-096", k096, cmd=":1,$s/\\([^.]$\\)/\\1,/ then Enter (vi anchors.txt)"),
        K("C-Step06-099", k099, pre="rm -f anchors.txt",
          cmd="printf ... > anchors.txt; vi anchors.txt (the three substitutes, :wq); cat anchors.txt"),
        R("C-Step06-100", files=[("anchors.txt", B(*ANCH0))], out=""),
        K("C-Step06-101", k101, cmd="vi anchors.txt"),
        K("C-Step06-102", k102, cmd=":1,$s/^t/T/ Enter, :1,$s/that$/that./ Enter, :1,$s/\\([^.]$\\)/\\1,/ Enter, :wq Enter"),
        R("C-Step06-103", out=L(*ANCH3)),
        R("C-Step06-104", out=L(*ANCH3)),
        K("C-Step06-105", k105, cmd="vi anchors.txt; :1,$s/\\([^.]$\\)/\\1,/ Enter; :wq Enter; cat anchors.txt"),
        K("C-Step06-107", k107, cmd="mm on line 1 (vi marks.txt)"),
        K("C-Step06-108", k108, cmd="3G then mn (vi marks.txt)"),
        K("C-Step06-109", k109, cmd=":'m,'ns/This/That/ then Enter (vi marks.txt)"),
        K("C-Step06-110", k110, pre=PRINTF_MARKS, cmd=":1,3s/This/That/ Enter (vi marks.txt)"),
        K("C-Step06-111", k111, pre="rm -f marks.txt",
          cmd="printf ... > marks.txt; vi marks.txt (mm 3G mn :'m,'ns/This/That/ :wq); cat marks.txt"),
        R("C-Step06-112", files=[("marks.txt", B(*MARKS0))], out=""),
        K("C-Step06-113", k113, cmd="vi marks.txt"),
        K("C-Step06-114", k114, cmd="mm, 3G, mn, :'m,'ns/This/That/ Enter, :wq Enter"),
        R("C-Step06-115", out=L(*MARKS1)),
        R("C-Step06-116", out=L(*MARKS1)),
        K("C-Step06-117", k117, pre=PRINTF_MARKS, cmd="recreate marks.txt; vi marks.txt; :1,3s/This/That/ Enter; :wq Enter; cat marks.txt"),
        K("C-Step06-119", k119, cmd=":1,$!sort then Enter (vi fruit.txt)"),
        K("C-Step06-120", k120, cmd=":'m,'n!sort then Enter (vi fruit.txt: 2G mm 5G mn first)"),
        K("C-Step06-122", k122, pre="rm -f fruit.txt",
          cmd="printf ... > fruit.txt; vi fruit.txt (:1,$!sort :wq); cat fruit.txt"),
        R("C-Step06-123", files=[("fruit.txt", B(*FRUIT0))], out=""),
        K("C-Step06-124", k124, cmd="vi fruit.txt"),
        K("C-Step06-125", k125, cmd=":1,$!sort Enter, :wq Enter"),
        R("C-Step06-126", out=L(*sorted(FRUIT0))),
        R("C-Step06-127", out=L(*sorted(FRUIT0))),
        K("C-Step06-128", k128, pre=PRINTF_FRUIT, cmd="recreate fruit.txt unsorted; vi fruit.txt; 2G mm 5G mn; :'m,'n!sort Enter; :wq; cat fruit.txt"),
    ]},
    {"name": "unseen-world", "lessons": ["crlf", "tabs"], "rows": [
        K("C-Step06-129", k129, cmd="vi Agenda.md (a CRLF file)"),
        K("C-Step06-130", k130, cmd=":set ff=unix then Enter, :wq Enter (vi Agenda.md)"),
        K("C-Step06-131", k131, cmd=":1,$s/\\t/    /g then Enter (vi tabs.txt)"),
        K("C-Step06-132", k132, pre="rm -f tabs.txt",
          cmd="printf ... > tabs.txt; grep -c ...; vi tabs.txt (:1,$s/\\t/    /g :wq); grep -c ..."),
        R("C-Step06-133", pre="rm -f tabs.txt", files=[("tabs.txt", b"name\tvalue\n\tindented\nplain\n")], out=""),
        R("C-Step06-134", out="2\n"),
        K("C-Step06-135", k135, cmd="vi tabs.txt"),
        K("C-Step06-136", k136, cmd=":1,$s/\\t/    /g Enter, :wq Enter"),
        R("C-Step06-137", st=1, out="0\n", diag="grep -c prints 0 and exits 1: no line matched, stderr empty"),
        R("C-Step06-138", cmd="grep -c \"$(printf '\\t')\" tabs.txt", st=1, out="0\n"),
        K("C-Step06-139", k139, cmd="cat -A tabs.txt (before the vi edit and after it)"),
    ]},
    {"name": "nano", "lessons": ["notes"], "rows": [
        K("C-Step06-142", k142, cmd="nano nano.txt; hello; Ctrl-X, n"),
        K("C-Step06-143", k143, cmd="Ctrl-O (0x0f), Enter, Ctrl-X (nano nano.txt)"),
        K("C-Step06-144", k144, cmd="nano notes.txt, then Ctrl-X"),
    ]},
    {"name": "sed", "lessons": ["sql"], "rows": [
        R("C-Step06-145", out="", files=[("devbak.sql", B(SQLD1, SQLD2))]),
        R("C-Step06-146", cmd=(
            "printf '%s\\n' \"INSERT INTO options VALUES ('siteurl','http://www.mysite.com');\" \"-- odd name wwwXmysiteYcom\" > mysqlbak.sql\n"
            "cat mysqlbak.sql | sed 's/www.mysite.com/dev.mysite.com/g' > devbak.sql\n"
            "cat devbak.sql"), pre="rm -f mysqlbak.sql devbak.sql", out=L(SQLD1, SQLD2)),
        R("C-Step06-147", pre="rm -f mysqlbak.sql devbak.sql", files=[("mysqlbak.sql", B(SQL1, SQL2))], out=""),
        R("C-Step06-148", out="", files=[("devbak.sql", B(SQLD1, SQLD2)), ("mysqlbak.sql", B(SQL1, SQL2))]),
        R("C-Step06-149", out=L(SQLD1, SQLD2)),
        R("C-Step06-150", cmd="cat devbak.sql; cat mysqlbak.sql", out=L(SQLD1, SQLD2, SQL1, SQL2)),
        R("C-Step06-151", cmd="sed 's/www\\.mysite\\.com/dev.mysite.com/g' mysqlbak.sql",
          out=L(SQLD1, SQL2), files=[("mysqlbak.sql", B(SQL1, SQL2))]),
    ]},
]
