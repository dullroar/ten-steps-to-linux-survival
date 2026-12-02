# Practice directory

The examples in the book use the folders `Foo` and `Invoices`. This page shows how to make them in a safe place, restore them and start again.

## Start

From the book directory, run:

```sh
bash exercises/linux/workspace.sh start
cd "$(bash exercises/linux/workspace.sh path)"
```

This makes `~/practice` with `Foo` and `Invoices` inside. Nothing else in your home directory changes. To use another place, give it as the last argument or set `PRACTICE_ROOT`:

```sh
bash exercises/linux/workspace.sh start "$HOME/my practice"
```

The script `samples/setup [ROOT]` does the same work for the root you name.

## Restore and repeat

| Command | Effect |
| --- | --- |
| `workspace.sh restore` | Rewrites `Foo` and `Invoices`. Your other files stay. |
| `workspace.sh reset` | Deletes the practice root and builds it again. |
| `workspace.sh path` | Prints the practice root. |

`reset` deletes only a root that `workspace.sh` made. It refuses any other directory, and `start` refuses a non-empty directory that is not a practice root.

## Check the setup

```sh
bash exercises/linux/test_workspace.sh
```

The test runs twice under a temporary home, in a path with spaces. It checks the files, the invoice totals (trucks 1500, combines 4400, tractors 3300) and that nothing outside the root changes.

## Check the exercises

```sh
python3 exercises/linux/verify.py GROUP...
python3 exercises/linux/verify.py --all
python3 exercises/linux/test_verify.py   # test the verifier itself
```

A group is a folder `exercises/linux/cases/<group>/` with files `NAME.case`. Each case runs in a new temporary directory with a temporary `HOME`, `LC_ALL=C`, a clean environment and a time limit (20 s; `@timeout N`, at most 120 s). The run fails for a missing group, a group with no case, an unknown inventory ID, an output mismatch, an unexpected exit status or a time-out. Commands that need privilege (`sudo`, `mount`, `apt` and similar) are refused.

### Case format

A case file is a list of sections. A section starts with `@name` at the start of a line. Lines before the first section may be `#` comments.

| Section | Meaning |
| --- | --- |
| `@inventory ID...` | Required. The inventory IDs the case covers. |
| `@source REF` | Take the commands from the chapter. `REF` is an inventory ID (`Step01-b02`: the second fenced block of `Step01.md`) or `File.md:LINE`. Only lines that start with `$ ` run. Output lines are ignored. |
| `@pick 1,3` | Run only these commands of the block (counted from 1). |
| `@replace OLD => NEW` | Change text in the commands, for example to use a local fixture. `OLD` must be present. |
| `@script` | Commands in the body, instead of `@source`. |
| `@fixture practice` | Start in a new practice root made by `samples/setup`. Default is an empty directory. |
| `@needs PATH...` | Fail with "missing fixture" if a path is not there before the run. |
| `@keys` | Keystrokes sent on standard input. `<Esc>`, `<CR>`, `<Tab>`, `<BS>`, `<Space>` and `<C-x>` become the key. |
| `@exit N` | Expected exit status of the script (default 0). The script runs with `set -e`; add `@no-errexit` when a failing command is the point of the lesson. |
| `@stdout` | Exact standard output (final newlines ignored). |
| `@stdout-contains`, `@stdout-not-contains`, `@stderr-contains` | One required (or forbidden) text for each body line. |
| `@file PATH` | Exact content of a file the commands saved. `@file-contains PATH` checks lines. `PATH` stays inside the working directory. |
| `@timeout N` | Seconds before the case is stopped. |
| `@note` | Free text. |

Example, for an intended error:

```
@inventory Step01-b03
@fixture practice
@script
./hello.sh
@no-errexit
@exit 126
@stderr-contains
Permission denied
```

For a terminal-only lesson (for example vi), run the editor in batch mode, send the reader's keystrokes with `@keys`, and check the saved file with `@file`.

## Practice lab in Docker

The lab is a disposable Linux userspace. The ordinary setup above works without it. You need Docker with a running engine. The first build needs the network (packages are fetched once); after that, the lab itself has no network.

### Host: build and start

From the book directory:

```sh
bash exercises/linux/env/docker.sh build   # once, and after you change a file
bash exercises/linux/env/docker.sh shell   # a new container with a terminal
```

`shell` starts Bash as the user `learner` (home `/home/learner`) in `~/practice`, with `Foo` and `Invoices` ready. The book is in `/book` and is read-only. Nothing from your computer is mounted, there is no Git history, no Docker socket and no network.

