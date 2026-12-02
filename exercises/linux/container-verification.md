# Container verification record

Run me when: you review whether the printed Linux examples were replayed in the reader image, or you change the lab, the catalog or a chapter. This record is the result of step 18 (`18-combined-replay`) of the plan `docker-self-study`. It sits beside the older [verification.md](verification.md), which describes the first plan (commit `8fa3620`, host replay) and stays as a regression record.

The record states what ran, in which image and with what result. It does not repeat the lab READMEs; each lab README (`labs/GROUP/README.md`) lists that lab's lessons, fixtures and adaptations. The coverage contract is `coverage/README.md`. Date of the replay: 2026-12-02.

## Result

| Item | Value |
| --- | --- |
| Catalog rows (7 shards) | 1156 (the frozen shards at step 09 had 1153; the labs added three rows: C-Step05-055, C-Step08-056, C-Appendices-019) |
| Rows with a replay result | 1100 (every bound row: kinds exercise, error, script, keys, variation and check) |
| Rows with a stated disposition and no action | 56 (artwork 2, narrative 15, platform-excluded 8, glossary 2, output 29: displayed output that the bound rows prove) |
| Passing replay rows | 1100 of 1100 (`status pass`, at least one real assertion, the catalog's expected status) |
| Intended-error rows (the printed failure, asserted by its own status and diagnostic) | 41, all passing |
| `blocked` rows, exit status 2 rows | 0, 0 |
| Legacy case suite in the image (`verify.py --all`) | 91 cases, 12 of 12 groups pass |
| `test_verify.py` in the image | 15 tests pass |
| Unresolved items | none |

Totals per group. "Baseline" is the frozen catalog of the audit steps (git commit `e65a6f7`); "current" is the catalog at the end of this step. No baseline row was deleted, renumbered or moved to another kind (`git diff` of the shards, checked by script: the id and `base_loc` of every baseline row are unchanged, and no row changed `kind`).

| Group | Baseline rows | Current rows | New rows | Replayed (bound) | Intended errors | Rows with no action |
| --- | --- | --- | --- | --- | --- | --- |
| start | 104 | 104 | 0 | 94 | 4 | 10 (artwork 2, platform-excluded 7, narrative 1) |
| files | 386 | 386 | 0 | 379 | 14 | 7 (narrative 6, platform-excluded 1) |
| search | 189 | 190 | 1 (C-Step05-055) | 188 | 7 | 2 (`output`) |
| editor | 151 | 151 | 0 | 126 | 1 | 25 (narrative 4, glossary 2, output 19 that only show screens already proven by the key rows) |
| network | 109 | 109 | 0 | 107 | 3 | 2 (`output`) |
| operations | 94 | 95 | 1 (C-Step08-056) | 87 | 4 | 8 (narrative 4, output 4) |
| admin | 120 | 121 | 1 (C-Appendices-019) | 119 | 8 | 2 (`output`) |
| all | 1153 | 1156 | 3 | 1100 | 41 | 56 |

The kind of every row is listed in `coverage/catalog/GROUP.tsv`; the checker (`coverage/check.py results all REPORT`) prints the counts by kind: start 104 (artwork 2, check 12, error 4, exercise 56, keys 11, narrative 1, platform-excluded 7, script 5, variation 6); files 386 (check 23, error 14, exercise 316, keys 5, narrative 6, platform-excluded 1, script 5, variation 16); search 190 (check 12, error 7, exercise 146, keys 1, output 2, script 2, variation 20); editor 151 (check 12, error 1, exercise 29, glossary 2, keys 69, narrative 4, output 19, variation 15); network 109 (check 9, error 3, exercise 74, keys 7, output 2, script 1, variation 13); operations 95 (check 6, error 4, exercise 58, keys 8, narrative 4, output 4, variation 11); admin 121 (check 8, error 8, exercise 92, keys 2, output 2, script 1, variation 8).

Rows without an action were all read again in this step. Each one is artwork, a Windows or BSD transcript, a sentence that names a tool and asks for nothing, output that another row proves, or advice to browse the Internet. None hides a Linux command with operands. The reason text of C-Step02-200 pointed at line numbers that a chapter edit had moved; it now names the bound rows C-Step02-201, -220 and -221.

## Tools and images

| Tool | Version or ID |
| --- | --- |
| Reader image (this tree before this record) | `tsl-reader:22724338bd451c28`, image ID `sha256:da49213a3405c61605d9b1a38d13e10d8bca68569936535efef78c676e4047a0`. The tag is a hash of the book sources, `samples/` and `exercises/`, so adding this record changes it; the step file lists the tag of the final gate run. |
| Admin layer image | `tsl-lab-admin:885887d003ad7c20` (built from the reader image; `traceroute` purged, real `finit`) |
| Base | `ubuntu:24.04@sha256:562111b88caa79c71391c0c4d3c2114a7d5c35915c20561fd893cb1e07929e6b` |
| OS in the image | Ubuntu 24.04.5 LTS |
| Bash, Python | 5.2.21(1)-release, 3.12.3 |
| vi | `vim.basic`, vim 9.1.0016 |
| coreutils, findutils, grep, tar | 9.4-3ubuntu6.3, 4.9.0-5build1, 3.11-4build1, 1.35+dfsg-3ubuntu0.4 |
| procps, man-db, info | 4.0.4-4ubuntu3.3, 2.12.0-4build2, 7.1-3build2 |
| openssh-client, curl, sudo | 9.6p1-3ubuntu13.20, 8.5.0-2ubuntu10.16, 1.9.15p5 |
| zip, unzip | 3.0-13ubuntu0.3, 6.0-28ubuntu4.1 |
| Docker engine and CLI on the host | 29.10.0 (build fdd4b8e) |

`bash exercises/linux/env/docker.sh info` prints the tag, the image ID, the base digest and these versions for the current tree.

## What ran

| Command | Result |
| --- | --- |
| `python3 exercises/linux/coverage/check.py audit all` | ok, 1156 rows, 0 problems (after the last chapter and catalog edit) |
| `bash exercises/linux/env/docker.sh smoke` | PASS |
| `bash exercises/linux/env/docker.sh test` | PASS (workspace test, `test_verify.py`, `verify.py --all`, dispatcher self-test) |
| `bash exercises/linux/env/docker.sh check all` | PASS; run several times (see the step file for each run) |
| `python3 exercises/linux/check_inventory.py` | inventory ok: 283 entries |
| `python3 exercises/linux/coverage/test_check.py`, `python3 course/test_check.py`, `python3 scripts/check_context.py` | pass |
| `python3 exercises/linux/check_book.py` | not run: this machine has no `xelatex` or `makeindex` (the publishing gates of steps 23 and 24 own it) |

The first `check all` on the merged branch (before any repair) failed only for the network group, see integration defect 1 below.

## Two reader sessions in different orders

Session A ran `docker.sh check all` (groups start, files, search, editor, network, operations, admin, then the legacy suite and the merged results check). Session B ran at the same time, one `docker.sh check GROUP` after the other in the reverse order (admin, operations, network, editor, search, files, start). Each session had its own run keys, containers, networks and report folders. Both passed. The seven report pairs were compared row by row on status, assertion count, expected status, observed status, command and scenario: 1100 rows in each session, 0 differences, and no container, network or volume of either run was left over.

## Interactive session on a real terminal

`docker.sh shell` was driven on a pseudo-terminal (`env/pty_drive.py`, the same driver as the smoke test): identity (`learner`, uid 1000, `~/practice`), `lab list`, `lab list files`, `lab prepare` for one lesson of every group (start samples, files listing, search scratch, editor words, network clean, operations decoy, admin etc), one intended error (`cat /nonexistent/file`, status 1, `No such file or directory`), `lab reset` and the restored `Foo/a`, a refused `sudo -n true` (status 1), and `exit`. 15 of 15 steps passed. `docker.sh root admin` was entered once: `root`, `sudo -n id -un`, `lab prepare admin etc`, `traceroute` absent, `apt-get` present. Every lesson of every group was also prepared as the learner in the order printed by `lab list` and in reverse order, with no failure.

## Integration defects found and repaired in this step

1. Network group failed on the merged branch (`services/50-smb/start` died with `install: invalid group 'myuser'`). The files lab's `build.sh` makes the account `myuser` in the common image with the primary group `mygroup`; the Samba start script assumed a group `myuser`. Fixed in `labs/network/services/50-smb/start` (use `id -gn myuser`). Both rows stay true: `cd ~myuser` and `mygroup` listings (files), `smbclient` as `myuser`/`mypassword` and `ssh` as `myuser` on the peer (network, start).
2. A lab machine started the way a reader starts it did not come back after `sudo reboot` (the restart supervisor was a background subshell in the process group of the launching shell; it died with that group). The supervisor is now a program of its own (`docker.sh __supervise`) started with `setsid`, so it outlives the shell and its terminal. Proof: `env/reader_machine_test.py` (part of `docker.sh selftest`) follows the printed reader commands. Before the repair (old launcher): after `machine up` from a shell whose process group was then killed, `sudo reboot` left the machine `exited`, status 129, boot 1. After: running, boot 2. The test then re-enters on a PTY (marker in the persistent layer is still there, marker in `/tmp` is gone, PID 1 is newer), types `sudo shutdown -h now`, observes the session end, the machine `exited` with status 130 and still two boots 20 seconds later, a refused `machine shell` with a hint, and `machine down` removing the container and the supervisor. Also found: an unknown `machine` sub-command removed the machine (the cleanup trap kept the run key); now it prints the usage and leaves the machine alone.
3. The default machine name was shared (`reader-...`). It is now `reader-UID-HASH` (user id and the first six hex digits of the SHA-256 of the checkout path). `LAB_MACHINE_INSTANCE` still overrides it. `docker.sh machine name GROUP` prints it. The self-test checks both forms.
4. Step07 had no note that public names resolve to lab stand-ins. One short note was added after the first example (`ping www.yahoo.com`) and nowhere else. Shard locators of Step07 moved by four lines and were updated; the network group passes again.
5. `docker.sh shell all` started two peers (the network lab's and the start lab's, the same SSH host) with the same names, so `remotehost` could reach either one with a different host key. The launcher now starts a peer only if none of its names is taken in that run.
6. The dispatcher self-test case "check start fails while labs/start is absent" was stale since the start lab exists. It now runs against the fixture folder, which has no start lab.

7. `docker.sh smoke` expected `/home` to hold only `learner`. The files lab's image build now adds the book's example account `myuser`, so the smoke step failed on the merged branch. The expectation is now `learner myuser` (the point of the step is that no host home directory is visible, which still holds).

## Checks for competing names, ports, accounts, cwd and stale images

Services and loopback addresses of the network lab (DNS on 127.0.0.1, stand-ins for google.com and yahoo.com on 127.0.0.2, foocorp.com on 127.0.0.3, Samba on 127.0.0.4, SMTP on 127.0.0.5, plus the web, whois and apt services) belong to one lab; no other lab has a service. The peers share their names (defect 5, repaired). Accounts: `learner` (1000), `myuser`/`mygroup` (files build; the network lab reuses it), `git` (files root setup), the peer's accounts; no other lab creates an account. `/var/log/dmesg` is written by the files lab and extended by exactly one line by the operations lab (the build order is the directory name order; the operations build fails if the file is missing or holds more than one line with `error`, and both labs assert their view of the file). Packages: the union of the `packages.txt` files is in the common image; only the admin lab removes a package (`traceroute`) and only in its own layer image, which `shell admin`, `root admin`, `machine up admin` and `check admin` use; the other groups use the common image. The layer tag hashes the common tag, so a changed tree never reuses an old layer. Lessons: each lab README states the start state of each lesson; the learner-side `lab prepare` of every lesson of every group ran in forward and reverse order without failure; the start lab names its dependency on the network lab's `ssh-keys` lesson. The cwd of each lesson is `~/practice` (or `~/sandbox/NAME` for the files lab's stand-ins for `~`), set by `lab prepare` and printed in the lab's README.

## Independent review of the final book against the baseline catalog

Method: (a) the catalog of step 09 and the catalog now were compared by script (ids, `base_loc`, kind, expected status, action, tools, start state, observable, reason). (b) Every line of every chapter outside fences that mentions Try it, Check, Variation, Vary or "variation" was matched to a row covering that line. (c) Every inline code span in prose that starts with a known command word and has operands, outside any row's lines, was listed and read. (d) The book diff from the baseline `b30be8b` (nine chapters, 96 lines added, 41 removed) was read in full. (e) The sample below.

Findings:

- No baseline row lost, no exclusion invented: no kind changed; the 56 rows with no action were re-read (above).
- Marker gap (item 5): the checker's enumerator does not see `**Try it (HTTP):**` (Step07 about line 508) and `**Try it (SMTP):**` (about line 529). Every action under both is catalogued and bound: C-Step07-057 to -068 (HTTP: `cd`, the file and the server, `server=$!`, `sleep 1`, the three fd lines, the check, the variation, `kill "$server"`) and C-Step07-069 to -080 (SMTP, with the script as a row of kind script). Each runs against a real local server on a real TCP connection. No other non-standard marker spelling exists: the other lines that the search found are sentences ("Let's try it again with `sudo`", "book directory in every Try it", "a variation on input redirection" in Step05, which says it is outside the scope of the book) with no action; "For a variation, run ..." sentences (Step-1, Step00, Step09) have prose rows. The checker needs no change for the book as it stands; a future `Try it (...)` marker in another chapter would stay invisible to it.
- Prose commands with operands that no row covers: `sudo echo "..." > /etc/ld.so.conf.d/freerdp.conf` (Appendices, quoted as the corrected defect), `man find`, `git pull`, `cd ~user`, `rm -r *` (a warning), `vi newfilename`, `ping -t` (Windows) and `git clone https://...` (the reader outside the lab; the in-lab clone is C-Step-1-005). All are mentions, not instructions to the reader.
- Network rows that assert only empty output or elapsed time (`cd`, `sleep 1`, closing a descriptor): each is followed by a row that proves the effect (C-Step07-062 checks the established TCP connection with `ss`; C-Step07-064 reads the reply through the descriptor that was opened; C-Step07-066 and -067 open and close their own connection and read the reply). Accepted.
- Rows asserting only the shape of output that is the author's machine (files: home listings, `/etc/init.d`, dates, sizes, `df` device names): accepted, the lab README lists them, and the book already says that a listing "will not match" (Step02, first Check). Rows that print the learner's own name or home where the book shows the author's (`echo $USER` `myuser`, `echo $HOME`): no note added. The Try it text says "the same name" and "your home", not the author's name, and a note on every such line would change the book wholesale. The start README lists them.
- Operations rows marked `book=False` (C-Step08-012, C-Step09-004, -007, -008, -009, -034, -035): each maps to a printed instruction (`cut -f2 -d" "` pipeline; `man man`, `man ifconfig`, `man passwd`, `man info`, and the `grep -e "^ *-l"` Try it with its `-a` variation); the derived form only adds `| head -n 1` so no pager opens. Accepted.
- The two admin machine rows C-Step10-055 and -056 now have `expected_status` `n/a` (they were `0`). The owner decision of 2026-12-01 makes the observable the end of the session and the machine's own restart or halt; the status of `sudo reboot` is not observable because init ends the session first (the launcher's exit status is 143). The change is disclosed here for the owner; every other `expected_status` is unchanged.
- No printed snippet has drifted from the chapter: `exercises/linux/check_inventory.py` passes, and rows of kind `#cmd` run the text that `/book` prints at the row's locator.

### Review sample

Five or more rows from every shard (deterministic random draw, seed `s18`) plus every row of an excluded kind that is not Windows boilerplate; for each, the book text at `cur_loc`, the catalog row and the command that the report shows as run were compared by eye.

| Shard | Rows | Verdict |
| --- | --- | --- |
| start | C-Step-1-011, C-Step01-003, C-Step01-025, C-Step-1-013, C-Step-1-016 (error, status 255, a real PTY ssh with `myuser%mypassword`), and the excluded rows C-Step00-001, -002, -006, C-Step01-016, -022, -023, -059 (Windows CMD or FreeBSD csh) | concordant. The reason of each excluded row is true; C-Step01-023 (a Windows form named in a sentence) points to the Linux row at line 249. |
| files | C-Step02-154, -341, -346, -006, -046, and the excluded C-Step02-200 (FreeBSD `% ls -l /etc`; the Linux command is run in C-Step02-201, -220, -221) | concordant. The reason text was repaired (stale line numbers). |
| search | C-Step05-044, C-Step03-008, C-Step05-041, C-Step03-010 (error, status 1, the printed `find` with `-exec /home/myuser/...` runs as printed and fails on the missing path), C-Step05-053 | concordant |
| editor | C-Step06-146, -124, -034, -126, -078 (keys on a real PTY), and the excluded C-Step06-070, -089, -098, -118, -121, -140 | concordant. C-Step06-121 (`fmt`) names a manual page and no operand. |
| network | C-Step07-052 (a real `smbclient` against a real Samba), -107, -039, -044, -006 (ping with Ctrl-C on a PTY) | concordant. The Check row C-Step07-107 now sits at a line four lines later because of the new note. |
| operations | C-Step08-001, -035, -004, -007, C-Step09-027, and the excluded C-Step08-054, -055, C-Step09-038, -039 | concordant |
| admin | C-Step10-042 (error, status 127), -017 (`apt-get remove traceroute`, real package state), -030, -067, -033 | concordant |

Other spot checks of the stored assertions: the network scenario rows C-Step07-057 to -068 (above) and C-Step07-001 and -006 (a real PTY, Ctrl-C, the ping statistics line and the reply count from the screen).

## Book adaptations made by steps 11 to 18

For the owner to review. Each keeps the original catalog ID bound to the final printed action.

| File | What | Why |
| --- | --- | --- |
| Step-1.md | The Try it names the in-lab clone `git clone /opt/lab/start/ten-steps-to-linux-survival.git && cd ten-steps-to-linux-survival` beside the GitHub command. A Note says the third SSH line (`user%password`) is `smbclient` syntax; OpenSSH sends it as a user name and ends with `Permission denied`. | The lab has no network. The printed line did not do what it looked like (checked on a real PTY: status 255). |
| Step01.md | Bash 5.2 wording for a missing interpreter (`cannot execute: required file not found`); `FOO=myval ~/practice/myscript` in two samples instead of the author's `/home/myuser/myscript`; `ls elsewhere/Dis` and Tab. | Current Bash words; the author's home does not exist; the file had been moved by the step before so Tab completed nothing. |
| Step02.md | The Note on `less` keys (`/`, `?`, `n`, `N`, `G`, `g`); one sentence on the `en_US.UTF-8` order of `sort -k 3 *`; `cd ~/practice/scratch`. | In `less` a bare `p` and `0` do not work as the Note said; the locale order differs from the author's; the printed `cd scratch` failed from the preceding directory. |
| Step05.md | The Try it starts with an empty scratch directory. | The counts 2 and 4 are true only where no other `a` and `b` match. |
| Step06.md | Notes on `vi` reopening where it was left, `:q` with unsaved changes (`E37`), `view` (`E45`), the arrow keys in a modern `vim`, the file-info line, `[dos]` in a modern `vim`, `grep` status 1 for a count of `0`, nano 7.2 labels. | Modern `vim` and `nano` behave differently from the author's old versions; the original operation stays. |
| Step08.md | `kill %1` after the first `sleep`; `kill` sends `SIGTERM`; why the `cut -f2` field is empty today; `top` refreshes every three seconds and quits with `q`; `status` is past `head -20` in `/proc/$$`; a note that `dmesg` is refused in containers while `/var/log/dmesg` works. | Real behaviour of procps-ng 4.0.4 and of a container; the printed pipeline cannot work as the book says. |
| Step09.md | The `info find` picture is from an older `info`; `info man` answers `No menu item 'man'` where no such manual is installed. | Real output in the lab. |
| Step10.md | `find / -name '*pattern*'`; a Note on `command-not-found`; a Note on quoted names in `ls` errors; a Note that the practice lab has a machine with a real init for `sudo reboot` and `sudo shutdown -h now` (`docker.sh machine up admin`, `machine shell admin`). | A stale pattern; modern messages; the owner decision of 2026-12-01 on reboot and halt. |
| Appendices.md | `echo ... | sudo tee` instead of `sudo echo ... >` in the `installrdp` script, with a "Corrected" note; a "In the practice lab" passage (local `git clone`, trimmed package list) and a Try it that runs the script. | `sudo echo > file` writes with the user's own permissions and fails; the lab has no network and the original packages no longer exist. |
| Step07.md (this step) | One Note after the first `ping www.yahoo.com` example: the sites named in the chapter answer from stand-ins on your own machine (for example `127.0.0.2`). | The lab has no internet; a reader would see a loopback address answer for a public site. |

Legacy cases changed by the lab steps: `cases/intro/ps.case` (status 0 or 1 for `ps -a` without a terminal), `cases/process/X-proc-kill.case`, `cases/shell/X-shell-shebang-bad.case` and two `defects.md` files. Catalog rows corrected after real execution (kind `d` of the lab rulings): about 34 observables, eight actions (C-Step-1-005, C-Step01-024, -031, -072, C-Step02-223, -371, C-Step10-100, C-Appendices-018) and the two expected statuses above; the lab READMEs and the step files list each with its reproduced output. The three rows added in this plan after the freeze are C-Step05-055, C-Step08-056 and C-Appendices-019.

## Housekeeping

Stale `tsl-reader`, `tsl-lab-*` images from parallel lab work were removed after the final gate run; the step file records how many and how much space. Nothing without the lab's tag prefix or label was touched, and `docker system prune` was never used.

## Unresolved items

None.

## Clean release verification

Two passes were made. The first pass (revision `5b26590` and its record commit `0acd443`) did the whole reader walkthrough and found three defects; they were repaired and the second pass (the retry, revision `f673dd9`) reran the gates and re-observed what the repairs touched. Each observation below says which pass it is from. Result of step 24 (`24-clean-release`), the last step of the plan `docker-self-study`. Date: 2026-12-02. Verbose logs, transcripts, the extracted book texts and the scratch clone stay outside the checkout.

### Input and method

| Item | Value |
| --- | --- |
| First-pass input revision | `5b2659007ffc0f9cfc6e9066e3b9ab6b708ad1de` (tip of `plan/docker-self-study`, steps 01 to 23 merged; subject "Keep two Try it paragraphs on one PDF page; finish step 23") |
| Retry input revision | `f673dd988fa0f7bc2c9a7ed25234e37ac312a338` (tip after the repairs of findings 1 to 3; a new scratch clone, 168 commits, `b30be8b` an ancestor, `git status` clean) |
| Scratch clone | `git clone` of the plan worktree into a folder outside the checkout, full history (162 commits), planning baseline `b30be8b` present and an ancestor of the input (`git merge-base --is-ancestor`); `git status` clean before and after |
| Reader-side environment | an empty folder as `HOME`, `LAB_STATE_DIR` inside it, `env -i` with a minimal `PATH`; Docker used the machine's daemon only |
| Driver gate | the same gate in the plan worktree with the user's own home |
| Reader texts | `pdftotext -layout` of the three shipped PDFs; the three shipped EPUB files unpacked (a Python `zipfile` extract, because `unzip` is absent) and each XHTML chapter turned into plain text with `pandoc -f html -t plain`. Every command typed in the walkthrough was taken from these texts, not from the Markdown sources, labs or scenario tables |
| Terminals | tmux sessions (real pseudo-terminals, 110 by 45), commands sent as keystrokes, screens captured |

Literal gate (from the repository root, with TeX Live on `PATH`):

```sh
python3 scripts/check_context.py && python3 exercises/linux/check_inventory.py && python3 exercises/linux/coverage/check.py audit all && bash exercises/linux/env/docker.sh smoke && bash exercises/linux/env/docker.sh test && bash exercises/linux/env/docker.sh check all && python3 course/check.py all && python3 course/publishing/check_editions.py && python3 exercises/linux/check_book.py
```

| Place | Revision | Exit | Duration |
| --- | --- | --- | --- |
| Scratch clone, empty learner home | `5b26590` | 0 | 793 s |
| Plan worktree (driver gate) | `5b26590` | 0 | 793 s (the two ran at the same time, so each was slower than a single run) |

Both runs: inventory ok (283 entries); `audit all` ok (1158 rows, 0 problems); `smoke` PASS; `test` PASS (workspace test, 15 verifier tests, 91 legacy cases in 12 of 12 groups, dispatcher self-test with the reader machine test); `check all` PASS; `course/check.py all` ok; `check_editions` ok ("six artifacts, fresh scratch build equals the shipped editions"); `check_book` "book build check passed". Both gate runs left the scratch tree clean.

This record is baked into the image (the tree under `exercises/` is hashed), so the gate was run again on the commit that added it, `0acd443cb03d4ff1b9d17249518d839c6d593736` (reader tag `tsl-reader:614e0406fdfa7a08`, image ID `sha256:45eace2ebeb9882b47f12eafaa8a9c7ceb3a6b44c32bb0eaed09c05faa2ed2ec`, admin layer `tsl-lab-admin:74002ae20dcf5621`). Only this record and the step file changed after that commit.

| Place | Revision | Exit | Duration |
| --- | --- | --- | --- |
| Plan worktree (driver gate), at the same time as the next line | `0acd443` | 0 | 814 s |
| Scratch clone (empty learner home), at the same time as the line above | `0acd443` | 1 | 773 s: `check all` failed on one row, finding 3 below |
| Scratch clone (empty learner home), run alone | `0acd443` | 0 | 769 s |

### Retry on the repaired merge (second pass)

Repairs since the first pass: finding 3 `acd2e94` (the admin host replay proves the restart by process start times), finding 1 `2bef9d1` and `3900f4e` (`lab` is a shell function in the interactive shell that resets from `/`, the script form does `cd /` first, and smoke has a PTY section for it), finding 2 `f673dd9` (identifiers unbreakable in the companion PDFs; `check_editions.py` fails on a split identifier; all six editions rebuilt).

The literal gate (above) on a new scratch clone at `f673dd9` with an empty learner home, and in the plan worktree at the same revision:

| Run | Exit | Duration |
| --- | --- | --- |
| Scratch clone and plan worktree, both at the same time | 0 and 0 | 777 s and 777 s |
| Scratch clone, run alone afterwards | 0 | 776 s |

All three runs: `audit all` ok, 1158 rows; `check all` PASS; `course/check.py all` ok; `check_editions` "six artifacts, fresh scratch build equals the shipped editions"; `check_book` "book build check passed". Counts (rows, bound rows, errors, exclusions, units, modules) are unchanged from the first pass. Images of the retry: reader `tsl-reader:ba4619c2e7b9bb96`, ID `sha256:a51bcb997f2651a4592a067459cdcd73a5941d93f7403c446de5e87ea475ddb4`, content hash `085e8716399ade167acf12e02ffab16b896c82299fa5bbec23b9af0b4cadc340`; admin layer `tsl-lab-admin:70ce4485b44e69e7`, `sha256:ffc21300c7bc8f514a0ff39c7e5ee6dd86ac02797bddb446060e116ccf26f24f`. Because this record is baked into the image, the final gate ran on `f673dd9`; only this record and the step file changed afterwards (step 18 did the same). The tools and versions of the table below are from the first pass; the base image digest is the same.

Observations of the second pass (typed from the published text, in a reader session on a pseudo-terminal, empty home):

- `lab reset` typed in `~/practice` (the opening of the guide unit U-Step08-kill), then `cd ~/practice`: `Practice root ready:` and nothing else; `pwd` printed the practice path; the rest of the unit (`sleep 61 &`, `pgrep -x sleep`, `kill $!`, second `pgrep`, `status=1`) as printed.
- Curriculum PDF text (from the tracked file): no identifier split across lines (0 line-end `U-` or `C-` identifiers; `U-Step08-logs` and `U-Step08-proc` whole).
- Reboot and shutdown (U-Step10-machine): after `sudo reboot` `state running boots 2 exit-code 0`, the home file present, the `/tmp` file gone; after `sudo shutdown -h now` `state exited boots 2 exit-code 130` and the refusal with the hint; `machine down` removed the machine.
- Capstone from a fresh session as published: all 9 checks matched (11, 4, 3, 14003, 1, 1, 1, 1, 1), log criterion met, score 20 of 20 (passing 16).
- Tracked artifacts at `f673dd9` (the six sizes and page counts are in the table below). Admin machine replay: 11 more solo and 12 concurrent `check admin` runs in the first pass, and 44 of 44 in the repairing step, show no flake; the three gates above passed, two of them concurrently.

### Images and tools

| Item | Value |
| --- | --- |
| Reader image | `tsl-reader:c60e3f203117ef58`, image ID `sha256:863fa58c42a89d5201efa05fa61693796ef5d891b67a23c39ea1e983e63ca7d4`, content hash `74aecc4d8198550d7dcd1670555ffc975558f5c1b60bb6f3c195fbf6034b054e` |
| Admin layer image | `tsl-lab-admin:b572e986cef89c0f`, `sha256:eefbef7793281724fdc1c327dca64075c74495ae70081122137efd7147dd3ca0` |
| Self-test image | `tsl-lab-selftest:212aab19b49c6ac8`, `sha256:0269d0ff6d6d3ed4c5842863e17665020be562e0b874af486a4b41cd0d794032` |
| Base | `ubuntu:24.04@sha256:562111b88caa79c71391c0c4d3c2114a7d5c35915c20561fd893cb1e07929e6b`, Ubuntu 24.04.5 LTS |
| Host tools | Docker 29.10.0 (client and engine), Pandoc 3.1.3, XeTeX 3.141592653-2.6-0.999998 (TeX Live 2026), Python 3.12.3, GNU Bash 5.2.21(1), pdftotext 24.02.0 |
| In the image (`docker.sh info`) | Bash 5.2.21-2ubuntu4, Python 3.12.3-0ubuntu2.1, vim 2:9.1.0016-1ubuntu7.20 (`vi` is `vim.basic`), coreutils 9.4-3ubuntu6.3, findutils 4.9.0-5build1, grep 3.11-4build1, tar 1.35+dfsg-3ubuntu0.4, procps 2:4.0.4-4ubuntu3.3, man-db 2.12.0-4build2, info 7.1-3build2, openssh-client 1:9.6p1-3ubuntu13.20, curl 8.5.0-2ubuntu10.16, sudo 1.9.15p5-3ubuntu5.24.04.4, zip 3.0-13ubuntu0.3, unzip 6.0-28ubuntu4.1 |

The image tag is the content hash, so the same tree gives the same tag in the scratch clone and in the worktree.

### Stable counts

| Count | Value |
| --- | --- |
| Catalog rows by group | start 106, files 386, search 190, editor 151, network 109, operations 95, admin 121; all 1158 (step 18 had 1156; the two `host-bootstrap` rows of start came in later steps) |
| Catalog rows by kind (all groups) | exercise 771, keys 103, variation 89, check 82, error 41, script 14, and the rows with no action below |
| Bound rows run and passed | 1100 of 1100 (start 94, files 379, search 188, editor 126, network 107, operations 87, admin 119; `status pass`, at least one assertion, expected status met); 0 failed; 0 bound rows without a scenario |
| Intended-error rows | 41, all passing (start 4, files 14, search 7, editor 1, network 3, operations 4, admin 8) |
| Rows with no action (exclusions) | 58: artwork 2, narrative 15, platform-excluded 8, glossary 2, host-bootstrap 2, output 29 |
| Legacy cases | 91 cases, 12 of 12 groups pass; `test_verify.py` 15 tests |
| Study guide units | 102 (start 14, files 20, search 12, editor 13, network 16, operations 10, admin 17) |
| Curriculum modules | 28 (M01 to M28) plus the capstone |
| Companion tests | `course/test_check.py` and `check_editions.py --self-test` pass (step 23 evidence; not part of the literal gate) |

### The six tracked downloads

Sizes are the tracked files at the retry revision `f673dd9` (page counts and EPUB structure are unchanged from the first pass, when the sizes were 558433, 133989, 423475, 366254 and 189025 bytes; the book PDF is byte-identical). The checks of this table and the cross-reference table were made in the first pass; the retry rebuilt and compared all six with `check_editions`, and re-read the curriculum PDF text.

| File | Pages or size | Checks |
| --- | --- | --- |
| `build/pdf/TenStepsToLinuxSurvival.pdf` | 223 pages, 823715 bytes | title "Ten Steps to Linux Survival"; contents list present |
| `build/pdf/TenStepsToLinuxSurvivalStudyGuide.pdf` | 260 pages, 558166 bytes | title "Ten Steps to Linux Survival Study Guide"; contents list holds all 102 unit lines |
| `build/pdf/TenStepsToLinuxSurvivalCurriculum.pdf` | 36 pages, 133871 bytes | title "Ten Steps to Linux Survival Curriculum"; contents list holds all 28 module lines |
| `build/epub/TenStepsToLinuxSurvival.epub` | 423478 bytes, 27 files, 18 spine items, 107 navigation entries | `dc:title` as above, language en-US, `mimetype` first |
| `build/epub/TenStepsToLinuxSurvivalStudyGuide.epub` | 366256 bytes, 133 files, 125 spine items, 128 navigation entries (102 units) | same |
| `build/epub/TenStepsToLinuxSurvivalCurriculum.epub` | 189026 bytes, 21 files, 13 spine items, 47 navigation entries (28 modules) | same |

All six are tracked, sit at the paths of the specification, are distinct (six different SHA-256 values) and are readable (`pdftotext`, `pdfinfo`, unpacked EPUB). In the three EPUB files every internal `href` and fragment resolves (145, 384 and 72 links, 0 dead).

Cross-volume references followed from the printed names to the named place in the other volume's built file (PDF page found by the heading line in the page text, EPUB by the section element of the heading):

| Pointer printed in | Target | PDF | EPUB |
| --- | --- | --- | --- |
| Guide and curriculum | book section "Looking at Files" | page 48 | `ch005.xhtml#looking-at-files` |
| Guide and curriculum | book section "How to Get There from Here" | page 20 | `ch002.xhtml#how-to-get-there-from-here` |
| Guide and curriculum | book section "Why Does This Matter?" | page 26 | `ch003.xhtml#why-does-this-matter` |
| Guide | book section "Colophon" | page 211 | `ch015.xhtml#colophon` |
| Guide and curriculum | book sections "vi", "Start Me Up", "Undo Me", "Let's Connect", "All Part of the Process" | pages 119, 191, 122, 148, 157 | found as section elements |
| Curriculum | guide units U-Step02, U-Step-1, U-Step-1-ssh, U-Step06, U-Step08-kill, U-Step10-machine, U-Step07-http | pages 47, 10, 17, 144, 209, 245, 194 | `ch025.xhtml#u-step02`, `ch009.xhtml#u-step-1`, `ch011.xhtml#u-step-1-ssh`, and the rest found |
| Guide | curriculum module M06 | page 13 | `ch008.xhtml#m06` |
| Curriculum | curriculum modules M01, M06, M14, M22, M26 | pages 9, 13, 19, 25, 29 | found |

Every one of the 73 distinct book section names in the guide and 75 (PDF) or 81 (EPUB) in the curriculum, and all 102 unit IDs printed in the curriculum, exist in the other volume (checked by script in both formats, ignoring typographic quotes and line-end hyphens). The introduction of the book (PDF and EPUB) names the lab (`docker.sh build` and `docker.sh shell`, the Docker quick start in `exercises/linux/README.md`) and both companions by title and file name, and says that they are in the same releases and in the `build/` folder.

### Reader walkthrough

All typed from the extracted texts, as the learner with an empty home, on pseudo-terminals. Every step matched the printed output except where a finding below says so.

| Step | Source (volume, format, unit) | Observed |
| --- | --- | --- |
| Build the lab | Curriculum PDF, "Get the repository and open the lab": `docker.sh build` | image `tsl-reader:c60e3f203117ef58` |
| Start, select a lesson | Study Guide PDF, U-Step-1: `docker.sh shell start`, `lab list`, `lab prepare start clean`, `whoami` (learner), `uname -rv`, the local `git clone`, `workspace.sh start`, `ls` (Foo, Invoices), `verify.py intro` | `ok intro/ps`, `ok intro/ssh`, `1 of 1 groups passed` |
| Local network peer | Study Guide PDF, U-Step-1-ssh: `lab prepare network ssh-keys`, `ssh remotehost` (host-key question, yes), `hostname` (remotehost), `whoami`, `ssh` as myuser to remotehost, `ssh -G`, `lab prepare network ssh-first-connection` and a password login | the peer `remotehost` answered on the private network; all prompts and names as printed |
| Intended error from a unit | same unit, variation one: `ssh` to remotehost with the printed user name `myuser%mypassword` and a wrong password three times, then `echo status=$?` | three `Permission denied` lines, `Permission denied (publickey,password).`, `status=255` as printed |
| PTY lesson (vi keys) | Study Guide PDF, U-Step06: `vi insert.txt`, `i`, `hello`, Esc, `:wq`; `cat insert.txt`; then `lab prepare editor quit`, `vi q.txt`, `x`, `:q`, `:q!` | bottom lines `"insert.txt" [New]` 0,0-1; `-- INSERT --` 0,1; 1,6; 1,5 after Esc; file holds `hello`, `rc=0`; `E37: No write since last change (add ! to override)`; `q.txt` still `abcd` |
| Reset between sessions | Study guide and curriculum: `echo kept > ~/keep.txt`, `exit`, `docker.sh shell start` again | `ls: cannot access` the learner's `keep.txt`; the clone and the earlier files were gone; no container left |
| Capstone (fresh session) | Curriculum PDF, "Capstone": `docker.sh shell operations`, Start block, Tasks 1 to 5, Rubric | see below |
| Study guide unit, PDF text | U-Step06, U-Step-1-ssh (above) | as printed |
| Study guide unit, EPUB text | U-Step08-kill: `sleep 61 &`, `pgrep -x sleep`, `echo $!`, `kill $!`, second `pgrep`, `echo status=$?`, `lab prepare operations decoy`, the broken `ps -A \| grep vi \| kill` pipeline | same number twice, `Terminated`, `status=1`; decoy listed, `cut` prints an empty line, `kill: usage: ...`, decoy still listed; `pkill -x vi-decoy` |
| Reboot and shutdown | Study Guide PDF, U-Step10-machine: `machine up admin`, `machine shell admin`, files, `sudo reboot`, `machine status admin`, `machine shell admin`, `ls`, `sudo shutdown -h now`, `machine status admin`, `machine shell admin`, `machine down admin`, `machine up admin` | after the reboot `state running boots 2 exit-code 0`, `~/keep.txt` present, `/tmp/gone.txt` gone; after the shutdown `state exited boots 2 exit-code 130` and `docker.sh: machine admin/box is not running (state exited); use: docker.sh machine up admin box`; `machine down` removed it |

Capstone, run as published (the commands copied from the curriculum PDF text), predictions written to a log file before each task:

| Check | Printed value | Observed |
| --- | --- | --- |
| `wc -l < invoices` | 11 | 11 |
| `wc -l < report.txt` | 4 | 4 |
| `head -n 1 report.txt` | 3 | 3 |
| awk sum of `report.txt` | 14003 | 14003 (report.txt is 3, 1500, 3300, 9200) |
| `grep -c "Permission denied" error.txt` | 1 | 1 (`cat: /etc/shadow: Permission denied`) |
| `cat status.txt` | 1 | 1 |
| `wc -l < pid.txt` | 1 | 1 |
| `cat gone.txt` | 1 | 1 |
| `grep -c -e "--all" option.txt` | 1 | 1 (`option.txt` holds `-a, --all`) |
| Log criterion | prediction before each task, a line for every result that differed | met (the one difference, the wording of the option line, was logged) |

Score 20 of 20 (passing score 16). After `exit` and a new `docker.sh shell operations`, `~/practice` held only Foo and Invoices again.

### No external network

Established after the images were built, on the learner's session (the session container the reader gets from `docker.sh shell start`):

- The session and its peer were on a Docker network created by the launcher with `internal=true` (subnet 172.18.0.0/16, no gateway); the session container had `privileged=false`, no mounts, `CapDrop ALL`, `no-new-privileges`, and the launcher's labels (`io.tensteps.lab.owner`, `io.tensteps.lab.run`).
- In the session: `curl -m 5 http://1.1.1.1/` ended with curl status 7 ("Failed to connect"); `ping -c 1 8.8.8.8` said `Network is unreachable`; `getent hosts example.org` returned status 2 (no answer); `ip route` showed only the private subnet (no default route).
- The same launch path serves `check all`, which passed in the same run with the images already built.

The machine's own networking was not changed.

### Failures exercised

| Kind | What | Result |
| --- | --- | --- |
| Expected, in the lab | `ssh` with a Samba-style user name (status 255); `vi` `:q` with unsaved changes (E37); `cat /etc/shadow` as the learner (status 1); the printed `ps \| grep vi \| kill` pipeline (usage message, decoy survives); `cat insert.txt` before it exists; `ls /tmp/gone.txt` after a reboot; `machine shell` on a halted machine (refused with a hint) | as the units print |
| Expected, in the gate | 41 intended-error rows (above); the self-tests that prove the checkers fail on a broken tree | pass |
| Observed (a finding) | `lab reset` typed in `~/practice` prints two `getcwd` lines on standard error (see finding 1) | status 0, the practice root is rebuilt |

### Findings from the walkthrough

All three findings of the first pass are resolved; each has the repairing commit and the second-pass re-observation.

1. `lab reset` run while the current directory is `~/practice` prints `shell-init: error retrieving current directory: getcwd: cannot access parent directories: No such file or directory` and a second `chdir:` line, then `Practice root ready:` with the practice path, status 0, and leaves the shell in the rebuilt directory. Reproducer: `bash exercises/linux/env/docker.sh run -- bash -c 'cd ~/practice; lab reset; echo rc=$?'`. Where a reader meets it: eight units of the Study Guide (PDF and EPUB; for example U-Step08-kill, whose first Container Bash block is `lab reset`, `cd ~/practice`) and every "Reset: type `lab reset`" sentence (33 mentions), because the lab shell starts in `~/practice`. The curriculum capstone avoids it with `cd ~` first (step 22 found it). The cause is the `lab reset` command deleting the directory the caller stands in; the responsible step is the one that wrote the `lab` dispatcher (lab steps 04 to 05), or the guide steps 19 to 21 if the answer is to print `cd ~` first. **Resolved** by `2bef9d1` and `3900f4e`; re-observed in the second pass: no error lines.
2. In the Curriculum PDF a unit ID can break after a hyphen at the end of a line (for example `U-Step08-` and `logs`); the text is still findable by the module, and the EPUB has no such break. A copy of the ID from the PDF needs the line break removed. Cosmetic. **Resolved** by `f673dd9`; re-observed in the second pass: no split identifier in the curriculum PDF text.

3. A rare false failure of the reboot row of the admin lab. In one of four full gate runs (the scratch clone, while the driver gate ran at the same time) `check all` failed with `replay-host: FAIL C-Step10-055 cron and labsvc run again under new PIDs (cron 27 -> 27)` and nothing else; the other 120 admin rows and every other group passed. Cause: `exercises/linux/labs/admin/machines/box/replay_host.py` (`reboot_row`) asserts `cron1 != cron0`, that the cron PID after the reboot differs from the PID before it. A reboot gives the machine a new PID namespace and finit starts its services in the same order, so the same PID is legitimate; the assertion passes only when start-up timing happens to shift the numbers. The other checks of the row (PID 1 start time later, markers in `/run` and `/tmp` gone, labsvc log, boots 2) are sound and passed. Reproducer: run `bash exercises/linux/env/docker.sh check admin` repeatedly, best from two checkouts at once; it failed once in 27 machine replays (11 solo runs and 6 pairs of concurrent runs passed; the full logs are in the run's log folder). Responsible step: `17-lab-admin` (the machine replay of C-Step10-055). Suggested repair, for that step: compare each service's start time (field 22 of `/proc/PID/stat` against PID 1's) or its labsvc log lines instead of the PID. It does not affect a reader: `sudo reboot` behaved as printed in the walkthrough. **Resolved** by `acd2e94`; re-observed in the second pass: three full gate runs (two concurrent) passed.

Not a finding: PDF code blocks mark a continued line with a small arrow; the Study Guide's front matter says to type it as one line, and every wrapped command that was typed worked that way.

### Requirement results

| Requirement | Result | Evidence |
| --- | --- | --- |
| R1 Account for every printed Linux example | Met | `audit all` ok: 1158 rows, 0 problems, per-group kind counts above; 1100 bound rows, 58 rows with a stated disposition; baseline `b30be8b` is in the history |
| R2 Same lab for learners and tests | Met | the lab built from a fresh clone with an empty home; started from the published `docker.sh` commands on pseudo-terminals as `learner`; fixtures through `lab prepare`; no host home, devices, Docker socket or writable host mount; a new launch started clean (`keep.txt` gone); only this run's containers and networks existed and none remained |
| R3 Behaviour proved in the built image | Met | `smoke`, `test` and `check all` pass: 1100 of 1100 rows with real assertions, 41 intended errors by their own status and diagnostic; reboot and shutdown on a real init observed (boots 2, exit code 130) in both passes; the retry gates (three runs, two concurrent) are clean |
| R4 Study guide tied to verified practice | Met | 102 units, every bound row mapped (`course/check.py all`); one unit repeated from the PDF text (U-Step06, U-Step-1-ssh, U-Step-1, U-Step10-machine) and one from the EPUB text (U-Step08-kill) using only reader instructions |
| R5 A course an independent learner can finish | Met | 28 modules; the capstone completed from a fresh session as published and scored 20 of 20 with the printed rubric |
| R6 Book, guide and curriculum in PDF and EPUB | Met, with the limits below | six distinct tracked artifacts; `check_editions` rebuilt in scratch and equals the shipped files; titles, contents lists, section order and links checked; cross-volume pointers followed in both formats; the introduction and the companions' front matter name the repository, the releases and the launcher |

### Not verified or assumed

- EPUB validity: `epubcheck` is not installed. What was checked is the container shape, the metadata, the spine, the navigation entries and all internal links and fragments. A conforming validator was not run.
- EPUB layout in a real e-reader and PDF layout beyond the text and the checks of step 23 (pages were not re-rendered here).
- The published route clones from the repository on GitHub and downloads the files from its releases page. Neither was contacted; the local clone of the plan branch took their place, and the lab's own in-lab clone (`/opt/lab/start/...`) was used as printed.
- Internet-dependent printed text outside the lab (a real SSH to a real host, real mail, a real RDP package) is not part of this record; the book and the units state what the lab stands in for.
- Only the images of this run (tags above) were used; the older `tsl-*` tags that were already present were left as they were.

### Housekeeping

The walkthrough ran under tmux sessions of its own (removed at the end). Containers, networks and volumes made by the launcher for these runs were gone after `exit`, `machine down` and the end of the gates; `docker system prune` was not used and the current image set was kept. `git status` of the scratch clone was clean after everything (only the ignored `scripts/__pycache__`); the plan worktree stayed clean apart from the edits of this step.
