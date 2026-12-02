# Lab: start (Step-1.md, Step00.md, Step01.md, Colophon.md)

Run me when: you work on the introduction, "Some History" or "Come Out of Your Shell", their lessons, or their replay.

The lab runs every Linux example of the start chapters as the reader types it, in the reader image, and proves the result. The catalog (`../../coverage/catalog/start.tsv`) has 104 rows. 94 are bound rows (56 exercises, 12 checks, 11 keys, 6 variations, 5 scripts and 4 intended errors; the rest of the 104 are artwork, Windows or BSD text and one historical listing, with a reason each). The replay runs the 94 bound rows in 15 scenarios.

## For the reader

From the book directory on the host:

```sh
bash exercises/linux/env/docker.sh shell start     # the practice shell, plus the SSH peer named remotehost
```

Inside the container:

```sh
lab list start                  # the lessons
lab prepare start LESSON        # the fixtures of one lesson; safe to repeat
lab prepare network ssh-keys    # key login to remotehost's accounts (the network lab's lessons work from any group)
lab reset                       # a fresh ~/practice (Foo, Invoices)
```

| Lesson | State it leaves |
| --- | --- |
| `clean` | The files that the Try-it boxes of these chapters create (`a.txt`, `tree.txt`, `flat.txt`, `help.txt`, `hello.sh`, `myscript`, `set.txt`, `header.tex`, `bin`, `Documents`, `lsa` in `~/practice`; `~/Documents`; the clone `~/ten-steps-to-linux-survival`) are gone. |
| `samples` | `~/practice/myscript` (prints `FOO=$FOO`) and `~/practice/header.tex` (`Plain text`): the two files that sample commands name before their Try-it box makes them. |
| `documents` | `~/Documents` holds `Disabled User Accounts.csv`, `LOLcatz.jpg`, `MyResume.md` and an empty `elsewhere/`, as in "Getting Lazy". The folder is kept and its contents rebuilt, so a shell that is inside it stays valid. |
| `history` | `~/.bash_history` exists, written by a real interactive Bash that ran two commands and exited. |

SSH lessons come from the network lab: `lab prepare network ssh-keys` (login with the lab key; `remotehost` is not yet in `known_hosts`, so the first `ssh remotehost` asks the fingerprint question), `ssh-first-connection` (no key, empty `known_hosts`: the question, then the password `mypassword` for `myuser` or `learnerpw` for `learner`), `forget-hosts` (only `known_hosts` is deleted). `ssh-keygen -R remotehost` forgets one host by hand.

## What runs where

| Name | What it is |
| --- | --- |
| `remotehost` | The network lab's SSH peer in its own container on the private lab network (`peers/remotehost/` here runs the network lab's scripts, see `../network/README.md`, "Reuse the SSH peer"). `sshd` with a fresh host key at every start; accounts `learner` and `myuser`; the lab key is accepted for both. |
| `/opt/lab/start/ten-steps-to-linux-survival.git` | The fixture Git repository for the printed `git clone` (below). Built by `build.sh` from the baked book: `exercises/linux/workspace.sh`, `verify.py`, `inventory.tsv`, `cases/intro/`, `samples/setup`, `Step-1.md`. One commit, no project history. Owned by `learner`, so no Git trust setting is needed. |

No service and no `runtime.conf`: the lab asks for no sysctl, tmpfs or capability.

## The replay

`replay.sh` calls `replay.py`, which reads `scenarios.txt` (the scenario names are the `binding` of the catalog rows; each row names its catalog ID). It is the network lab's engine with two additions: several named terminals (`session=tty:NAME`) and Tab-completion rows (`cmd @keys TEXT`, then `key Tab`). The command of a row is the text the book prints at the row's locator (prompt removed) unless the row says `cmd`. The expected status is the catalog's.

