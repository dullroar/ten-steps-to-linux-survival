# Editor lab (Step 6 `vi`, `view`, `nano`, `sed`)

Replay of the 151-row catalog `exercises/linux/coverage/catalog/editor.tsv` in the reader image
(contract: `exercises/linux/env/CONTRACT.md`). No services, no peers, no `runtime.conf` (no capability,
sysctl or tmpfs grant), no root: every command runs as `learner` with an empty capability set.

Run: `bash exercises/linux/env/docker.sh check editor`.

## Files

| File | Purpose |
| --- | --- |
| `replay.sh` | Entry point; starts `runner.py`. |
| `runner.py` | Resets the practice root, applies lessons, runs each scenario's rows, writes the report. |
| `scenarios.py` | The scenario table: catalog ID, printed command or keys, assertions. Editor rows are small functions (`k012` ...) of a context `c`. |
| `vt.py` | The terminal driver (below). |
| `prepare.sh` | The lessons (below). The reader runs the same script as `lab prepare editor [LESSON]`. |
| `packages.txt` | `python3-pyte`, the terminal emulator used by `vt.py` (in the common image). |

## How an editor row runs

* A real pseudo-terminal runs the reader's **login Bash** (`bash -l` as `learner`, `~/.bashrc`, prompt
  `learner@lab:~/practice$`), `TERM=xterm-256color`, **24 rows by 80 columns**. The row types the printed
  command (`vi word.txt`, `view word.txt`, `nano nano.txt`) at that prompt and then the printed keys, in chunks
  of four characters with a 30 ms pause (a lone `ESC` is followed by 350 ms so that Vim does not read it as the
  start of an escape sequence).
* Everything the program writes goes through a **pyte** screen model (`vt.py`). Vim and nano use the alternate
  screen, so it is a second model that disappears when the editor exits, as on a real terminal. The up arrow is
  sent as the terminal sends it: `ESC O A` once the program has switched on application cursor mode (Vim does),
  else `ESC [ A`. Unknown private-mode sequences are ignored (they do not change what is on the screen).
* Assertions read the **screen** (buffer rows, `~` filler, the ruler `line,col`, the terminal cursor cell, the
  `-- INSERT --` indicator, the message line: `E37`, `E45`, `W10`, `[dos]`, `3 lines --33%--`, `4 lines filtered`),
  the **file bytes** on disk after a write, and the editor's **exit status** (`echo rc=$?` typed at the prompt).
  Every wait is a bounded poll of the screen.
* A row whose keys leave the editor open (for example `vi move.txt` in row 043 and the keys of row 044, or
  the substitute rows 072 to 078 that share one buffer so that `u` has something to undo) finishes when the
  session ends. Its observed status is the exit status of the editor session its keys ran in.
* Umbrella rows (the "Try it" markers) run the printed fence at the prompt: the shell commands and the editor
  keys, then `cat`. The single-command rows after them run again on their own.
* Plain rows (`printf`, `cat`, `grep`, `sed`, `cd`) run the printed command from the chapter in one persistent
  non-PTY learner Bash, with stdout, stderr and status captured separately.
* A batch Ex run (`vim -u NONE -N -es`, row 017) is additional evidence only; every `keys` row also ran in a real
  interactive session.

## The reader's `vi`

`vi` is `vim.basic` 9.1 (Debian/Ubuntu package `vim`, update-alternatives link `vi`, also `view`, `ex`). There is
no `~/.vimrc`. Vim reads `/etc/vim/vimrc`, which loads `debian.vim` and then `defaults.vim` (`:scriptnames`
lists them). Pinned consequences, asserted by the rows that depend on them:

* `nocompatible`, `ruler` (line,column is always on the bottom line), `showcmd`, `incsearch`, `ttimeout`.
* `fileformats=unix,dos`: a CRLF file is detected and the message line reads `"Agenda.md" [dos] 2L, 6B`; no
  `^M` is on screen (`:e! ++ff=unix` shows them).