| Command | What it opens |
| --- | --- |
| `docker.sh shell` | The practice shell above. |
| `docker.sh shell GROUP` | The same, with the helper services and files of one chapter group (`start`, `files`, `search`, `editor`, `network`, `operations`, `admin`). A group that needs its own environment, such as `admin`, gets it here. |
| `docker.sh shell all` | The services of every group that shares the common environment. |
| `docker.sh root [--as root\|learner] [GROUP]` | The root exercise environment: a separate container where `sudo` works (as `learner`) or you are root (default). Use it only for the examples that need privilege: package installs, service control, `chown` at a `#` prompt. The examples that must fail with `Permission denied` belong to `docker.sh shell`. |
| `docker.sh machine up GROUP` then `docker.sh machine shell GROUP` | A machine with a real init, for `sudo reboot` and `sudo shutdown -h now`. See below. |

### Inside the container

```sh
lab list                  # the lab groups
lab list GROUP            # the lessons of a group
lab prepare GROUP [LESSON]  # seed the fixtures of a lesson in ~/practice
lab reset                 # delete ~/practice and build Foo and Invoices again
lab where                 # print the practice root
exit                      # leave: the container is removed
```

`lab reset` is the same as `bash /book/exercises/linux/workspace.sh reset`. In your interactive shell `lab` is a small function (see `env/learner.bashrc`): it runs the reset from `/` and then puts your shell back in the directory you were in, or in `~/practice` if that directory is gone, so typing `lab reset` inside `~/practice` prints no error. Scripts and `bash -c` use the program of the same name. `exit` removes the container and everything you did in it. Running `docker.sh shell` again starts from the initial state. Press Ctrl-C to stop a running command; it does not close the shell.

### Machines: reboot and shutdown

Some lessons end with `sudo reboot` or `sudo shutdown -h now`. A machine is a container whose first process is a real init that the lesson provides.

```sh
bash exercises/linux/env/docker.sh machine up GROUP       # boot it
bash exercises/linux/env/docker.sh machine shell GROUP    # enter it (add --root for root)
sudo reboot                                               # your session ends; the machine boots again
bash exercises/linux/env/docker.sh machine shell GROUP    # enter it again
bash exercises/linux/env/docker.sh machine status GROUP   # state, boots, exit code
sudo shutdown -h now                                      # the machine stops and stays stopped
bash exercises/linux/env/docker.sh machine down GROUP     # remove it
```

`sudo reboot` ends your session and the machine boots again by itself, even after the shell that ran `machine up` has exited or its terminal is closed: the launcher starts a small restart supervisor of its own (a separate process in its own session) that waits for the machine and starts it again only after a reboot. `sudo shutdown -h now` ends the session and the machine stays down until you run `machine up` again (after `machine down`). Each user and each checkout gets its own machine: the default name carries your user id and a short hash of the checkout path. To choose the name yourself set `LAB_MACHINE_INSTANCE`. `machine name GROUP` prints the container name. The test `reader_machine_test.py` (run by `docker.sh selftest`) follows these commands on a real terminal.

Files you change outside `/run` and `/tmp` survive a reboot. Processes and files in `/run` and `/tmp` do not. `machine down` is the cleanup.

### Check the lab

```sh
bash exercises/linux/env/docker.sh smoke      # build, enter, check identity, tools and reset
bash exercises/linux/env/docker.sh test       # workspace test, verifier tests, all cases, dispatcher self-test
bash exercises/linux/env/docker.sh check GROUP   # replay a group, run its cases, check the results
bash exercises/linux/env/docker.sh check all
bash exercises/linux/env/docker.sh run [--root] [GROUP] -- COMMAND...   # one command, no terminal needed
bash exercises/linux/env/docker.sh info       # image tag, base digest, tool versions
```

The image tag comes from the contents of the book files, so a changed file gives a new image and another checkout never uses yours. Reports and run state go to `~/.local/state/ten-steps-linux-lab` (set `LAB_STATE_DIR` to change it). `exercises/linux/env/CONTRACT.md` describes how a chapter group plugs into these commands.

Set `PRACTICE_IMAGE` to use another image. An image that `docker.sh build` made is used as it is. Any other image (for example `ubuntu:24.04`) gets `exercises` and `samples` as read-only mounts, as in the first version. A lesson that needs BusyBox can use the `busybox` image the same way. Windows Sandbox can host a Windows-side walkthrough; this step does not need it.
