# Search lab (Step 3 `find`, Step 4 `grep`, Step 5 pipes and redirection)

Replay of the 190-row catalog `exercises/linux/coverage/catalog/search.tsv` in the reader image
(contract: `exercises/linux/env/CONTRACT.md`). No services, no peers, no packages, no `runtime.conf`
(no capability, sysctl or tmpfs grant), no root: every command runs as `learner` with an empty
capability set. The image's GNU findutils 4.9.0, GNU grep 3.11 and mawk run as they are.

Run: `bash exercises/linux/env/docker.sh check search`.

## Files

| File | Purpose |
| --- | --- |
| `replay.sh` | Entry point; starts `runner.py`. |
| `runner.py` | Resets the practice root, applies lessons, opens one persistent learner Bash for each scenario, runs each row, writes the report. |
| `scenarios.py` | The scenario table: catalog ID, command source, start directory, expected status, assertions. |
| `prepare.sh` | The lessons (below). The reader runs the same script as `lab prepare search [LESSON]`. |

## How a row runs

* One scenario is one fresh practice root (`workspace.sh reset`: `Foo`, `Invoices`), optional lessons, and one
  persistent Bash session as `learner` (clean environment, `LANG=en_US.UTF-8`, no startup files).
  Rows run in catalog order, so `cd`, files and logs carry from row to row as at the reader's prompt.
* For a row whose locator is a command line (`#cmd`), the runner reads the command from the chapter in
  `/book` at that line and runs that text. For a Try it, Check, Variation or prose row, the table or the
  catalog `action` gives the command. A Try it umbrella row runs the printed lines of the fence as one list
  (`block=`).
* Stdout, stderr and the exit status are captured separately. Stderr must be empty unless the row names its
  content. After the command, probes (`cat`, `wc`, `stat`, `ls` in a subshell) prove the file or state change.
  The working directory is checked before and after where the row moves it.
* Silent positioning (`cwd=`, `pre=`, `post=`) puts the session in the start state the row's `start_state`
  names (for example `echo Hello, world > hw` before the `cat < hw` row, which follows the Hello, world fence
  but not the later Try it that rewrote `hw`) and removes what an umbrella row built. These steps are not rows.
* Step 5, row 1 (`cat`, two lines, Ctrl-D) runs on a real PTY through `pexpect`: the reader's `bash -i` with
  `~/.bashrc` and `TERM=xterm`. The screen shows each typed line twice and `cat` exits with status 0. The same
  two lines through a pipe give exactly two stdout lines.

## Scenarios and lessons

| Scenario | Rows | Start |
| --- | --- | --- |
| `find-lab` | Step03 001-030 and 034-045 | fresh root; `Foo`, then `Foo/Lab` and `Foo/Lab/lab` as the book's `cd` trail leaves them |
| `find-report` | Step03 031-033 | lesson `scratch` |
| `grep-first` | Step04 001-005 | lesson `scratch` |
| `grep-demo` | Step04 006-019 | fresh root (`grepdemo`) |
| `grep-invoices-listing` | Step04 022 | lesson `invoices` |
| `grep-invoices` | Step04 023-051 | fresh root; `invoices` built by row 025 and consumed by the rows after it |
| `grep-recursive` | Step04 052 and 056-083 | lesson `filecheckers`; `pdfinfo.log` built, appended and truncated in order |
| `grep-awk` | Step04 084-093 | lesson `invoices`; reads the real `/etc/passwd` |
| `stdin` | Step05 001-004 | fresh root |
| `redirect` | Step05 005-034 | fresh root; `hw`, then `data`, the log files and the `/tmp` logs in order |
| `append` | Step05 055, 035-040 | fresh root; row 055 makes `scratch` |
| `pipeline` | Step05 041-048 | lesson `chain` |
| `tee` | Step05 050, 051, 049, 052-054 | lesson `scratch` |

Lessons (`lab prepare search LESSON`, safe to repeat, in `~/practice`):

| Lesson | Gives |
| --- | --- |
| `scratch` | an empty `scratch/` (the book's "empty scratch directory" for `touch a b c`) |
| `invoices` | `invoices`: the 11 sorted lines of `Invoices/*` (what `cat Invoices/* \| sort > invoices` builds) |
| `filecheckers` | `FileCheckers/` with `otschecker`, `pdfchecker` and `README.md` (the Step 4 Try it tree, which the author's recursive `grep` fence needs before the Try it builds it) |
| `chain` | `scratch/` with `a.txt`, `b.txt` and the stub `mycmd` (the Step 5 pipeline needs them before the Try it that makes them) |

Rows that make the same files (for example `mkdir -p FileCheckers` and the three `echo` rows) remove the
lesson's copy first (`pre=`), so the printed command is what creates the state.

## Adaptations and book edits

* **Step05 Try it, `find . -type f -name '[ab]'` prints 2 and then 4.** Original: "Go to your practice
  directory and run `echo This is a > a` ...". Reproduced: in `~/practice` after Steps 2 to 5 the `find` also
  matches `Foo/a`, `Foo/b`, `grepdemo/a`, `grepdemo/b`, `data/a` and `data/b`, so the counts are not 2 and 4.
  Change: "Make an empty scratch directory with `mkdir scratch && cd scratch`, so that the `a` and `b` of `Foo`,
  `grepdemo` and `data` do not match." New catalog row `C-Step05-055` binds that command; row 035's start
  state and anchor follow the new text. The replay runs the printed `mkdir scratch && cd scratch`.
* **`cat *.txt` and `passwd.txt`.** Step 4 leaves `passwd.txt` in `~/practice`; the Step 5 pipeline would read its
  two lines too. No book change: the replay starts the pipeline rows in the `chain` lesson directory
  (`scratch/`), where only `a.txt` and `b.txt` exist. The claim of the Try it (backslashes become slashes, then
  `mycmd` prints each line) stays true in `~/practice`, with two more lines.
* **CIFS `find` (rows 010, 021).** The book says it will not work on Linux. Run as printed from `~/practice`:
  `find: ‘logchecker.csv’: No such file or directory`, status 1 (GNU find checks `-newer logchecker.csv`
  before it looks at the path). The working form is the `Lab` stand-in (row 017).
* **`find . -exec cat \{\} \;` (rows 016, 018, 020, 022 ...).** Run as printed, stderr has the two `cat: ...: Is a
  directory` lines and `find` itself exits 0 (an `-exec` that fails does not change `find`'s status).
* **Row 026 (`find logs -name *.dat`).** The catalog guessed a Usage line. GNU find 4.9.0 prints two lines: ``paths
  must precede expression: `other.dat'`` and ``possible unquoted pattern after predicate `-name'?``; status 1.
* **No-match greps** (rows 014, 029, 035): the status is grep's own 1, stdout and stderr are empty (row 014
  prints `0` for `-c`).
* **`/etc/passwd`** (rows 084, 093): the first eleven accounts of the pinned Ubuntu base are asserted exactly,
  the rest by format and by one output line per record.
* **Locale.** The reader's `LANG=en_US.UTF-8` is kept, so `sort` and `ls` order are the reader's (all asserted
  orders are the same in the C locale).
* **Catalog bindings.** The 65 rows that carried a `legacy:` binding are now bound to the scenario that ran them
  (`search/...`): the report's scenario must equal the binding, and the replay runs those commands itself with
  stronger assertions. The legacy verifier groups (`find`, `grep`, `pipes`) still run in the image.
