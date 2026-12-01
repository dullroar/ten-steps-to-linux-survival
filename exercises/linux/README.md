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

## Disposable environment (optional)

Docker gives a clean Ubuntu userspace. The ordinary setup above works without it.

```sh
bash exercises/linux/env/docker.sh shell   # new container, fixtures ready
bash exercises/linux/env/docker.sh test    # run the check in a container
```

Exit the shell to remove the container. Run `shell` again to reset. Set `PRACTICE_IMAGE` to use another image. A lesson that needs BusyBox can use the `busybox` image the same way. Windows Sandbox can host a Windows-side walkthrough; this step does not need it.
