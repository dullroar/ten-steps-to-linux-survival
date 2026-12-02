# Lab: operations (Step08.md, Step09.md)

Run me when: you work on the processes, `/proc`, logs and help chapters (`Step08.md`, `Step09.md`), their lessons or their replay.

The lab makes every Linux example of the two chapters run at the reader's prompt and proves it in the reader image. The catalog (`../../coverage/catalog/operations.tsv`, 95 rows) lists what the book asks. The replay runs 87 bound rows (4 intended errors) in 8 scenarios. Eight rows are narrative or recorded output and need no result.

## For the reader

```sh
bash exercises/linux/env/docker.sh shell operations    # the practice shell
bash exercises/linux/env/docker.sh root operations     # only for the `#` prompt rows (ls -l /proc/1, cat /proc/1/io, mandb)
```

Inside the container:

```sh
lab list operations              # the lessons
lab reset                        # a fresh ~/practice
lab prepare operations decoy     # a process named vi-decoy for the `ps -A | grep vi` pipeline
lab prepare operations memhog    # a 300 MB process for `top -b -n 1 -o %MEM`
```

| Lesson | Starting state (made by `prepare.sh`) |
| --- | --- |
| `decoy` | `~/practice/vi-decoy`, a copy of `sleep`, runs detached for 300 s. Nothing else in the image has `vi` in its command name. Stop it with `pkill -x vi-decoy`. |
| `memhog` | A `python3` process holds about 300 MB for 10 minutes. Stop it with `pkill -f memhog-marker`. |

Every other example starts from a fresh `lab reset` (`sleep 60 &`, `mkdir logs`, `man ls > ls.txt`).

## Image pieces

- `packages.txt`: `groff` (supplies `man7/groff_man.7`, which `man man` includes; with `groff-base` alone `man man` prints `man: can't resolve man7/groff_man.7`) and `editorconfig` (its page `editorconfig-format (5)` is the section 5 line that `apropos edit | grep "(5)"` needs; the Ubuntu base has none). Man pages, info manuals and the `mandb` index come from the common image.
- `build.sh` (image build, root): adds the book's line `[   15.828463] EXT4-fs (dm-1): re-mounted. Opts: errors=remount-ro` to `/var/log/dmesg` as line 4. The files lab seeds that file (its `build.sh` runs first, in name order); the line sits above the 15 last lines that the files lab's `tail dmesg` and `tail -n 15 dmesg` print, so those assertions stay true (`docker.sh check files` proves it). The script fails the build if the file has not exactly one `error` line.
- No `runtime.conf` (no capability, sysctl or tmpfs grant). `CAP_SYSLOG` is never granted: `dmesg` fails for everyone with `dmesg: read kernel buffer failed: Operation not permitted`, and the book says so (C-Step08-045 is an intended error, status 1). No services, peers or machines. CPUs are not pinned (`nproc` equals the number of `processor` lines).

## How the replay works

`replay.sh` starts `runner.py` as root. For each scenario of `scenarios.py` it runs the reader's own `lab reset` and `lab prepare operations LESSON`, then opens one session of the scenario's kind, so `cd`, files, background jobs and `$!` carry from row to row:

| Session | What it is | Used for |
| --- | --- | --- |
| `pipe` | A Bash as `learner` (empty capability set, `no_new_privs`, clean environment, `LANG=en_US.UTF-8`) with stdout, stderr and status captured apart | `top -b`, `/proc`, logs, `man`/`apropos`/`info --output` |
| `tty` | The reader's interactive `bash -i` (its `~/.bashrc`, TERM `xterm-256color`) on a real pseudo-terminal (pexpect). A `PROMPT_COMMAND` prints the status before each prompt. Output is the merged terminal text; the `[1]+ Terminated ...` job notices are parsed out and asserted separately | `ps` (the TTY column), `&`, `$!`, `kill`, `pgrep` |
| `root` | One-shot Bash as root of the root exercise environment | the `#` prompts: `ls -l /proc/1`, `cat /proc/1/io`, `mandb` |
| terminal (rows built with `K`) | tmux on a pseudo-terminal runs the reader's login shell; keys go in with `send-keys`, the screen is read with `capture-pane` | `top`, the `man ls` pager, `info find`, `info info` |

A row is `R/T/S(catalog id, ...)` with assertions on stdout, stderr, status and state, or `K(id, fn)` with a function that types keys and checks the screen. For a `#cmd` row the command is read from the chapter in `/book` at the row's locator, so the book text itself runs; for other rows the table names the command and the runner asserts that the chapter prints it (rows that use a derived form say `book=False`: `man man | head -n 1` stands for the pager screens, the variations change an option). Each row writes one report line with its command, status, assertion count and diagnostic. The processes are real: `sleep 60 &`, `sleep 61 &`, the `vi-decoy` lesson process and the `memhog` lesson process are started, observed with the printed command, signalled with the printed command and checked afterwards in `/proc` (`kill` leaves no process, and the shell reports `Terminated`, the SIGTERM message).

Run one scenario while you work:

```sh
bash exercises/linux/env/docker.sh run --root --as root operations -- bash -c \
  '. /book/exercises/linux/env/lib.sh; python3 -B /book/exercises/linux/labs/operations/runner.py /tmp/r.tsv process; cut -f1,2,3,10 /tmp/r.tsv'
```

The gate is `bash exercises/linux/env/docker.sh check operations`.

## Scenarios

