# Ten Steps to Linux Survival Curriculum

This is the self-study route for *Ten Steps to Linux Survival*. It goes with the book and with *Ten Steps to Linux Survival Study Guide*. You read the book, work one guide unit at a time in a practice lab, and keep a short log. The route has 28 modules and one capstone. You can finish it alone, at your own pace, with no teacher.

Each module names three things: what to read in the book, which units of the study guide to work, and the lab commands that make the practice files. The book tells the story. The guide gives you the exact commands to type and the output to expect. This curriculum tells you the order and how to know that you are ready for the next module.

## Audience and prerequisites

**Who this is for.** You are new to Linux. You may have used Windows or macOS, but you have never lived at a Linux command prompt. You want to be able to find your way, read the messages, and fix small things alone.

**What you need to know first.** You can type, save a file on your own computer and follow a numbered list. You do not need any programming. Every unit explains each command the first time it appears.

**What you need on your own computer (the host).** The practice lab runs in Docker. You need:

- A working Docker engine that you can reach from a terminal. The first build needs the network, because it downloads packages once. After that, the lab itself has no network.
- Bash on the host, to type the launcher commands. On Windows, use a Linux terminal such as the one in WSL.
- A copy of the book's repository. Clone it or download it, then open a terminal in its top folder (the book directory).
- A text file on your own computer for your learning log. The lab container is thrown away when you leave it, so the log must live outside it.

**Two places to type.** Every code block in this curriculum has a label.

- *Host shell:* is the terminal on your own computer, in the book directory. You use it only to build and start the lab.
- *Container Bash:* is the Bash prompt inside the lab. It looks like `learner@lab:~/practice$`. Nothing you do there touches your computer. Typing `exit` removes the container and everything in it.

The host commands are these. The first is needed once. Each module tells you which "start" line to use.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh build
bash exercises/linux/env/docker.sh shell start
```

The word after `shell` is the lab group: `start`, `files`, `search`, `editor`, `network`, `operations` or `admin`. A few units need a root prompt or a machine with its own init. Those units print the exact host command, and the module shows it too.

Inside the lab, three commands help you.

*Container Bash:*

```sh
lab list
lab prepare start clean
lab reset
```

`lab list` shows the groups. `lab prepare GROUP LESSON` makes the files that one unit needs. `lab reset` deletes `~/practice` and builds it again with the folders `Foo` and `Invoices`.

**Pace.** The times below are estimates for a first-time reader who does every step. Your time will differ. A module is a good size for one sitting. Some readers like two modules in a sitting, others one module over two sittings. Plan sessions that you can keep. Do not rush a module that failed its checkpoint. Do not skip the writing: the predictions are where you learn.

The modules add up to about 54 hours, plus about 1 hour for the capstone. That is roughly 28 sessions of two hours. The units are small. If you stop in the middle of a module, write in your log which unit you did last.

## Outcomes

When you finish, you can do these things on your own, in a Linux shell, and check each one.

- Start a disposable Linux lab, and put it back to a clean state.
- Tell what a command is (built-in, program or script), where the shell finds it, and what its environment is.
- Move around the file tree. List, view, sort, copy, move, remove, link, pack and compare files. Read and change permissions.
- Find files with `find`, find text with `grep`, pick columns with `awk`, and join commands with pipes and redirection.
- Edit a text file with `vi` and `nano`, and make a change to text with `sed`.
- Use the network tools: `ping`, `traceroute`, name lookups, a web fetch, mail, `ssh`, `scp` and `rsync`. Say why you never pipe a stranger's script into a shell.
- Find a process, watch it, stop it, and read the logs and the `/proc` folder.
- Read a manual page, search inside it and find the right command with `apropos`.
- Use the administration basics: `/etc`, services, packages, `which`, `locate`, `cron`, signals and exit status. Chain commands with `&&` and `||`.
- Read an error message, predict what a command will do and explain a difference when your prediction is wrong.

## Route

Work the modules in order. Each module has the same eight fields.

- **Prerequisites** are the modules you finish first.
- **Time** is a self-paced estimate.
- **Read** points at book headings. The link text is the heading as the book prints it. The book's file is named in the link. In a PDF or EPUB, find the heading by its name in *Ten Steps to Linux Survival*.
- **Guide** points at units of *Ten Steps to Linux Survival Study Guide*. In a PDF or EPUB, find a unit by its ID, which the unit heading prints, for example `U-Step02`.
- **Lab** shows the start commands and the `lab prepare` lines. Coverage IDs name the book examples that the lab has run. The units show which ID goes with which command.
- **Checkpoint** is a test you can judge alone. Close the guide, answer, then compare with the `Answer:` line of the unit.
- **Remediation** says what to repeat if the checkpoint fails.
- **Evidence** says what to save in your learning log (see "Evidence log").

### Module M01: Start the lab and your practice directory {#m01}

**Prerequisites:** None.

**Time:** 90 minutes.

**Read:** [Introduction](../Step-1.md#introduction) and [Conventions](../Step-1.md#conventions)

**Guide:** [U-Step-1](study-guide/start.md#u-step-1) and [U-Step-1-conventions](study-guide/start.md#u-step-1-conventions) (*Ten Steps to Linux Survival Study Guide*)

**Lab:** Build and start the lab, then make the first files. Coverage: C-Step-1-005..C-Step-1-013 and C-Colophon-001.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh build
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare start clean
```

**Checkpoint:** Without looking, answer: why does `ls` show only `Foo` and `Invoices` and not the clone of the repository? What does `head -1 tree.txt` print? You also built the lab and typed `whoami` and `uname -rv` yourself.

**Remediation:** Repeat the Trace of U-Step-1. If the prompt is not `learner@lab`, you are on the host: type the second host command. If you are lost, type `exit` and start again, because a new container is always clean.

