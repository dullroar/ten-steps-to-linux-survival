---
gist: "Read me when: working on runnable Bash exercises in the original Linux book."
---

# Ten Steps to Linux Survival at the command prompt

The terminal sessions are mostly fenced text. The images directory holds Merv artwork and a license badge. Replace demonstrations of command output with guided practice where they teach the command. Keep the artwork. Start from the author’s Markdown and existing sample data. Make each case prove something the reader can observe.

The [goal](./goal.md) gives the reader outcome. The [specification](./spec.md) defines the acceptance checks.

## Steps

| Step | Deliverable | Depends on |
| --- | --- | --- |
| [01-inventory](./steps/01-inventory.md) | Map each worked example to its source | Start here |
| [02-workspace](./steps/02-workspace.md) | Build a repeatable practice directory | 01-inventory |
| [03-verifier](./steps/03-verifier.md) | Check commands and results in an isolated shell | 02-workspace |
| [04-intro](./steps/04-intro.md) | Introduce the practice shell | 03-verifier |
| [05-shell](./steps/05-shell.md) | Try shell built-ins and environment changes | 03-verifier |
| [06-files](./steps/06-files.md) | Work with files, links and archives | 03-verifier |
| [07-find](./steps/07-find.md) | Find files by their attributes | 03-verifier |
| [08-grep](./steps/08-grep.md) | Search and summarize invoice contents | 03-verifier |
| [09-pipes](./steps/09-pipes.md) | Build a pipeline and inspect each stage | 03-verifier |
| [10-vi](./steps/10-vi.md) | Edit a file in vi and verify the saved result | 03-verifier |
| [11-network](./steps/11-network.md) | Practice the networking examples locally | 03-verifier |
| [12-process](./steps/12-process.md) | Observe a process and read its log | 03-verifier |
| [13-help](./steps/13-help.md) | Find command help and interpret it | 03-verifier |
| [14-scripts](./steps/14-scripts.md) | Try loops, signals and exit codes | 03-verifier |
| [15-appendix](./steps/15-appendix.md) | Run the appendix examples | 03-verifier |
| [16-book-build](./steps/16-book-build.md) | Regenerate and inspect the reader editions | 04-intro, 05-shell, 06-files, 07-find, 08-grep, 09-pipes, 10-vi, 11-network, 12-process, 13-help, 14-scripts, 15-appendix |
| [17-verify](./steps/17-verify.md) | Replay the complete book from a clean checkout | 16-book-build |

## Scheduling

The workspace and verifier land first. Chapter steps then own disjoint sources and case directories and may run in parallel. Rebuild shared reader outputs once after all chapters merge.

From the repository root with the sibling driver installed, run:

```sh
../ralph-looper/ralph-looper --repo . --plan interactive-shell
```

## Loop environment

These facts are true for the machine that runs the loop. They are not reader requirements.

- On `PATH`: `python3` (standard library only), `bash`, `make`, `pandoc` 3.1, `vim`, `ex`, `ed`, `man`, `tar`, `awk`, `nc`, `docker`, `xelatex` and `makeindex` (TeX Live). `zip`, `unzip` and a host `busybox` are not installed. Use the `busybox` Docker image if a lesson needs BusyBox.
- You cannot install packages. If a tool is missing, write its name under "Resume notes" and end with `blocked`.
- To run a tool that the shell rules refuse, put the command in a script file inside your `touches` and run it with `bash` or from `python3`.
- Record each reproduced defect in `exercises/linux/cases/<group>/defects.md`, one table row for each defect: inventory ID, original location, failing input, expected behavior, passing case.
- If a shared file outside your `touches` (for example `verify.py`, `inventory.tsv`, `samples/setup`) has a defect that stops your gate, do not change it. Write the file, the failing input and the necessary change under "Resume notes", commit, and end with `blocked`. The operator repairs shared files.
- Commit only source files. Do not commit build output, logs or temporary directories.
