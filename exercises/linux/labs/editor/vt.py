"""Terminal driver of the editor lab. Run me when: runner.py or scenarios.py import it.

A real pseudo-terminal runs the reader's login Bash (`bash -l`, as learner, TERM=xterm-256color,
24 rows by 80 columns, the reader's ~/.bashrc and the image's /etc/vim/vimrc). Everything the
program prints is fed to a terminal emulator (pyte), so a test reads the SCREEN (rows, cursor,
status line) exactly as the reader sees it, never raw escape sequences. Keys are sent a few
characters at a time with a short pause, the way a person types, and every wait is a bounded poll
of the screen.

Documented method:
  * pyte.Screen(80, 24) with pyte.ByteStream is the screen model. Answers to the terminal queries
    that pyte supports (cursor position report, device attributes) are written back to the program.
  * `Term.wait(pred)` polls the screen until `pred(term)` is true or the time runs out
    (False on timeout; the caller turns it into a failed assertion).
  * `Term.send(text)` types text with `PACE` seconds between small chunks. Special keys are
    given as the bytes the terminal would send: ESC, ENTER, UP, CTRL_G ...
"""
import os
import re
import select
import time

import pexpect
import pyte

ESC = "\x1b"
ENTER = "\r"
UP = "\x1b[A"          # what xterm sends for the up arrow in normal cursor mode (terminfo kcuu1 is \EOA)
UP_APP = "\x1bOA"      # application cursor mode: what vim's terminfo entry for xterm-256color expects
CTRL_G = "\x07"
CTRL_O = "\x0f"
CTRL_X = "\x18"
CTRL_D = "\x04"
CTRL_L = "\x0c"

ALT = re.compile(rb"\x1b\[\?(?:1049|1047|47)([hl])")
ROWS, COLS = 24, 80
PACE = 0.03            # seconds between key chunks
CHUNK = 4              # characters typed together


class TolerantScreen(pyte.Screen):
    """pyte.Screen that ignores the `private` flag of sequences it has no private form for
    (Vim sends a few, for example `CSI ? 4 m`); the screen content is unaffected."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        for name in set(pyte.Stream.csi.values()) | set(pyte.Stream.escape.values()):
            fn = getattr(self, name, None)
            if fn is None:
                continue
            setattr(self, name, self._tolerant(fn))

    @staticmethod
    def _tolerant(fn):
        def call(*args, **kw):
            try:
                return fn(*args, **kw)
            except TypeError:
                kw.pop("private", None)
                return fn(*args, **kw)
        return call


class Term:
    def __init__(self, argv, cwd, env, rows=ROWS, cols=COLS):
        self.rows, self.cols = rows, cols
        self.main = self._new_screen()
        self.alt = None
        self.raw = b""
        self.child = pexpect.spawn(argv[0], argv[1:], env=env, cwd=cwd, dimensions=(rows, cols), timeout=5)
        self.child.delaybeforesend = 0

    def _new_screen(self):
        scr = TolerantScreen(self.cols, self.rows)
        scr.write_process_input = self._answer
        scr.stream = pyte.ByteStream(scr)
        return scr

    @property
    def screen(self):
        return self.alt if self.alt is not None else self.main

    def _feed(self, data):
        """Feed bytes to the emulator. The alternate screen (`CSI ? 1049 h`, which Vim and nano
        use) is a second screen model, so after the editor exits the shell's own screen is back."""
        pos = 0
        for m in ALT.finditer(data):
            self.screen.stream.feed(data[pos:m.start()])
            self.alt = self._new_screen() if m.group(1) == b"h" else None
            pos = m.end()
        self.screen.stream.feed(data[pos:])

    def _answer(self, data):
        try:
            self.child.send(data)
        except OSError:
            pass

    # ---- reading -----------------------------------------------------------------------
    def pump(self, quiet=0.15, limit=2.0):
        """Read what the program printed until it has been quiet for `quiet` seconds."""
        fd = self.child.child_fd
        end = time.time() + limit
        last = time.time()
        while time.time() < end and time.time() - last < quiet:
            r, _, _ = select.select([fd], [], [], 0.05)
            if not r:
                continue
            try:
                data = os.read(fd, 65536)
            except OSError:
                return
            if not data:
                return
            self.raw += data
            self._feed(data)
            last = time.time()

    def lines(self):
        return [l.rstrip() for l in self.screen.display]

    def text(self):
        return "\n".join(self.lines())

    def row(self, n):
        """Screen row n (0-based; negative counts from the bottom)."""
        return self.lines()[n]

    def status(self):
        """The bottom row: Vim's command/status line."""
        return self.lines()[-1]

    def cursor(self):
        """(row, column), both 0-based, on the screen."""
        return self.screen.cursor.y, self.screen.cursor.x

    def at_prompt(self, prompt):
        """The shell is idle: the editor's screen is gone and the cursor sits right after `PROMPT `."""
        if self.alt is not None:
            return False
        y, x = self.cursor()
        return self.lines()[y] == prompt and x == len(prompt) + 1

    def output_after(self, cmdtext, prompt):
        """Output lines of the last shell command: below the (possibly wrapped) command line, above the new prompt."""
        L = self.lines()
        i = self.cursor()[0]
        j = i - 1
        while j >= 0 and not L[j].startswith(prompt + " ") and L[j] != prompt:
            j -= 1
        if j < 0:
            return L[:i]
        wrapped = max(1, -(-len(cmdtext) // self.cols))
        return L[j + wrapped:i]

    def wait(self, pred, timeout=6.0, quiet=0.08):
        """Poll the screen until `pred(self)` holds. False on time-out (the caller fails its assertion)."""
        end = time.time() + timeout
        self.pump(quiet=0.02, limit=0.3)
        while True:
            try:
                if pred(self):
                    return True
            except Exception:
                pass
            if time.time() >= end:
                return False
            self.pump(quiet=quiet, limit=0.5)

    def wait_text(self, s, timeout=6.0):
        return self.wait(lambda t: s in t.text(), timeout)

    def wait_status(self, rx, timeout=6.0):
        return self.wait(lambda t: re.search(rx, t.status()) is not None, timeout)

    # ---- typing ------------------------------------------------------------------------
    def send(self, text, pace=PACE):
        i = 0
        while i < len(text):
            if text[i] == ESC and text[i + 1:i + 2] in ("[", "O"):   # keep an escape sequence whole
                j = i + 3
                chunk = text[i:j]
            else:
                chunk = text[i:i + CHUNK]
                if ESC in chunk[1:]:
                    chunk = chunk[:chunk.index(ESC, 1)]
                j = i + len(chunk)
            self.child.send(chunk)
            time.sleep(0.35 if chunk == ESC else pace)   # a lone ESC: let Vim see it is not an Alt/escape sequence
            self.pump(quiet=0.02, limit=0.3)
            i = j
        self.pump(quiet=0.08, limit=1.0)

    def key(self, text):
        """Send keys and let the screen settle."""
        self.send(text)

    def up(self):
        """The up arrow as the terminal sends it: `ESC O A` once the program has switched the
        terminal to application cursor mode (DECCKM, which Vim does on start-up), else `ESC [ A`."""
        app = (1 << 5) in self.screen.mode
        self.send(UP_APP if app else UP)

    def close(self):
        try:
            self.child.close(force=True)
        except Exception:
            pass
