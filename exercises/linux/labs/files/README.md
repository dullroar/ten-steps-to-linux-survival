# Lab: files (Step02.md)

Run me when: you work on the files chapter (`Step02.md`), its lessons, or its replay.

The lab makes every Linux example of the chapter run at the reader's prompt and proves it in the reader image. The catalog (`../../coverage/catalog/files.tsv`, 386 rows) lists what the book asks. The replay runs 379 bound rows (14 intended errors) in 16 scenarios. Seven rows are narrative or platform text and need no result.

## For the reader

From the book directory on the host:

```sh
bash exercises/linux/env/docker.sh shell files     # the practice shell, with the files fixtures available
bash exercises/linux/env/docker.sh root files      # only for the `#` prompt lesson (permissions)
```

Inside the container:

```sh
lab list files                  # the lessons
lab reset                       # a fresh ~/practice (Foo, Invoices)
lab prepare files LESSON        # the fixtures of one lesson; safe to repeat
```

Fixtures that stand for the book's `~` prompt are in `~/sandbox/NAME`, so `~/practice` keeps the `Foo` and `Invoices` of a fresh `lab reset`. Each lesson below says where its blocks run. A lesson never depends on another one: it builds the state its blocks start from.

## Lessons

`LESSON` is the name for `lab prepare files LESSON` and the scenario `files/LESSON` in the catalog. "Illustrative" blocks are the book's printed fences; "Try it" is the trail in `~/practice`.

| Lesson | Rows | Starting state (made by `prepare.sh`) |
| --- | --- | --- |
| `orientation` | 001-008 | Fresh practice root. `workspace.sh start` and `reset` run from `/book`. |
| `listing` | 009-020 | Fresh practice root. Illustrative `ls` in `~/practice`, then the Try it in `Foo`. |
| `parameters` | 021-032 | `~/sandbox/rm-demo` (x, y, sub/z), `~/sandbox/untar/backup.tar`, `~/sandbox/lsdemo` (a b c d/e and `x~`). |
| `viewing` | 033-041 | `~/practice/installrdp` (executable, the book's 22 lines), `~/practice/local.log` (30 lines). `/var/log/dmesg` and `/var/log/syslog` come from the image. |
| `standins` | 042-057 | Fresh practice root, cwd `Foo`. |
| `sorting` | 058-079 | Fresh practice root. |
| `copying` | 080-101 | `~/sandbox/cp-demo`, `cpr-demo`, `mv-demo`. The Try it starts in `~/practice/Invoices`. |
| `removing` | 102-122 | `~/sandbox/rm-one`, `oops/MyDissertation`, `bak`; `~/practice/scratch` (empty). |
| `touching` | 123-154 | `~/sandbox/touch-empty`, `touch-old` (a file five minutes old), `touch-t`, `mkdir-demo/Foo`; `~/practice/scratch/MyDissertation`. |
| `navigating` | 155-199 | `~/sandbox/dissertations/Dissertations`, `~/sandbox/relative/Foo` (empty). The account `myuser` exists in the image. |
| `permissions` | 201-240 | `~/sandbox/root-demo/foo` (17 bytes, mode 744; run the lesson in `docker.sh root` so root owns it); `~/practice/scratch`, `~/practice/Lab/Bar`, `~/practice/Lab/Baz`. The `#` blocks need the user and group `git` (made by `root-setup.sh`). |
| `archives` | 241-276 | `~/sandbox/zip-demo/Foo` (empty), `tar-demo` (Foo with a b c d/e), `untgz/Foo.tgz`; `~/practice/scratch`; the practice `Foo` also holds `Bar` and `Xyzzy/Something`. |
| `links` | 277-333 | `~/sandbox/links-demo` (a b c d/e), `~/sandbox/links-broken` (b, B and d/b one file, `Dee -> d`, `MyThesis.doc -> a`). |
| `disk` | 334-345 | `/tmp/dutest` (a directory with a space in its name, a hidden one). `/mnt/files-disk` is a second file system. |
| `softpaths` | 346-370 | `~/sandbox/softlinks/Foo` (a b c d/e). |
| `diff` | 371-386 | `~/sandbox/diff` holds `Step02.md`, `Step02.bak`, `orig.conf`, `new.conf`; `~/practice/scratch`. |

## Image pieces