| Scenario | Rows | Start |
| --- | --- | --- |
| `process` | Step08 001-012, 056, 013-019 | fresh root; interactive Bash on a pty; the `decoy` lesson starts before row 009 |
| `top` | Step08 020-022 | one fresh terminal for each row |
| `top-batch` | Step08 023-026 | fresh root; the `memhog` lesson starts before row 026 |
| `proc` | Step08 027, 028, 031-043 | fresh root; learner |
| `proc-root` | Step08 029, 030 | root exercise environment |
| `logs` | Step08 044-053 | fresh root; `/var/log` from the image |
| `man` | Step09 001-027 (except 028), 029-037 | fresh root; `man ls > ls.txt`, `apropos edit > edit.txt`, `man cp > cp.txt` write in `~/practice` |
| `mandb` | Step09 028 | root; afterwards the learner's `apropos edit` still lists `ed (1)` |

## Adaptations (stale text, defects and how they were handled)

| Row | Printed text and what happened | Handling |
| --- | --- | --- |
| C-Step08-009, -011, -012 | The Note said `kill` reads no stdin and `grep vi` matches the `grep` itself; the `cut` bullet said field 2 is the process id. Reproduced: the pipe reaches the `cut` in the backticks, which prints an empty line (`ps -A` pads the PID to seven columns); `kill` gets no argument and says `kill: usage: ...`, status 2; `ps -A \| grep vi` prints only the `vi-decoy` line, no `grep` line. | Book: the `cut` bullet and the Note say so. Replay: the decoy is still alive; the one-line output is exactly the decoy; the `cut` output is one empty line. |
| (bullet text) | `kill` "sends a `SIGINT`" | Book: "a `SIGTERM` signal (the default)". Replay: the shell reports `[1]+  Terminated  sleep 61`, the SIGTERM message. |
| C-Step08-003 to -019, new row C-Step08-056 | The first exercise said "Leave `sleep` running for the next exercise", so the later `pgrep -x sleep` printed that PID where the text says it prints nothing. | Book: "Then stop it with `kill %1`, so the next exercise starts with no other `sleep`." New row 056 runs `kill %1` and asserts the job ends with `Terminated`. |
| C-Step08-020 to -022 | "`top` ... updates dynamically every second by default"; "Use `Q` or `Ctrl-C` to exit". Reproduced: the default delay is 3 s (the clock changes after 3.0 s); a capital `Q` does nothing, `q` quits. | Book: "every three seconds"; "Use `q` or `Ctrl-C` (a capital `Q` does not quit the current `top`)". |
| C-Step08-024 | `top -b -n 1 \| head -15` is 15 lines in the book; the container has 6 to 10 processes, so the output is shorter. | Catalog observable only: at most 15 lines, one row for each task up to the limit. |
| C-Step08-026 | `-o %MEM`: all `%MEM` values round to 0.0 in a small container, so a sort check would pass for any order. | Lesson `memhog` makes one process that holds 300 MB; the replay asserts it is the first row. |
| C-Step08-034, -037 | The Check said the folder holds `cmdline` and `status`, but `ls /proc/$$ \| head -20` stops at `limits` (`status` is name 48 of 55). | Book: "and further down (past the first 20 names that `head -20` shows) `status`". Row 037 lists the whole folder and finds `status`. |
| C-Step08-029, -030 | `ls -l /proc/1`, `cat /proc/1/io` at a `#` prompt. | Run as root of the root exercise environment (PID 1 is `docker-init`; `exe -> /usr/sbin/docker-init`). The book's `autogroup` entry is a kernel option that the image kernel does not have; the other 20 names are asserted. As the learner both fail with `Permission denied`. |
| C-Step08-001, -039, -044, -046 | `#` prompt for `ps`, `cat /proc/cpuinfo`, `ls /var/log`, `cat /var/log/dmesg \| grep -i error` | Adapted to the learner; all work without root. |
| C-Step08-043 | `grep 'model name' /proc/cpuinfo` | Present on x86-64 only; on an arm64 host the line is absent and `grep` exits 1 (host condition, the replay would fail there). |
| C-Step08-045 | `dmesg` | Intended error, owner decision 2026-12-01: runs as printed as `learner`, status 1, `dmesg: read kernel buffer failed: Operation not permitted`, nothing on stdout. Book: one sentence next to the `dmesg` text. `/var/log/dmesg` is a seeded file (see Image pieces). |
| C-Step09-003 | The catalog keys `Space`, `/--all` Enter. Reproduced: after `Space` every `--all` of the page is above the screen, so `less` says `Pattern not found`. | Catalog observable: the replay asserts that message, then `g`, then `/--all`, which scrolls to `-a, --all` (line 17), then `Q`. |
| C-Step09-004 | `man man` | Needs the `groff` package (stderr is empty with it). |
| C-Step09-017, -036 | The sample shows the `File: find.info, Node: ...` header of an old `info`. The current `info` 7.1 shows `Next: Invoking locate,  Up: Reference` on the first line and `-----Info: (find)Invoking find` in the mode line. | Book: a short note after "Here are the results of `info find`". The replay asserts the real screen. `info --output=- find` still prints the `File:` header (row 020). |
| C-Step09-027 | `grep "(5)" edit.txt` | Needs a section 5 page that matches `edit`: package `editorconfig`. |
| C-Step09-037 | `info man` | Intended error: no info manual named `man` exists; `info: No menu item 'man' in node '(dir)Top'`, status 1. Book: a parenthesis after the sentence that says you can run it. |

Outputs that the book prints for the author's machine (PIDs, times, the Mint `/var/log` listing, the `/proc` listing, the CPU, the host's `apropos edit` list, `Manual page` text of 2015) are not compared; the replay asserts their shape and the stable pieces named in the observable.

## Not covered

The eight catalog rows with no result: the recorded screens Step09-002, -010, -012 and -018 (output of `man ls`, `man passwd`, `man 5 passwd`, `info find`; the commands are keys or command rows), and the narrative rows Step08-054, -055 (log rotation, the `/tmp` convention) and Step09-038, -039 (web search advice, links).