**Evidence:** Two log lines (see the log format below): one for your `uname -rv` prediction and one for the `ls` prediction.

### Module M02: Another machine, and what runs in a terminal {#m02}

**Prerequisites:** M01.

**Time:** 75 minutes.

**Read:** [How to Get There from Here](../Step-1.md#how-to-get-there-from-here), [Some History](../Step00.md#some-history) and [Why Does This Matter?](../Step00.md#why-does-this-matter)

**Guide:** [U-Step-1-ssh](study-guide/start.md#u-step-1-ssh) and [U-Step00](study-guide/start.md#u-step00)

**Lab:** The `start` lab also starts a second container named `remotehost` for `ssh`. Coverage: C-Step-1-014..C-Step-1-019 and C-Step00-003..C-Step00-005.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare network ssh-first-connection
```

**Checkpoint:** Answer without looking: after `ssh myuser@remotehost`, which command proves that you are on another machine, and what does it print? Why is your own shell missing from `ps -a`?

**Remediation:** Repeat U-Step-1-ssh. If you are asked no host-key question, run `lab prepare network ssh-keys` to forget the key. If you cannot resolve `remotehost`, you did not start the lab with the group `start`.

**Evidence:** A log line with the two names you saw (`hostname` and `whoami` on the other machine) and a line with the row count of `ps -a`.

### Module M03: Built-in commands and your first script {#m03}

**Prerequisites:** M01.

**Time:** 75 minutes.

**Read:** [Come Out of Your Shell](../Step01.md#come-out-of-your-shell) and [bash Built-Ins](../Step01.md#bash-built-ins)

**Guide:** [U-Step01](study-guide/start.md#u-step01) and [U-Step01-shebang](study-guide/start.md#u-step01-shebang)

**Lab:** Coverage: C-Step01-001..C-Step01-014.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare start clean
```

**Checkpoint:** Answer without looking: what does `type cd` print and what does it tell you? A script file is executable but `./hello.sh` fails with status 127. What is the cause?

**Remediation:** Repeat the Vary part of U-Step01-shebang and read the first line of the script with `cat`.

**Evidence:** A log line with your two `type` results and one with the exact error text of the broken script.

### Module M04: The environment and variables {#m04}

**Prerequisites:** M03.

**Time:** 2 hours.

**Read:** [Everything You Know is (Almost) Wrong](../Step01.md#everything-you-know-is-almost-wrong) and [You're a Product of Your Environment (Variables)](../Step01.md#youre-a-product-of-your-environment-variables)

**Guide:** [U-Step01-environment](study-guide/start.md#u-step01-environment), [U-Step01-variables](study-guide/start.md#u-step01-variables), [U-Step01-substitution](study-guide/start.md#u-step01-substitution) and [U-Step01-histignore](study-guide/start.md#u-step01-histignore)

**Lab:** Coverage: C-Step01-015..C-Step01-044.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare start clean
```

**Checkpoint:** Answer without looking: why does `echo $home` print an empty line and not an error? After `FOO=myval ./myscript`, why is `FOO` empty in your own shell? What is the difference between `FILETYPE=$(file ...)` and a plain `file ...`?

**Remediation:** Repeat U-Step01-variables and write the `after:` line before you run it. Then repeat U-Step01-substitution.

**Evidence:** A log line with your prediction of the `after:` line and what you saw, and your `history` list for U-Step01-histignore.

### Module M05: Who you are, where programs live, and Tab {#m05}

**Prerequisites:** M04.

**Time:** 105 minutes.

**Read:** [Who Am I?](../Step01.md#who-am-i), [Paths (a Part of Any Balanced Shrubbery)](../Step01.md#paths-a-part-of-any-balanced-shrubbery) and [Getting Lazy](../Step01.md#getting-lazy)

**Guide:** [U-Step01-user](study-guide/start.md#u-step01-user), [U-Step01-path](study-guide/start.md#u-step01-path), [U-Step01-lazy](study-guide/start.md#u-step01-lazy) and [U-Step01-hidden](study-guide/start.md#u-step01-hidden)

**Lab:** Coverage: C-Step01-045..C-Step01-077.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare start documents
lab prepare start history
```

**Checkpoint:** Answer without looking: which one do programs trust, `$USER` or `whoami`? Which step made `mytool` findable? What do `.` and `..` mean in a listing?

**Remediation:** Repeat U-Step01-path and print `PATH` before and after your change. For Tab, repeat the Trace of U-Step01-lazy slowly.

**Evidence:** A log line with the last entry of `PATH` before and after, and the one-line output of `ls -a | grep -x .hidden`.

### Module M06: Where things live, and listing files {#m06}

**Prerequisites:** M05.

**Time:** 2 hours.

**Read:** [File Under "Directories"](../Step02.md#file-under-directories), [Looking at Files](../Step02.md#looking-at-files) and [A Brief Detour Around Parameters](../Step02.md#a-brief-detour-around-parameters)

**Guide:** [U-Step02](study-guide/files.md#u-step02), [U-Step02-listing](study-guide/files.md#u-step02-listing) and [U-Step02-parameters](study-guide/files.md#u-step02-parameters)

**Lab:** Coverage: C-Step02-001..C-Step02-032.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files orientation
lab prepare files listing
lab prepare files parameters
```

**Checkpoint:** Answer without looking: what does `reset` do to the files you made in `~/practice`? In `ls -l`, how do you tell a file from a directory? Why can you not tell a short option from its long form by the output?

**Remediation:** Repeat U-Step02-listing and name the owner, the size and the first character of two lines of `ls -l`.

**Evidence:** One `ls -l` line of yours with the owner and size marked, and what `ls` showed after the reset.

### Module M07: Look inside, make stand-ins and sort {#m07}

**Prerequisites:** M06.

**Time:** 150 minutes.

**Read:** [More Poking at Files](../Step02.md#more-poking-at-files) and [Sorting Things Out](../Step02.md#sorting-things-out)

**Guide:** [U-Step02-viewing](study-guide/files.md#u-step02-viewing), [U-Step02-standins](study-guide/files.md#u-step02-standins), [U-Step02-sorting](study-guide/files.md#u-step02-sorting) and [U-Step02-sorting-numeric](study-guide/files.md#u-step02-sorting-numeric)

**Lab:** The sorting units use the three invoice files. Coverage: C-Step02-033..C-Step02-079.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files viewing
lab prepare files standins
lab prepare files sorting
```

**Checkpoint:** In the folder `~/practice/Invoices`, `cat * | wc -l` must print 11, and `sort * | head -n 2` must print two `Combine` lines. Then answer: how do you leave `less`? What does `&` at the end of a command do? Why is `200` before `1000` with `sort -n` but after it without `-n`?

**Remediation:** Repeat U-Step02-sorting-numeric and write the order of the first three lines before you run each sort.

**Evidence:** The four lines of `sort -b -k 3 * | head -n 4`, with a sentence on why `1000` is before `200`.

### Module M08: Copy, remove, touch and navigate {#m08}

**Prerequisites:** M07.

**Time:** 150 minutes.

**Read:** [Rearranging Deck Chairs](../Step02.md#rearranging-deck-chairs), [Making Files Disappear](../Step02.md#making-files-disappear), [touch Me](../Step02.md#touch-me) and [Navigating Through Life](../Step02.md#navigating-through-life)

**Guide:** [U-Step02-copying](study-guide/files.md#u-step02-copying), [U-Step02-removing](study-guide/files.md#u-step02-removing), [U-Step02-touching](study-guide/files.md#u-step02-touching) and [U-Step02-navigating](study-guide/files.md#u-step02-navigating)

**Lab:** Coverage: C-Step02-080..C-Step02-199.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files copying
lab prepare files removing
lab prepare files touching
lab prepare files navigating
```

**Checkpoint:** Answer without looking: what is the difference between `cp` and `mv`? What did the space in `rm * .bak` do? From `~/practice/Lab/Baz`, how do you list the files of `Bar`?

**Remediation:** Repeat U-Step02-removing in the scratch folder (never delete in a folder you care about) and say aloud what each name stands for before you press Enter.

**Evidence:** The exact error line of the `rm` unit and the output `a  b  c` of the navigation unit.

### Module M09: Permissions and archives {#m09}

**Prerequisites:** M08.

**Time:** 150 minutes.

**Read:** [May I?](../Step02.md#may-i) and ["I'll Send You a Tar Ball"](../Step02.md#ill-send-you-a-tar-ball)

**Guide:** [U-Step02-permissions-root](study-guide/files.md#u-step02-permissions-root), [U-Step02-permissions](study-guide/files.md#u-step02-permissions), [U-Step02-zip](study-guide/files.md#u-step02-zip) and [U-Step02-tar](study-guide/files.md#u-step02-tar)

**Lab:** The unit U-Step02-permissions-root needs a root prompt, so it starts a different container. Coverage: C-Step02-200..C-Step02-276.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh root files
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files permissions
lab prepare files archives
```

**Checkpoint:** Answer without looking: what number does `chmod` need for `rwxrwx---`? Why can you not run a new script at once? What does it tell you when `diff -r Foo elsewhere/Foo` prints nothing?

**Remediation:** Repeat U-Step02-permissions and read each mode as three groups of three (owner, group, others). Repeat the unpack in U-Step02-tar.

**Evidence:** Your `ls -l foo2` line before and after `chmod u+x`, and the empty `diff -r` output with your own words.

### Module M10: Links, disk space and differences {#m10}

**Prerequisites:** M09.

**Time:** 150 minutes.

**Read:** [Let's link Up!](../Step02.md#lets-link-up), [I Said "Go Away!", Dammit!](../Step02.md#i-said-go-away-dammit), [mount It? I Don't Even Know It's Name!](../Step02.md#mount-it-i-dont-even-know-its-name), [I'm Seeing Double](../Step02.md#im-seeing-double) and [What's the diff?](../Step02.md#whats-the-diff)

**Guide:** [U-Step02-links](study-guide/files.md#u-step02-links), [U-Step02-broken](study-guide/files.md#u-step02-broken), [U-Step02-disk](study-guide/files.md#u-step02-disk), [U-Step02-softpaths](study-guide/files.md#u-step02-softpaths) and [U-Step02-diff](study-guide/files.md#u-step02-diff)

**Lab:** Coverage: C-Step02-277..C-Step02-386.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files links
lab prepare files disk
lab prepare files softpaths
lab prepare files diff
```

**Checkpoint:** Answer without looking: how can you prove that two names are one file (`stat -c %i`)? Why does `cat B` still work after `rm b`? What do `1c1` and `7d6` mean in `diff` output?

**Remediation:** Repeat U-Step02-links and draw the names and the one file on paper. Repeat U-Step02-diff and read each `diff` line aloud.

**Evidence:** Your two inode numbers, your `du -s .` line, and your own `diff` output with its status from `echo $?`.

### Module M11: Find files {#m11}

**Prerequisites:** M08.

**Time:** 2 hours.

**Read:** [Finding Meaning](../Step03.md#finding-meaning), [What's With the Backslashes?](../Step03.md#whats-with-the-backslashes), [Useful find Options](../Step03.md#useful-find-options) and [Useful find Actions](../Step03.md#useful-find-actions)

**Guide:** [U-Step03](study-guide/search.md#u-step03), [U-Step03-exec](study-guide/search.md#u-step03-exec), [U-Step03-quote](study-guide/search.md#u-step03-quote) and [U-Step03-actions](study-guide/search.md#u-step03-actions)

**Lab:** Coverage: C-Step03-001..C-Step03-045.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell search
```

*Container Bash:*

```sh
lab prepare search scratch
```

**Checkpoint:** Answer without looking: which two entries does `find . -type d` print in the folder `Foo`? Which of `\*.dat`, `'*.dat'` and `*.dat` are safe, and why? What does `-print` do that no action does not?

**Remediation:** Repeat U-Step03-quote. Say which program sees the star: the shell or `find`.

**Evidence:** Your three-line log entry for U-Step03 and the two error lines of the unquoted command.

### Module M12: Search text with grep and awk {#m12}

**Prerequisites:** M11.

**Time:** 2 hours.

**Read:** [Grokking grep](../Step04.md#grokking-grep), [Expressing Yourself Regularly](../Step04.md#expressing-yourself-regularly), [Groveling With grep](../Step04.md#groveling-with-grep) and [Gawking at awk](../Step04.md#gawking-at-awk)

**Guide:** [U-Step04](study-guide/search.md#u-step04), [U-Step04-regex](study-guide/search.md#u-step04-regex), [U-Step04-recursive](study-guide/search.md#u-step04-recursive) and [U-Step04-awk](study-guide/search.md#u-step04-awk)

**Lab:** Coverage: C-Step04-001..C-Step04-093.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell search
```

*Container Bash:*

```sh
lab prepare search scratch
```

**Checkpoint:** Answer without looking: what do the `0` and `status=1` after `echo cart | grep -c 'ca*t'` mean? What does `9200` add up in `awk '{ total += $3 } END { print total }' invoices`? What makes the log empty in the last command of U-Step04-recursive?

**Remediation:** Repeat U-Step04-regex and write the number of lines you expect from each search before you run it. A status of 1 from `grep` means "no match", not "crash".

**Evidence:** Your prediction and the real line count of each search, and the three totals from the `awk` unit.

### Module M13: Input, output and pipes {#m13}

**Prerequisites:** M12.

**Time:** 2 hours.

**Read:** [“Just a Series of Pipes”](../Step05.md#just-a-series-of-pipes), [All Magic is Redirection](../Step05.md#all-magic-is-redirection) and [Everyone Line Up](../Step05.md#everyone-line-up)

**Guide:** [U-Step05](study-guide/search.md#u-step05), [U-Step05-redirect](study-guide/search.md#u-step05-redirect), [U-Step05-append](study-guide/search.md#u-step05-append) and [U-Step05-pipeline](study-guide/search.md#u-step05-pipeline)

**Lab:** Coverage: C-Step05-001..C-Step05-055.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell search
```

*Container Bash:*

```sh
lab prepare search scratch
```

**Checkpoint:** After `find . -exec cat \{\} \; >/tmp/find.log` in the unit's `data` folder, say what is on the screen and what is in the file. Then answer: what is the difference between `>` and `>>`? You judge yourself: the screen shows the two error lines and the file holds the four texts.

**Remediation:** Repeat U-Step05-redirect. Fill in the table of the Predict step again on a fresh sheet, then run each row.

**Evidence:** Your filled-in table with the real result of each row next to your guess, and your three line counts from U-Step05-append.

### Module M14: The vi editor, first steps {#m14}

**Prerequisites:** M08.

**Time:** 2 hours.

**Read:** [vi](../Step06.md#vi), [Command Me](../Step06.md#command-me), [Undo Me](../Step06.md#undo-me), [Circumnavigating vi](../Step06.md#circumnavigating-vi) and [Insert Tab A Into Slot B](../Step06.md#insert-tab-a-into-slot-b)

**Guide:** [U-Step06](study-guide/editor.md#u-step06), [U-Step06-command](study-guide/editor.md#u-step06-command), [U-Step06-quit](study-guide/editor.md#u-step06-quit), [U-Step06-move](study-guide/editor.md#u-step06-move) and [U-Step06-insert](study-guide/editor.md#u-step06-insert)

**Lab:** Coverage: C-Step06-001..C-Step06-054.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell editor
```

*Container Bash:*

```sh
lab prepare editor quit
lab prepare editor words
lab prepare editor insert
```

**Checkpoint:** Answer without looking: which key brings you back to command mode, and how do you see that you are in it? What does the `!` in `:q!` mean? Which two keys open a new line, and which one puts it above?

**Remediation:** Repeat U-Step06 until you can open a file, type a line, save and leave without help. Press `<Esc>` twice when you are unsure which mode you are in.

**Evidence:** The cursor numbers you saw in U-Step06, the exact `E37` line of U-Step06-quit and your five predictions next to the five results of U-Step06-insert.

### Module M15: vi cut, paste, search and replace {#m15}

**Prerequisites:** M14.

**Time:** 135 minutes.

**Read:** [Ctrl-X, Ctrl-C, Ctrl-V](../Step06.md#ctrl-x-ctrl-c-ctrl-v), [Change Machine](../Step06.md#change-machine) and ["X" Marks the Spot](../Step06.md#x-marks-the-spot)

**Guide:** [U-Step06-cut](study-guide/editor.md#u-step06-cut), [U-Step06-subst](study-guide/editor.md#u-step06-subst), [U-Step06-anchors](study-guide/editor.md#u-step06-anchors) and [U-Step06-marks](study-guide/editor.md#u-step06-marks)

**Lab:** Coverage: C-Step06-055..C-Step06-117.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell editor
```

*Container Bash:*

```sh
lab prepare editor registers
lab prepare editor template
lab prepare editor this
```

**Checkpoint:** Answer without looking: what is the difference between `dd` and `yy`? Why does the flag `g` change seven places and not five? Which keys set a mark on the current line, and which return to it?

**Remediation:** Repeat U-Step06-subst and write the count you expect from each `:s` command before you run it.

**Evidence:** Your predictions and the three counts of U-Step06-subst, and both final files of U-Step06-anchors.

### Module M16: vi filters, hidden characters, nano and sed {#m16}

**Prerequisites:** M15.

**Time:** 135 minutes.

**Read:** [Executing External Commands](../Step06.md#executing-external-commands), [The Unseen World](../Step06.md#the-unseen-world), [Let's Get Small](../Step06.md#lets-get-small) and [Editing on the Command Line](../Step06.md#editing-on-the-command-line)

**Guide:** [U-Step06-filter](study-guide/editor.md#u-step06-filter), [U-Step06-unseen](study-guide/editor.md#u-step06-unseen), [U-Step06-nano](study-guide/editor.md#u-step06-nano) and [U-Step06-sed](study-guide/editor.md#u-step06-sed)

**Lab:** Coverage: C-Step06-118..C-Step06-151.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell editor
```

*Container Bash:*

```sh
lab prepare editor crlf
lab prepare editor tabs
lab prepare editor notes
lab prepare editor sql
```

**Checkpoint:** Answer without looking: why is `pear` first in the second experiment of U-Step06-filter? After the tab replacement, `grep -c` prints `0` and `echo $?` prints `1`; is that an error? How do you know `nano` has unsaved changes?

**Remediation:** Repeat U-Step06-unseen and look at the file with `cat -A` before and after each change.

**Evidence:** The two numbers of U-Step06-unseen, and the two outputs of U-Step06-sed side by side.

### Module M17: Reach a machine: ping, trace and names {#m17}

**Prerequisites:** M13.

**Time:** 90 minutes.

**Read:** [The Whole Wide World](../Step07.md#the-whole-wide-world)

**Guide:** [U-Step07](study-guide/network.md#u-step07), [U-Step07-trace](study-guide/network.md#u-step07-trace) and [U-Step07-names](study-guide/network.md#u-step07-names)

**Lab:** Coverage: C-Step07-001..C-Step07-019.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```sh
lab prepare network clean
```

**Checkpoint:** Answer without looking: why does the summary say `0% packet loss`, and what does `2 packets transmitted, 2 received` prove? What is the difference between the two `traceroute` lines with and without `-n`? Which server answered `dig`, and why is it on your own machine?

**Remediation:** Repeat U-Step07 and press Ctrl-C when the unit says so. Ctrl-C stops the command. It does not close the shell.

**Evidence:** The summary line of your `ping` and the server line of your `dig`.

### Module M18: sudo, Permission denied and safe scripts {#m18}

**Prerequisites:** M17.

**Time:** 135 minutes.

**Read:** [sudo Make Me a Sandwich](../Step07.md#sudo-make-me-a-sandwich) and [Surfin' the Command Prompt](../Step07.md#surfin-the-command-prompt)

**Guide:** [U-Step07-sudo](study-guide/network.md#u-step07-sudo), [U-Step07-perms](study-guide/network.md#u-step07-perms), [U-Step07-surf](study-guide/network.md#u-step07-surf), [U-Step07-pipe](study-guide/network.md#u-step07-pipe) and [U-Step07-file](study-guide/network.md#u-step07-file)

**Lab:** The sudo unit needs the root environment, as the unit says. The others use the ordinary shell. Coverage: C-Step07-020..C-Step07-051.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh root --as learner network
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```sh
lab prepare network clean
lab prepare network foocorp-harmless
lab prepare network foocorp-good-script
```

**Checkpoint:** Answer without looking: what does an ordinary user get from `cat /etc/shadow`, and what does `echo $?` print next? What does mode `000` take away and what does `600` give back? Which step of `curl URL | bash` is the dangerous one?

**Remediation:** Repeat U-Step07-perms. Repeat U-Step07-pipe and read the script before you run it.

**Evidence:** The two lines `Permission denied` and `1` from U-Step07-perms. These are an intended error, so write them in your log as a success.

### Module M19: Shares and mail {#m19}

**Prerequisites:** M18.

**Time:** 60 minutes.

**Read:** [It's Nice to Share](../Step07.md#its-nice-to-share) and [You've Got Mail](../Step07.md#youve-got-mail)

**Guide:** [U-Step07-share](study-guide/network.md#u-step07-share) and [U-Step07-mail](study-guide/network.md#u-step07-mail)

**Lab:** Coverage: C-Step07-052..C-Step07-054.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```sh
lab prepare network smb-download
lab prepare network email
```

**Checkpoint:** Answer without looking: why is `readme.txt` not in your folder after the copy with the pattern `*.config`? Where did your mail message go?

**Remediation:** Repeat U-Step07-share and print the pattern's matches with `ls` first.

**Evidence:** The name of the file that holds your message, and the list of files you copied.

### Module M20: Speak the protocols by hand {#m20}

**Prerequisites:** M19.

**Time:** 105 minutes.

**Read:** [Let's Connect](../Step07.md#lets-connect)

**Guide:** [U-Step07-telnet](study-guide/network.md#u-step07-telnet), [U-Step07-http](study-guide/network.md#u-step07-http) and [U-Step07-smtp](study-guide/network.md#u-step07-smtp)

**Lab:** Coverage: C-Step07-055..C-Step07-080.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```sh
lab prepare network clean
```

**Checkpoint:** Answer without looking: which number begins each "all is fine" reply in SMTP, and what do 354 and 221 mean? Which HTTP code means found and which means not found? Which reply code shows a refused command?

**Remediation:** Repeat U-Step07-telnet and type each line yourself instead of pasting it.

**Evidence:** The reply codes of your HTTP and SMTP sessions, in the order you saw them.

### Module M21: ssh, rsync and network settings {#m21}

**Prerequisites:** M20.

**Time:** 2 hours.

**Read:** [Let's Connect](../Step07.md#lets-connect) (the `ssh` and `rsync` parts) and [Network Configuration](../Step07.md#network-configuration)

**Guide:** [U-Step07-ssh](study-guide/network.md#u-step07-ssh), [U-Step07-rsync](study-guide/network.md#u-step07-rsync) and [U-Step07-config](study-guide/network.md#u-step07-config)

**Lab:** Coverage: C-Step07-081..C-Step07-109.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```sh
lab prepare network ssh-first-connection
lab prepare network scp
lab prepare network rsync-remote
```

**Checkpoint:** Answer without looking: what does `hostname` print at the remote prompt, and what does it prove? What is the difference between `website/` and `website` as the source of `rsync`? Which file maps a name to an address without asking a server?

**Remediation:** Repeat U-Step07-rsync with a dry run first, then without. Look at the target after each run.

**Evidence:** The `hostname` of the other machine, and the listing of the target folder after each `rsync` form.

### Module M22: Processes, logs and /proc {#m22}

**Prerequisites:** M13.

**Time:** 150 minutes.

**Read:** [The Man Behind the Curtain](../Step08.md#the-man-behind-the-curtain), [All Part of the Process](../Step08.md#all-part-of-the-process), [When All You Have is a Hammer](../Step08.md#when-all-you-have-is-a-hammer) and [Sawing Logs](../Step08.md#sawing-logs)

**Guide:** [U-Step08](study-guide/operations.md#u-step08), [U-Step08-kill](study-guide/operations.md#u-step08-kill), [U-Step08-top](study-guide/operations.md#u-step08-top), [U-Step08-proc](study-guide/operations.md#u-step08-proc) and [U-Step08-logs](study-guide/operations.md#u-step08-logs)

**Lab:** The `/proc` unit also uses a root prompt, as the unit says. Coverage: C-Step08-001..C-Step08-056.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell operations
bash exercises/linux/env/docker.sh root operations
```

*Container Bash:*

```sh
lab prepare operations decoy
lab prepare operations memhog
```

**Checkpoint:** Answer without looking: after `kill %1`, which command proves the process is gone? Why did the decoy survive the pipeline in U-Step08-kill? Why is `Operation not permitted` the right result for `dmesg` in this lab?

**Remediation:** Repeat U-Step08-kill. Stop strays with `pkill -x vi-decoy` and `pkill -x sleep` before you start again.

**Evidence:** The `ps` output before and after `kill`, and the message and status of the denied `dmesg`.

### Module M23: Manual pages, info and apropos {#m23}

**Prerequisites:** M13.

**Time:** 2 hours.

**Read:** [man, is that info apropos?](../Step09.md#man-is-that-info-apropos), [How Do You Google, man?](../Step09.md#how-do-you-google-man) and [Books and Stuff](../Step09.md#books-and-stuff)

**Guide:** [U-Step09](study-guide/operations.md#u-step09), [U-Step09-sections](study-guide/operations.md#u-step09-sections), [U-Step09-info](study-guide/operations.md#u-step09-info), [U-Step09-apropos](study-guide/operations.md#u-step09-apropos) and [U-Step09-search](study-guide/operations.md#u-step09-search)

**Lab:** Coverage: C-Step09-001..C-Step09-039.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell operations
```

*Container Bash:*

```sh
lab reset
cd ~/practice
```

**Checkpoint:** Answer without looking: which key leaves the pager and which key starts a search? What does the `5` in `passwd (5)` mean? What do the numbers in the answer of `apropos` tell you?

**Remediation:** Repeat U-Step09 and U-Step09-sections. Use `man man | head -n 1` to see that a page opens.

**Evidence:** The first line of `man ls`, and the section number of `man 5 passwd`.

### Module M24: /etc, services and packages {#m24}

**Prerequisites:** M13 and M23.

**Time:** 2 hours.

**Read:** [And So On](../Step10.md#and-so-on), [One-Stop Shopping](../Step10.md#one-stop-shopping), [Service Station](../Step10.md#service-station), [Package Management](../Step10.md#package-management) and [Other Sources](../Step10.md#other-sources)

**Guide:** [U-Step10](study-guide/admin.md#u-step10), [U-Step10-services](study-guide/admin.md#u-step10-services), [U-Step10-packages](study-guide/admin.md#u-step10-packages) and [U-Step10-deb](study-guide/admin.md#u-step10-deb)

**Lab:** Services and packages need `sudo`, so the units start a root environment. Use it only for these units. Coverage: C-Step10-001..C-Step10-019.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell admin
bash exercises/linux/env/docker.sh root admin
bash exercises/linux/env/docker.sh root --as learner admin
```

*Container Bash:*

```sh
lab prepare admin etc
lab prepare admin services
lab prepare admin packages
```

**Checkpoint:** Answer without looking: why does `grep -x group` print one line while `grep group` prints more? Which command refreshes the list of what is available and which one changes what is installed? Why does the book prefer the distribution's repository over a downloaded file?

**Remediation:** Repeat U-Step10-packages. Do `apt-get update` first and say what changed. Repeat U-Step10 and name the file in `/etc` for each question.

**Evidence:** The `[ ok ]` lines of the service unit and the name of the package you installed and removed.

### Module M25: Which program, locate, PATH and cron {#m25}

**Prerequisites:** M24.

**Time:** 135 minutes.

**Read:** [Which which is Which?](../Step10.md#which-which-is-which) and [Over and Over and Over](../Step10.md#over-and-over-and-over)

**Guide:** [U-Step10-which](study-guide/admin.md#u-step10-which), [U-Step10-locate](study-guide/admin.md#u-step10-locate), [U-Step10-foo](study-guide/admin.md#u-step10-foo) and [U-Step10-cron](study-guide/admin.md#u-step10-cron)

**Lab:** Coverage: C-Step10-020..C-Step10-054.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell admin
bash exercises/linux/env/docker.sh root --as learner admin
```

*Container Bash:*

```sh
lab prepare admin which
lab prepare admin locate
lab prepare admin foo-book
lab prepare admin foo-try
lab prepare admin cron
```

**Checkpoint:** Answer without looking: what does the status 1 of `which` tell a script? Which command reads the disk now and which reads a database? Why is the current folder not in `PATH`? What does the line `0 5 * * 1` run and when?

**Remediation:** Repeat U-Step10-foo and say whether the shell searches `PATH` for each of `foo` and `./foo`.

**Evidence:** The two outputs of `foo` and `./foo`, and your reading of one `cron` line.

### Module M26: Reboot, shutdown and signals {#m26}

**Prerequisites:** M25 and M22.

**Time:** 75 minutes.

**Read:** [Start Me Up](../Step10.md#start-me-up) and [Turn on Your Signals](../Step10.md#turn-on-your-signals)

**Guide:** [U-Step10-machine](study-guide/admin.md#u-step10-machine) and [U-Step10-signals](study-guide/admin.md#u-step10-signals)

**Lab:** The machine unit boots a small machine with its own init. It is the only place where `sudo reboot` works. Coverage: C-Step10-055..C-Step10-071.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh machine up admin
bash exercises/linux/env/docker.sh machine shell admin
bash exercises/linux/env/docker.sh machine down admin
bash exercises/linux/env/docker.sh shell admin
```

*Container Bash:*

```sh
lab prepare admin signals
```

**Checkpoint:** Answer without looking: what happened to the file in `/tmp` after the reboot, and where should you keep things you need? What do `kill -s 9`, `kill -9` and `kill -s SIGKILL` have in common?

**Remediation:** Repeat U-Step10-machine and put a file in your home directory and one in `/tmp` before the reboot. Repeat U-Step10-signals.

**Evidence:** The two file names before and after the reboot, and the signal number of KILL.

### Module M27: Exit status and chaining {#m27}

**Prerequisites:** M13.

**Time:** 90 minutes.

**Read:** [Exit, Smiling](../Step10.md#exit-smiling) and [The End](../Step10.md#the-end)

**Guide:** [U-Step10-status](study-guide/admin.md#u-step10-status), [U-Step10-chain](study-guide/admin.md#u-step10-chain) and [U-Step10-true](study-guide/admin.md#u-step10-true)

**Lab:** Coverage: C-Step10-072..C-Step10-102.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell admin
```

*Container Bash:*

```sh
lab prepare admin status
```

**Checkpoint:** Answer without looking: what does `echo $?` print right after a command that works? Which operator runs the second command only after a failure? In the four lines of U-Step10-true, which prints no `foo`, and why?

**Remediation:** Repeat U-Step10-chain. Write which side of `&&` and `||` runs before you press Enter.

**Evidence:** The status numbers of three commands, and your answer for the four lines.

### Module M28: The appendix practice {#m28}

**Prerequisites:** M27.

**Time:** 105 minutes.

**Read:** [Cheat Sheet](../Appendices.md#cheat-sheet), [Examples](../Appendices.md#examples), [Keep It Simple, Stupid](../Appendices.md#keep-it-simple-stupid), [Chain Gangs](../Appendices.md#chain-gangs) and [Simple Scripts](../Appendices.md#simple-scripts)

**Guide:** [U-Appendices-help](study-guide/admin.md#u-appendices-help), [U-Appendices](study-guide/admin.md#u-appendices), [U-Appendices-chain](study-guide/admin.md#u-appendices-chain) and [U-Appendices-script](study-guide/admin.md#u-appendices-script)

**Lab:** The last unit installs a program from source and needs `sudo`. Coverage: C-Appendices-001..C-Appendices-019.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell admin
bash exercises/linux/env/docker.sh root --as learner admin
```

*Container Bash:*

```sh
lab prepare admin markdown
lab prepare admin chain
lab prepare admin installrdp
```

**Checkpoint:** Answer without looking: why did `touch x` not run in U-Appendices-chain? Why does the script use `echo ... | sudo tee file` and not `sudo echo ... > file`? Why does `[ $rc = 0 ]` not appear in the result of U-Appendices?

**Remediation:** Repeat U-Appendices-chain, then use the cheat sheet to find the operator that fits.

**Evidence:** A log line for each of the three answers above.

## Evidence log

A learning log is a plain text file on your own computer. The lab forgets everything when you leave, so write your log outside it. For each unit write one entry before you run (the prediction) and finish it after.

Open the file in any editor on your own computer. An entry has these parts. Copy this layout into your file.

```text
Unit:        U-Step04-regex
Prediction:  what I expected to see, written BEFORE I ran it
Run:         the command I typed, exactly
Observed:    what I really saw (output, status)
Why:         one sentence that explains a difference, or "same"
```

You can also keep it as a table, one row for each run.

| Unit | Prediction | Run | Observed | Why |
| --- | --- | --- | --- | --- |
| (unit ID) | (what I expect) | (command) | (what I saw) | (reason) |

Filled example. This row comes from a real run in the `search` lab on 2026-12-02. The file `invoices` is made by `cat Invoices/* | sort > invoices` in `~/practice`.

| Unit | Prediction | Run | Observed | Why |
| --- | --- | --- | --- | --- |
| U-Step04-regex | `grep tractor invoices` prints 3 lines | `grep tractor invoices; echo status=$?` | No lines, then `status=1` | `grep` is case sensitive; the file says `Tractor`. `-i` fixes it. |

The same example as a plain entry:

```text
Unit:        U-Step04-regex
Prediction:  3 lines, because the file has 3 Tractor lines
Run:         grep tractor invoices; echo status=$?
Observed:    nothing printed, then status=1
Why:         the search is case sensitive; with -i I get 3
```

The next run in the same example proves the "Why":

*Container Bash:*

```sh
grep -i -c tractor invoices
```

*Output:*

```text
3
```

A wrong prediction is not a failure. It is the point of the log. Write the reason in your own words before you read the `Answer:` line of the unit.

## Capstone

The capstone puts the course together in one fresh lab session. It uses only commands that you met in the units, and each one is checked by the lab (the coverage IDs are named in each task). You make files, filter and add up the invoices, write a report with redirection, cause one error on purpose, find and stop a process and read one manual page. Then you score yourself with commands.

Do it after M01 to M28, or after any module you want to test yourself on. Plan about 1 hour. Write a prediction in your log for each task before you run it. The checks in the rubric tell you the score, so do them all.

### Start

On the host, open a new lab. Each time you use `docker.sh shell` you get a fresh container.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell operations
```

*Container Bash:*

```sh
cd ~
lab reset
cd ~/practice
```

`lab reset` is only a safeguard. In a fresh container it changes nothing. Use it if you repeat the capstone in the same container. After it the folder `~/practice` holds just `Foo` and `Invoices`.

### Tasks

**Task 1: inspect and gather the invoices.** Predict: how many lines will all three invoice files have together? Coverage: C-Step02-058..C-Step02-063 and C-Step04-020.

*Container Bash:*

```sh
ls Invoices
cat Invoices/* | sort > invoices
wc -l < invoices
```

**Task 2: filter, add up and redirect a report.** Predict: how many `Truck` lines end in 400? What are the totals for `Truck`, for `Tractor` and for everything? The first command uses `>` (it makes the file new), the others use `>>` (they add). Coverage: C-Step04-041..C-Step04-051, C-Step04-086..C-Step04-092 and C-Step05-035..C-Step05-040.

*Container Bash:*

```sh
grep -c -E "^Truck.*400$" invoices > report.txt
awk '$1 == "Truck" { total += $3 } END { print total }' invoices >> report.txt
awk '$1 == "Tractor" { total += $3 } END { print total }' invoices >> report.txt
awk '{ total += $3 } END { print total }' invoices >> report.txt
cat report.txt
```

**Task 3: investigate an intended error.** Predict: what will `cat /etc/shadow` say to an ordinary user, and what will the status be? Here `2>` sends the message to a file, and `echo $?` saves the status. Coverage: C-Step07-022..C-Step07-031 and C-Step05-016..C-Step05-023.

*Container Bash:*

```sh
cat /etc/shadow 2> error.txt; echo $? > status.txt
cat error.txt
cat status.txt
```

**Task 4: find a process and stop it.** Predict: what will the second `pgrep` print, and what will its status be? The shell may print a line with `Terminated`. That is normal. Coverage: C-Step08-013..C-Step08-018.

*Container Bash:*

```sh
sleep 61 &
pgrep -x sleep > pid.txt
kill $!
pgrep -x sleep; echo $? > gone.txt
```

**Task 5: read one manual page.** Predict: which line of the page for `ls` describes the option `-a`? The page goes to a file, so no pager opens. Coverage: C-Step09-004..C-Step09-007.

*Container Bash:*

```sh
man ls > ls.txt
grep -e "^ *-a" ls.txt > option.txt
cat option.txt
```

### Expected artifacts

These files must be in `~/practice` when you finish. Use `ls` to see them.

| File | What it holds |
| --- | --- |
| `invoices` | the 11 invoice lines, sorted |
| `report.txt` | 4 lines: a count, then three totals |
| `error.txt` | the one `Permission denied` message |
| `status.txt` | the status of the denied command |
| `pid.txt` | the process number of `sleep` |
| `gone.txt` | the status of the `pgrep` after `kill` |
| `ls.txt` | the manual page of `ls`, as text |
| `option.txt` | the line for the option `-a` |
| your log | one prediction and one result for each task (on your own computer) |

### Rubric

Score yourself with these commands in the same container. Each criterion is worth 2 points. Type the command and compare with the value in the table. Then copy the checks and results into your log before you type `exit`, because `exit` removes the container.

*Container Bash:*

```sh
wc -l < invoices
wc -l < report.txt
head -n 1 report.txt
awk '{ total += $1 } END { print total }' report.txt
grep -c "Permission denied" error.txt
cat status.txt
wc -l < pid.txt
cat gone.txt
grep -c -e "--all" option.txt
```

| Criterion | Points |
| --- | --- |
| `wc -l < invoices` prints 11 | 2 |
| `wc -l < report.txt` prints 4 | 2 |
| `head -n 1 report.txt` prints 3 | 2 |
| The `awk` sum of `report.txt` prints 14003 | 2 |
| `grep -c "Permission denied" error.txt` prints 1 | 2 |
| `cat status.txt` prints 1 | 2 |
| `wc -l < pid.txt` prints 1 | 2 |
| `cat gone.txt` prints 1 | 2 |
| `grep -c -e "--all" option.txt` prints 1 | 2 |
| Your log has a prediction written before each of the five tasks, and a line on every result that differed | 2 |

Total: 20 points. Passing score: 16

Add the points. At 16 or more you pass. If you have less, find the task of each failed check and use this table.

| Failed check | Repeat |
| --- | --- |
| `invoices`, `report.txt`, sum | M07, M12 and M13 |
| `error.txt`, `status.txt` | M18 |
| `pid.txt`, `gone.txt` | M22 |
| `option.txt` | M23 |

If a file is missing, the check prints an error such as `No such file or directory`. That scores 0 for the line. Find which task you skipped, run it and check again. When you pass, you have finished the course.