- `build.sh` (image build, root): the account `myuser` with the group `mygroup` and home `/home/myuser` (mode 0755, password locked), so `cd ~myuser` and the printed `/home/myuser` work as printed; `/var/log/dmesg` (the 15 lines of the book's `tail` examples under a few boot lines) and `/var/log/syslog` (11 lines), owned by `learner` so that a second terminal can append a line while `tail -f` runs.
- `root-setup.sh` (root exercise environment only): the system user and group `git` for the `chown`/`chgrp` blocks.
- `runtime.conf`: `tmpfs /mnt/files-disk 8m`. A real second file system, so `df` lists a device other than the root and `ln` across the two fails with `Invalid cross-device link` (an extra assertion of the first `df` row). No capability, sysctl or mount privilege is granted. The learner has no sudo and no mount rights.
- No packages beyond the common image: `zip` and `unzip` (Info-ZIP), `tar`, `gzip`, `less`, `tmux` and the GNU tools are already there. No services, peers or machines.

## How the replay works

`run.py` (started by `replay.sh` as root) reads the scenario table in `scenarios/*.py`. For each scenario it runs the reader's own `lab reset` and `lab prepare files LESSON`, then starts one persistent Bash per user, so `cd`, `$?` and background jobs carry from row to row. The learner session has an empty capability set and `no_new_privs`; the root session is the root exercise environment. A row is `R(catalog id, the printed command, ...)` with assertions on stdout, stderr, the exit status and the files; `engine.py` documents the keywords. Every row writes its own report line (command, status, assertion count, diagnostic). Commands run with their standard input closed.

The five terminal rows (`less`, `tail -f`, Ctrl-C, `unzip` with the replace prompt) run in tmux on a real pseudo-terminal as the reader's login shell (`bash -l`, the reader's `.bashrc`, TERM `xterm-256color`, 10 lines high) and assert the screen. The `unzip` row first changes `Foo/a`, answers `A` at the prompt and checks that the archived (empty) file came back.

`scenarios/_h.py` has `printed(command)`: the output the book itself prints under a prompt line. Many rows compare the real output with the book's text, so the chapter and the replay cannot drift apart.

Run one scenario while you work (the image is rebuilt, which takes seconds):

```sh
bash exercises/linux/env/docker.sh run --root files -- bash -c \
  '. /book/exercises/linux/env/lib.sh; lab_report_init /tmp/r.tsv; python3 -I /book/exercises/linux/labs/files/run.py /tmp/r.tsv links; cat /tmp/r.tsv'
```

The gate is `bash exercises/linux/env/docker.sh check files`.

## Adaptations (stale text and how it was handled)

| Row | Printed text and what happened | Handling |
| --- | --- | --- |
| C-Step02-223 | `cd scratch` at the start of the permissions Try it. The previous block ends in `~/practice/Lab/Baz`; there `cd scratch` prints `cd: scratch: No such file or directory` (status 1). The replay asserts this failure before it runs the final text. | Book: `cd ~/practice/scratch`. |
| C-Step02-036 | The Note said the vi keys `/`, `?`, `n` and `p`, and `G` and `0`, work in `less`. In less a bare `p` jumps to the top (a count before it makes it a percentage) and `0` only starts a count. | Book: names `/`, `?`, `n`, `N` and `G` (end) and `g` (top), which the replay checks on the screen. |
| C-Step02-064 | `sort -k 3 *` prints `Combine brakes  400` before the three `Truck   tires   400` lines. In the image (en_US.UTF-8) it comes last of the four; `sort -b -k 3 *` gives the printed order. `sort -k 2 *` and every other sort example match the book. | Book: a sentence in the existing locale Note. The replay asserts the real order. |
| C-Step02-368 | The Check says `ls d/f` prints `e  f`. That was true before `d/g` existed; after the whole sample `ls d/f` prints `e  f  g` (`d/f` is `d`). | Catalog observable only. The replay asserts `e f g`, and row 365 asserts the earlier `e f`. |
| C-Step02-371 | `diff Step02.bak Step02.md` needs the author's backup. | Provisioned: the lesson makes `Step02.md` (this chapter) and `Step02.bak` (without the four-line paragraph) in `~/sandbox/diff`, so the printed command runs as printed and exits 1 with a real hunk (`NNNaMMM,PPP` and four `> ` lines). The book's own numbers (`1285a1286,1291`) stay historical. |
| C-Step02-162, -163, -185 | `cd ~myuser`, `/home/myuser` | Provisioned: the account `myuser`. The `pwd` rows for the learner's own home print `/home/learner`; the book prints the author's `/home/myuser` there. |
| C-Step02-202 to -219 | `#` prompt, user and group `git` | Provisioned: a root session in the root exercise environment, with `git` made by `root-setup.sh`. The denial rows (216, 237) fail for real: `./foo` has no execute bit even for root, `./foo2` as the learner. |
| C-Step02-037 to -040 | `/var/log/dmesg`, `/var/log/syslog` | Provisioned in the image (see above). |

Outputs that the book prints for the author's machine (a home directory listing, `/etc/init.d`, dates, sizes, `df` device names, `ls` in columns) are not compared; the replay asserts their shape instead (columns of `ls -l`, owner `root`, the `Filesystem` header, tab-separated `du` lines). `ls` writes one name per line when its output goes to a file, so rows that show the book's column layout assert the set and order of the names.

## Not covered

The seven catalog rows with no result: 034 (FreeRDP script description, the script is only displayed), 084 (`rename` note), 200 (FreeBSD listing, platform-excluded), 209 (octal table), 249 (other compressors named), 336 (`mount` note), 358 (`find` note).