* Arrow keys work in insert mode (the terminal's application-mode sequences are in terminfo).
* `defaults.vim` jumps to the cursor position stored in `~/.viminfo` when a file is reopened. The runner removes
  `~/.viminfo` before an editor row unless a session is still open, so a row whose start state is a first open
  starts at line 1. A reader who reopens a file is put where they left it (`13|` is an absolute column, so the
  Step 6 examples are not affected).

## Scenarios and lessons

| Scenario | Rows | Start |
| --- | --- | --- |
| `insert-mode` | 001 | fresh root; no `insert.txt` |
| `command-me` | 002-030 | lessons `words`, `quit`; `word.txt` made by the rows |
| `moving` | 032-048 | lesson `move` |
| `insert-keys` | 049-054 | lesson `insert` (repeated before each row) |
| `cut-paste` | 055-069 | lessons `registers`, `lines` |
| `substitute` | 072-128 | lessons `this`, `template`, `anchors`, `marks`, `fruit`; files restored by the printed `printf` |
| `unseen-world` | 129-139 | lessons `crlf`, `tabs` |
| `nano` | 142-144 | lesson `notes` |
| `sed` | 145-151 | lesson `sql` |

Lessons (`lab prepare editor LESSON`, safe to repeat, in `~/practice`; each header in `prepare.sh` gives the exact
files): `words`, `word`, `quit`, `insert`, `registers`, `move`, `lines`, `this`, `template`, `anchors`, `marks`,
`fruit`, `crlf` (`Agenda.md`, bytes `a CR LF b CR LF`), `tabs`, `notes`, `sql`.

## Adaptations and book edits (spec R3)

Each is a one-sentence edit in `Step06.md` without a change of line count.

* **`:q` "quits without saving" (rows 024-026).** Original: "To quit without saving enter `:q`." Reproduced:
  `vi q.txt`, `x`, `:q` shows `E37: No write since last change (add ! to override)` and the buffer stays open;
  `:q!` quits (row 024 asserts all three). Now: "To quit enter `:q` (with unsaved changes `vi` refuses, `E37`; see
  `:q!` below)"; the index entry reads "quit".
* **`view` is "protected" (row 029).** Original: "...`view`, the alias for `vi` invoked in read-only mode."
  Reproduced: `view word.txt` shows `[readonly]`, `x` changes the buffer with `W10: Warning: Changing a readonly
  file`, `:w` fails with `E45: 'readonly' option is set (add ! to override)`, `:q!` leaves the file unchanged.
  Added: "`view` still lets you type changes into the buffer, with a warning; it refuses to write them back, `E45`,
  until you add `!`."
* **Arrow keys in insert mode (row 030).** Original: "yielding this:" with five `A` lines (Cygwin). Reproduced
  with `ESC O A` sent five times in insert mode: the cursor moves up (it stops on line 1), the buffer stays
  `This is a word and so is this.` and `This is a new line`, no `A` line; `ESC`, `u` removes the new line.
  Added: "(an old terminal; in `vim` today the arrow just moves the cursor and no `A` appears)".
* **`Ctrl-G` (rows 045).** Original: "to see the line number and column." Reproduced: `Ctrl-G` prints
  `"move.txt" 3 lines --33%--`; the line and column are the ruler, always on. Now: "to see the file name and how far
  down you are (the line and column are always at the bottom right)".
* **`[dos format]` (row 129).** Original: `"Agenda.md" [dos format] 16 lines, 1692 characters`. Reproduced: Vim 9.1 writes
  `"Agenda.md" [dos] 2L, 6B` and hides the `^M`. Added to the CRLF paragraph a note giving today's wording.
* **`grep -c` prints 0 and exits 1 (rows 137, 138).** Added: "(`grep` exits with status 1 for the count `0`, because no
  line matched.)" Row 137 is the `error` row (status 1, stdout `0`, stderr empty); row 138 asserts the same output.
* **"The cursor starts on the `T`" (rows 011, 012).** A reopened file starts where it was left (`~/.viminfo`). Added a
  parenthesis saying that `13|` is an absolute column.
* **`nano` 2.2.6 picture (row 142).** The image has nano 7.2: `^G Help`, `^O Write Out`, `[ New File ]`, a `Save modified
  buffer?` prompt on `^X`, `[ Wrote 1 line ]` after `^O`. One sentence names the version difference.
* **`3dw` (rows 006, 016).** The book's `3dw` and `3rx` examples start from the buffer after `dw`
  (`This is a wo|and so is this.`); on the original sentence `3dw` gives `This is a wois this.`. The replay starts from the
  state the book draws: `13|`, `dw`, `3dw`. Catalog start state and observable corrected (no book change).
* **Substitution count messages (rows 072, 131).** `report` is 2, so a substitution of at most 2 lines prints no
  count (the message line shows the typed command); `5 substitutions on 5 lines`, `7 substitutions on 5 lines`,
  `4 substitutions on 3 lines`, `6 lines filtered` and `4 lines filtered` are asserted where they appear.

## Known limits

* Catalog row `C-Step06-033` has `action` `$`. `coverage/check.py` splits an action at `$`, so the action has no word
  and no command can be "related" to it; `check.py results` reports this row as unrelated whatever the replay runs
  (the replay asserts `$` jumps to line 1 column 30). The orchestrator must decide (a catalog `action` edit is outside
  the allowed shard edits).