- A scenario starts with `lab prepare` for its lessons, then runs its rows in order. `session=pipe` rows share one non-interactive Bash (so `cd`, `PATH` and `FOO` carry over as in the book); stdout and stderr go to separate files. `session=tty` rows share an interactive login Bash on a real terminal (tmux, `TERM=xterm`, the reader's `.bashrc`, prompt `learner@lab:...$`); the screen is what is asserted. The user is `learner` with no capabilities and `no_new_privs`.
- Rows that the catalog calls interactive (`ps -AH`, `ps -a`, `help`, `type`, `set`, `echo $HOME`, `whoami`, `ls` and the keys rows) run on the terminal. Rows that need separate stdout and stderr or exact files run in the pipe session.
- `setup` lines are harness lines that restore a row's start state (the catalog `start_state`). They are not reader actions.
- The status of a terminal row is read with `echo RC:$?` after it ended. That line is in the shell's history. A `history` listing is therefore asserted from the screen before the status is read.

## Adaptations

| Printed | In the lab | Why |
| --- | --- | --- |
| `git clone https://github.com/dullroar/ten-steps-to-linux-survival && cd ten-steps-to-linux-survival` | `git clone /opt/lab/start/ten-steps-to-linux-survival.git && cd ten-steps-to-linux-survival`. `Step-1.md` prints both. | No network at runtime, no project history in the image. The GitHub command stays the instruction for a reader outside the lab. |
| `ssh myuser%mypassword@remotehost` | Run as printed. `Step-1.md` has a note. | OpenSSH has no `user%password` form (it is `smbclient` syntax). `ssh` sends `myuser%mypassword` as the user name, asks three times for a password and ends with `Permission denied (publickey,password).`, status 255. The audit guessed this and the replay proves it on a real terminal. |
| `type ls` | Run as printed in the reader's interactive shell. | The learner `.bashrc` defines no alias, so `ls is /usr/bin/ls`, a file, as the book says. A default Ubuntu desktop shell would print an alias. |
| `./hello.sh` with a missing interpreter | Run as printed. `Step01.md` names the Bash 5.2 wording. | Bash 5.2 prints `cannot execute: required file not found`, status 127. The book said `bad interpreter: No such file or directory`, which older Bash printed. |
| `FOO=myval /home/myuser/myscript` (two samples) | `FOO=myval ~/practice/myscript`, the script of the Try-it box. `Step01.md` prints this. | `/home/myuser` is the author's home. `lab prepare start samples` makes the script ahead of the box. |
| Now type `ls Dis` and press `Tab` | `ls elsewhere/Dis` and `Tab`. `Step01.md` says this. | The step before moves `Disabled User Accounts.csv` into `elsewhere/`, so nothing in the current directory starts with `Dis` and `Tab` completes nothing. |
| `ls` in `~/Documents` shows `Disabled User Accounts.csv  elsewhere ...` | `'Disabled User Accounts.csv'   elsewhere   LOLcatz.jpg   MyResume.md` | Current `ls` quotes a name with spaces on a terminal. The order is the reader's `en_US.UTF-8` order. |
| `echo $USER`, `whoami`, `echo $HOME`, `set` | Show `learner`, `/home/learner`, Bash 5.2 | The book's `myuser` and `4.3.11` are the author's historical output. |
| `uname -rv` | Asserts the stable form `RELEASE #BUILD DATE` and that it equals `uname -r` plus `uname -v` | The kernel is the host's. The four historical strings of the Colophon are recorded output. |
| Process lists (`ps -AH`, `ps -a`, `ps -x`) | Assert the header, the shell's row, the nesting by indentation | PIDs, times and names vary; the container shows `docker-init`, `entry.sh` and `tmux` where the book shows kernel threads. |

## Legacy cases

`cases/intro` and `cases/shell` run in the gate (`check start`). `intro/ps` ran `ps -a > all.txt` under `set -e`; `ps -a` prints its header and exits 1 when no process has a terminal, so the case failed without a terminal (the image ran the legacy suite through a PTY wrapper). The case now accepts status 0 or 1 for that command and still asserts the header in `all.txt`. It passes with a terminal (the gate) and without (`bash exercises/linux/env/docker.sh run -- python3 -I /book/exercises/linux/verify.py intro`).

## Run it

```sh
bash exercises/linux/env/docker.sh check start        # the replay, the legacy cases, the results check
```

`STARTLAB_ONLY=start/hidden,start/colophon` limits the replay to some scenarios and `STARTLAB_DUMP=/tmp/dump.txt` writes each row's output (both inside the container, for debugging).
