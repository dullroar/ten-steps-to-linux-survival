# Study Guide: Processes, Logs and Help (operations)

This file belongs to *Ten Steps to Linux Survival Study Guide*, the
companion of the book *Ten Steps to Linux Survival*. The route through
all the units is in *Ten Steps to Linux Survival Curriculum*
([curriculum](../curriculum.md)). The units follow two chapters: "The
Man Behind the Curtain" (processes, `top`, `/proc`, logs) and "How Do You
Know What You Don't Know, `man`?" (manual pages, `info`, `apropos`).

## How to use this guide

Work each unit in four moves: predict, run, observe, explain. Write your
prediction down before you press Enter, then compare it with what you see.

**Two kinds of prompt.** A block labeled *Host shell* is typed on your own
computer, in the book directory. A block labeled *Container Bash* is typed
at the Bash prompt inside the practice lab. A block labeled *Output* shows
what you should see.

**Start the operations lab** (host shell):

```bash
bash exercises/linux/env/docker.sh shell operations
```

Inside it, `lab list operations` lists the lessons and `lab prepare
operations LESSON` sets one up. `lab reset` deletes `~/practice` and builds
it again. Typing `exit` removes the whole container, so nothing you do here
touches your own computer.

**Variable output.** Process numbers (PIDs), clock times, memory sizes,
the number of processors and the processor name depend on the machine that
runs the lab. Each unit says which parts differ. The sample outputs were
run in the lab image on 2026-12-02.

**Learning log.** After each unit write one line in your notes: the unit
ID, your prediction, what you saw, and one sentence that explains any
difference.

## Unit U-Step08: Start a Child, Find It, Signal It {#u-step08}

**Book:** *Ten Steps to Linux Survival*, [All Part of the Process](../../Step08.md#all-part-of-the-process)

**Objective:** Start a background process, see it in `ps`, see the
parent-child tree, stop it with `kill %1`, and confirm it is gone.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell operations
```

*Container Bash:*

```bash
lab reset
cd ~/practice
```

**Predict:** `sleep 60 &` runs `sleep` in the background. After it
starts, which three commands do you expect `ps` to list?

**Trace:** Covers C-Step08-001 (plain `ps`), C-Step08-003, C-Step08-004
and C-Step08-005. The number after `[1]` is the process number (PID);
yours differs.

*Container Bash:*

```bash
ps
sleep 60 &
ps
ps -AH
```

*Output:*

```text
    PID TTY          TIME CMD
     45 pts/0    00:00:00 bash
     49 pts/0    00:00:00 ps
[1] 50
    PID TTY          TIME CMD
     45 pts/0    00:00:00 bash
     50 pts/0    00:00:00 sleep
     51 pts/0    00:00:00 ps
    PID TTY          TIME CMD
      1 ?        00:00:00 docker-init
      7 ?        00:00:00   entry.sh
...
     45 pts/0    00:00:00           bash
     50 pts/0    00:00:00             sleep
     52 pts/0    00:00:00             ps
```

In `ps -AH` the lines are indented by how deep they sit in the tree: the
`sleep` line is indented further than its parent `bash`. Lines before
`bash` in the tree (the container's startup processes) are trimmed here
and can differ for you.

**Vary:** Print the parent number, then stop the job and confirm it is
gone (C-Step08-007, C-Step08-056).

*Container Bash:*

```bash
ps -o pid,ppid,comm
kill %1
```

**Expect:** The `PPID` of `sleep` equals the `PID` of `bash`: the shell
is the parent. `kill %1` prints nothing. The next time the shell prints a
prompt, it reports the end of the job as `Terminated`.

*Output:*

```text
    PID    PPID COMMAND
     45      43 bash
     50      45 sleep
     53      45 ps
[1]+  Terminated              sleep 60
```

**Diagnose:** If you see no `[1] 50` line, you started the command
without the `&`, and the shell waits for it: press Ctrl-C. If `kill %1`
says `no such job`, the job already ended. If a `ps` line is missing,
the process was too short-lived.

**Reset:** `kill %1 2>/dev/null; lab reset; cd ~/practice`

**Check:** After `kill %1`, which command proves the process is gone?
Answer: `ps` (or `pgrep -x sleep`) no longer lists `sleep`, and the shell
printed `Terminated`. Evidence: your log line holds the `ps` output
before and after.

**Covers:** C-Step08-001..C-Step08-008, C-Step08-056

## Unit U-Step08-kill: Find a Process by Name and Stop It {#u-step08-kill}

**Book:** *Ten Steps to Linux Survival*, [All Part of the Process](../../Step08.md#all-part-of-the-process)

**Objective:** Use `pgrep` to find a process, `$!` to name the last
background job, and `kill` to end it. See the book's `cut` pipeline fail
and understand why.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell operations
```

*Container Bash:*

```bash
lab reset
cd ~/practice
```

**Predict:** `pgrep -x sleep` prints the number of a process named
exactly `sleep`. After `kill $!` ends it, what do you expect a second
`pgrep -x sleep` to print, and what is its exit status?

**Trace:** Covers C-Step08-013 to C-Step08-018.

*Container Bash:*

```bash
sleep 61 &
pgrep -x sleep
echo $!
kill $!
pgrep -x sleep
echo status=$?
```

*Output:*

```text
[1] 54
54
54
[1]+  Terminated              sleep 61
status=1
```

The first `pgrep` printed the same number as `$!`. The second printed
nothing, and its exit status is 1 ("no match"). The number differs for you.

**Vary:** The book's one-line pipeline to find and kill `vi` does not
work, on purpose (C-Step08-009, C-Step08-010, C-Step08-011,
C-Step08-012). Start a stand-in process named `vi-decoy`, look at what the
pipeline finds, then run the broken line.

*Container Bash:*

```bash
lab prepare operations decoy
ps -A | grep vi
ps -A | grep vi | cut -f2 -d" "
ps -A | grep vi | kill `cut -f2 -d" "`
ps -A | grep vi
pkill -x vi-decoy
```

**Expect:** `grep vi` prints only the decoy line. The `cut` prints an
empty line, because `ps` right-aligns the number with leading spaces, so
field 2 is empty. The last `kill` gets no argument and prints a usage
message, so the decoy is still running afterwards.

*Output:*

```text
prepared operations/decoy: vi-decoy is running as process 59 (stop it: pkill -x vi-decoy)
     59 ?        00:00:00 vi-decoy

kill: usage: kill [-s sigspec | -n signum | -sigspec] pid | jobspec ... or kill -l [sigspec]
     59 ?        00:00:00 vi-decoy
```

(The empty line is the output of `cut`.) The process number differs for you.

**Diagnose:** If `pgrep -x sleep` prints two numbers, an older `sleep` is
still running: use `pkill -x sleep`. If the decoy lesson says a process
already runs, stop it with `pkill -x vi-decoy`.

**Reset:** `pkill -x vi-decoy; pkill -x sleep; lab reset; cd ~/practice`

**Check:** Why did the decoy survive the pipeline? Answer: the pipe sends
the output of `grep` to the `cut` inside the backticks, not to `kill`, so
`kill` received no process number.

**Covers:** C-Step08-009..C-Step08-019

## Unit U-Step08-top: Watch Processes with top {#u-step08-top}

**Book:** *Ten Steps to Linux Survival*, [All Part of the Process](../../Step08.md#all-part-of-the-process)

**Objective:** Open `top`, read its summary, leave it with the real keys,
and capture a single snapshot with `top -b -n 1`.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell operations
```

*Container Bash:*

```bash
lab reset
cd ~/practice
```

**Predict:** The book says `top` updates every second. How often do you
expect, and which keys do you expect to leave it?

**Trace:** Covers C-Step08-020, C-Step08-021 and C-Step08-022 (keys).
Type `top` and wait for the first screen. Press a capital `Q`, and see
that nothing happens. Then press a lowercase `q`.

*Container Bash:*

```bash
top
```

*Output:*

```text
top - 14:05:17 up 1 day, 13:02,  0 user,  load average: 3.15, 2.36, 1.57
Tasks:  11 total,   1 running,  10 sleeping,   0 stopped,   0 zombie
%Cpu(s): 12.1 us,  5.8 sy,  0.0 ni, 81.6 id,  0.0 wa,  0.0 hi,  0.5 si,  0.0 st
MiB Mem :  31809.2 total,  19833.4 free,   4719.2 used,   7629.8 buff/cache
MiB Swap:   8192.0 total,   8192.0 free,      0.0 used.  27089.9 avail Mem

    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
      1 root      20   0    1056    640    640 S   0.0   0.0   0:00.02 docker-+
      7 root      20   0    7608   4000   3520 S   0.0   0.0   0:00.00 entry.sh
     28 learner   20   0    7344   3520   3360 S   0.0   0.0   0:00.00 bash
```

The default delay is three seconds, not one. A capital `Q` does not quit
the current `top`; `q` does, and so does Ctrl-C (it also returns you to
the prompt). The clock, the load and the memory numbers differ for you.

**Vary:** Take one snapshot without a screen, and sort it by memory
(C-Step08-023 to C-Step08-026). The lesson `memhog` starts a process that
holds about 300 MB so that the order is visible.

*Container Bash:*

```bash
top -b -n 1 | head -15
lab prepare operations memhog
top -b -n 1 -o %MEM | head -9
```

**Expect:** The first command prints a first line that starts `top - `,
a `Tasks:` line, a `%Cpu(s)` line and a table with `PID` in its header.
The second prints the same summary, and the table puts the memory hog on
top.

*Output:*

```text
prepared operations/memhog: python3 holds 300 MB as process 58 (stop it: pkill -f memhog-marker)
top - 14:14:01 up 1 day, 13:10,  0 user,  load average: 0.15, 1.00, 1.27
Tasks:   7 total,   1 running,   6 sleeping,   0 stopped,   0 zombie
...
    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
     58 learner   20   0  324948 316160   6240 S   0.0   1.0   0:00.19 python3
     64 learner   20   0   11720   5280   3360 R   0.0   0.0   0:00.00 top
```

The book's screen has dozens of lines; the lab has only a handful of
processes, so the snapshot is shorter than 15 lines.

**Diagnose:** If `top` does not react to `Q`, that is correct: use `q`.
If the screen stays blank, wait three seconds for the first refresh.

**Reset:** `pkill -f memhog-marker; lab reset; cd ~/practice`

**Check:** Which column of `top` did `-o %MEM` sort by, and which
process came first? Answer: the `%MEM` column; the `python3` process that
holds 300 MB. Evidence: your log line holds the two lines from the table.

**Covers:** C-Step08-020..C-Step08-026

## Unit U-Step08-proc: Read the /proc Folder {#u-step08-proc}

**Book:** *Ten Steps to Linux Survival*, [When All You Have is a Hammer](../../Step08.md#when-all-you-have-is-a-hammer)

**Objective:** Treat `/proc` as a folder of files that describe running
processes and the machine, and read the entries for your own shell.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell operations
```

*Container Bash:*

```bash
lab reset
cd ~/practice
```

**Predict:** `$$` is the PID of your shell. Which folder in `/proc` do
you expect to hold information about it, and who owns it?

**Trace:** Covers C-Step08-027, C-Step08-032 to C-Step08-036.

*Container Bash:*

```bash
ls /proc | head
ls -ld /proc/$$
ls /proc/$$ | head -n 20
grep Name /proc/$$/status
cat /proc/$$/io
```

*Output:*

```text
1
27
28
44
45
7
acpi
buddyinfo
bus
cgroups
dr-xr-xr-x 9 learner learner 0 Dec  2 14:04 /proc/28
arch_status
attr
...
limits
Name:	bash
rchar: 225101
wchar: 3998
syscr: 375
syscw: 30
read_bytes: 0
write_bytes: 16384
cancelled_write_bytes: 16384
```

Numbers sort as text, so `7` comes after `45`. The `status` file is not
in the first 20 names (the listing is trimmed here to save space). All
the numbers differ for you.

**Vary:** Read the counters twice around a command that reads a folder
(C-Step08-038), count the processors (C-Step08-040, C-Step08-041,
C-Step08-042) and read their model (C-Step08-043).

*Container Bash:*

```bash
cat /proc/$$/io | head -n 2; ls > /dev/null; cat /proc/$$/io | head -n 2
grep -c '^processor' /proc/cpuinfo
nproc
grep 'model name' /proc/cpuinfo | head -n 2
```

**Expect:** The `rchar` value of the second output is larger than the
first. The two processor counts are equal. The model name is the host's
processor, so yours differs from this sample.

*Output:*

```text
rchar: 229302
wchar: 4107
rchar: 249459
wchar: 4255
20
20
model name	: Intel(R) Core(TM) Ultra 7 255HX
model name	: Intel(R) Core(TM) Ultra 7 255HX
```

On a machine with an ARM processor there is no `model name` line, and
`grep` finds nothing.

**Privileged entries.** The book's examples of `ls -l /proc/1` and `cat
/proc/1/io` use a `#` prompt. As an ordinary user they are refused:

*Container Bash:*

```bash
cat /proc/1/io
```

*Output:*

```text
cat: /proc/1/io: Permission denied
```

To see them (C-Step08-029, C-Step08-030), leave with `exit` and start the
root exercise environment, a separate disposable container:

*Host shell:*

```bash
bash exercises/linux/env/docker.sh root operations
```

*Container Bash:*

```bash
ls -l /proc/1 | head -n 6
cat /proc/1/io
```

*Output:*

```text
total 0
-r--r--r--  1 root root 0 Dec  2 14:13 arch_status
dr-xr-xr-x  2 root root 0 Dec  2 14:13 attr
-r--------  1 root root 0 Dec  2 14:13 auxv
-r--r--r--  1 root root 0 Dec  2 14:13 cgroup
--w-------  1 root root 0 Dec  2 14:13 clear_refs
rchar: 58813
wchar: 10486
syscr: 39
syscw: 7
read_bytes: 0
write_bytes: 0
cancelled_write_bytes: 0
```

Process 1 of the container is `docker-init`, not the init of your own
computer. The numbers differ for you.

**Diagnose:** If `ls /proc/$$` is empty, check that you typed `$$` (two
dollar signs). If `/proc/1/io` is refused in the root environment, you
started the ordinary shell: use `docker.sh root operations`.

**Reset:** Type `exit` to leave the root environment. In the ordinary
shell `lab reset` restores `~/practice`.

**Check:** What do the files in `/proc/NUMBER` describe? Answer: the
process with that number, which the kernel exposes as files. The file
`status` holds its name; `io` holds its read and write counters.

**Covers:** C-Step08-027..C-Step08-043

## Unit U-Step08-logs: Logs and the Denied dmesg {#u-step08-logs}

**Book:** *Ten Steps to Linux Survival*, [Sawing Logs](../../Step08.md#sawing-logs)

**Objective:** List `/var/log`, search a log file with `grep -i`, and
understand why `dmesg` is refused in the lab.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell operations
```

*Container Bash:*

```bash
lab reset
cd ~/practice
```

**Predict:** The kernel keeps a message log, and `dmesg` prints it. Do you
expect an ordinary user inside a container to be allowed to read it?

**Trace:** Covers C-Step08-044, C-Step08-045 and C-Step08-046. The
`dmesg` line is an intended error with exit status 1. The lab never
grants a container the right to read the kernel log (the capability
`CAP_SYSLOG`), because that log belongs to the computer that runs the
container, not to the container. This is a standing decision for the lab.
Read the seeded copy `/var/log/dmesg` instead.

*Container Bash:*

```bash
ls /var/log
dmesg
echo "status=$?"
cat /var/log/dmesg | grep -i error
```

*Output:*

```text
alternatives.log
apt
bootstrap.log
...
syslog
wtmp
dmesg: read kernel buffer failed: Operation not permitted
status=1
[   15.828463] EXT4-fs (dm-1): re-mounted. Opts: errors=remount-ro
```

Your listing of `/var/log` can differ a little. Nothing was printed on
standard output by `dmesg`; the message is the whole reply.

**Vary:** Make your own small log and search it in any letter case
(C-Step08-047 to C-Step08-053).

*Container Bash:*

```bash
mkdir logs
printf '%s\n' 'boot ok' 'EXT4-fs: errors=remount-ro' 'disk Error 7' 'all fine' > logs/dmesg
ls logs
grep -i error logs/dmesg
grep -ci error logs/dmesg
```

**Expect:** `ls` prints `dmesg`; `grep -i` prints the two lines that
contain `error` in any case, and not `boot ok` or `all fine`; the count is 2.

*Output:*

```text
dmesg
EXT4-fs: errors=remount-ro
disk Error 7
2
```

**Diagnose:** If `mkdir logs` says `File exists`, you ran this unit
before: use `rm -rf logs`. If `dmesg` prints a kernel log, you are not in
this lab image. The narrative parts of the chapter (log rotation and the
`/tmp` convention, C-Step08-054 and C-Step08-055) have no command to run.

**Reset:** `rm -rf ~/practice/logs`, or `lab reset`.

**Check:** Why is `Operation not permitted` the right result for `dmesg`
here? Answer: the lab never grants the permission to read the kernel
buffer, so the refusal is intended. Evidence: your log line holds the
message and the status 1.

**Covers:** C-Step08-044..C-Step08-055

## Unit U-Step09: Read a Manual Page {#u-step09}

**Book:** *Ten Steps to Linux Survival*, [man, is that info apropos?](../../Step09.md#man-is-that-info-apropos)

**Objective:** Open a manual page, move in the pager, search in it with
`/`, leave with `q`, and save a page as a text file to search it.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell operations
```

*Container Bash:*

```bash
lab reset
cd ~/practice
```

**Predict:** `man ls` shows a page in a pager. After you press Space, you
search for `--all` with `/--all`. Will it be found?

**Trace:** Covers C-Step09-001, C-Step09-002 and C-Step09-003 (keys).
Type `man ls`. Press Space. Type `/--all` and press Enter. Press `g`,
type `/--all` and press Enter again. Press `q` to leave.

*Container Bash:*

```bash
man ls
```

*Output:*

```text
 Manual page ls(1) line 24 (press h for help or q to quit)/--all
Pattern not found  (press RETURN)
 Manual page ls(1) line 17/249 14% (press h for help or q to quit)
       -a, --all
```

After Space, every `--all` of the page is above the screen, so the first
search fails. `g` goes back to the top, and the second search scrolls to
`-a, --all` at line 17. The line numbers can differ for you. The first
screen of `man ls` starts with a line like `LS(1)  User Commands  LS(1)`.

**Vary:** Without the pager, save the page in a file and search the file
(C-Step09-004 to C-Step09-007).

*Container Bash:*

```bash
man man | head -n 1
man ls > ls.txt
head -n 1 ls.txt
grep -e "^ *-l" ls.txt
grep -e "^ *-a" ls.txt
```

**Expect:** The pager is not used when the output goes to a file or a
pipe. You see:

*Output:*

```text
MAN(1)                        Manual pager utils                        MAN(1)
LS(1)                            User Commands                           LS(1)
       -l     use a long listing format
       -a, --all
```

**Diagnose:** If `man` says `No manual entry`, check the spelling of the
command. If the pager does not leave, press `q`. If `man man` says it cannot resolve a page, you are not
in this lab image.

**Reset:** `rm -f ~/practice/ls.txt; cd ~/practice`

**Check:** Which key leaves the pager, and which key starts a search?
Answer: `q` leaves; `/` starts a forward search.

**Covers:** C-Step09-001..C-Step09-009

## Unit U-Step09-sections: Manual Sections {#u-step09-sections}

**Book:** *Ten Steps to Linux Survival*, [man, is that info apropos?](../../Step09.md#man-is-that-info-apropos)

**Objective:** Tell the manual sections apart, ask for a section by
number, and list every page that matches a word with `man -k`.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell operations
```

*Container Bash:*

```bash
cd ~/practice
```

**Predict:** `passwd` is both a command and a file. Which page does `man
passwd` show first: the command or the file format?

**Trace:** Covers C-Step09-008, C-Step09-009, C-Step09-011, C-Step09-013
and C-Step09-014. Each command prints only the first line of the page.

*Container Bash:*

```bash
man ifconfig | head -n 1
man passwd | head -n 1
man 5 passwd | head -n 1
man 1 passwd | head -n 1
```

*Output:*

```text
IFCONFIG(8)           Linux System Administrator's Manual          IFCONFIG(8)
PASSWD(1)                        User Commands                       PASSWD(1)
PASSWD(5)               File Formats and Configuration               PASSWD(5)
PASSWD(1)                        User Commands                       PASSWD(1)
```

The lowest section wins: `man passwd` shows section 1. Spacing varies
with the width of your terminal.

**Vary:** Compare the two `crontab` pages and search all pages for a word
(C-Step09-015, C-Step09-016).

*Container Bash:*

```bash
man 1 crontab | head -n 1; man 5 crontab | head -n 1
man -k passwd | head -n 8
```

**Expect:** `CRONTAB(1)` and then `CRONTAB(5)`. The `man -k` lines have the
form `name (section) - description`, and include `passwd (1)` and others:

*Output:*

```text
CRONTAB(1)                  General Commands Manual                 CRONTAB(1)
CRONTAB(5)                    File Formats Manual                   CRONTAB(5)
chgpasswd (8)        - update group passwords in batch mode
chpasswd (8)         - update passwords in batch mode
expect_mkpasswd (1)  - generate new password, optionally apply it to a user
gpasswd (1)          - administer /etc/group and /etc/gshadow
mkpasswd (1)         - Overfeatured front end to crypt(3)
openssl-passwd (1ssl) - compute password hashes
pam_localuser (8)    - require users to be listed in /etc/passwd
passwd (1)           - change user password
```

The list depends on the packages installed.

**Diagnose:** If a number is not accepted, write it before the name:
`man 5 passwd`, not `man passwd 5`. If `man -k` prints `nothing
appropriate`, the page index is missing (see `mandb` in the next unit).

**Reset:** Nothing to restore.

**Check:** What does the `(5)` in `passwd (5)` mean? Answer: the page is
in section 5, which describes file formats (here, the format of
`/etc/passwd`).

**Covers:** C-Step09-010..C-Step09-016

## Unit U-Step09-info: The info Reader {#u-step09-info}

**Book:** *Ten Steps to Linux Survival*, [man, is that info apropos?](../../Step09.md#man-is-that-info-apropos)

**Objective:** Open an `info` manual, leave it, print a node without a
screen, and see the error for a manual that does not exist.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell operations
```

*Container Bash:*

```bash
cd ~/practice
```

**Predict:** `info find` opens the manual of `find`. Which key do you
expect to leave it?

**Trace:** Covers C-Step09-017, C-Step09-018 and C-Step09-019 (keys).
Type `info find`, look at the first screen, press `q`.

*Container Bash:*

```bash
info find
```

*Output:*

```text
Next: Invoking locate,  Up: Reference
8.1 Invoking 'find'
===================

     find [-H] [-L] [-P] [-D DEBUGOPTIONS] [-OLEVEL] [FILE...] [EXPRESSION]
...
-----Info: (find)Invoking find, 44 lines --Top----------------------------
```

The recent `info` program puts `Next: ...,  Up: ...` on the first line
and the node name in the bottom line. The book's older screen has a
`File: find.info` header; that header still appears when you print the
node as text, as below.

**Vary:** Print the node as text instead of using the screen, and try
the manual of `info` itself (C-Step09-020, C-Step09-021, C-Step09-035,
C-Step09-036). Last, ask for a manual that does not exist
(C-Step09-037).

*Container Bash:*

```bash
info --output=- find | head -n 5
info --output=- coreutils | head -n 3
man info | head -n 1
info man
echo "status=$?"
```

**Expect:** The text outputs start with the `File:` header. The last
`info man` is an intended error: there is no `info` manual named `man`.

*Output:*

```text
File: find.info,  Node: Invoking find,  Next: Invoking locate,  Up: Reference

8.1 Invoking 'find'
===================

File: coreutils.info,  Node: Top,  Next: Introduction,  Up: (dir)

GNU Coreutils
INFO(1)                          User Commands                         INFO(1)
info: No menu item 'man' in node '(dir)Top'
status=1
```

For `info info` (type it and press `q`) the first screen line is
`Next: Stand-alone Info,  Up: (dir)`.

**Diagnose:** If `info` seems stuck, press `q`. If you see `No menu item`,
the manual does not exist under that name.

**Reset:** Nothing to restore.

**Check:** What is the status of `info man`, and what does it tell you?
Answer: status 1; there is no `info` manual called `man`, so use `man
man` for that page.

**Covers:** C-Step09-017..C-Step09-021, C-Step09-035..C-Step09-037

## Unit U-Step09-apropos: Find the Right Command {#u-step09-apropos}

**Book:** *Ten Steps to Linux Survival*, [man, is that info apropos?](../../Step09.md#man-is-that-info-apropos)

**Objective:** Find commands by topic with `apropos`, filter the list by
section, and save the list in a file.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell operations
```

*Container Bash:*

```bash
lab reset
cd ~/practice
```

**Predict:** You want a text editor but do not know its name. How many
lines do you expect `apropos edit` to print: none, a few, or dozens?

**Trace:** Covers C-Step09-022 to C-Step09-026.

*Container Bash:*

```bash
apropos edit | head -n 8
apropos edit | grep "(8)" | head -n 4
apropos edit > edit.txt
grep -c "(1)" edit.txt
grep "(5)" edit.txt
```

*Output:*

```text
ed (1)               - line-oriented text editor
editline (7edit)     - line editing user interface
editor (1)           - Nano's ANOther editor, inspired by Pico
editorconfig (1)     - EditorConfig Command
editorconfig-0.12.5 (1) - EditorConfig Command
editorconfig-format (5) - EditorConfig File Format
editrc (5edit)       - configuration file for editline library
elfedit (1)          - update ELF header and program property of ELF files
pdbedit (8)          - manage the SAM database (Database of Samba Users)
tc-pedit (8)         - generic packet editor action
samba-regedit (8)    - ncurses based tool to manage the Samba registry
tc-skbedit (8)       - SKB editing action
20
editorconfig-format (5) - EditorConfig File Format
```

The number of lines, and the order, depend on the installed pages.

**Vary:** Rebuild the page index as `root`, then ask again with `man -k`
(C-Step09-028, C-Step09-029). `mandb` needs the root exercise
environment, which is a separate disposable container:

*Host shell:*

```bash
bash exercises/linux/env/docker.sh root operations
```

*Container Bash:*

```bash
mandb
man -k edit | head -n 3
```

**Expect:** `mandb` prints lines such as `Processing manual pages under
/usr/share/man...`. `man -k edit` prints the same list as `apropos edit`.

*Output:*

```text
Purging old database entries in /usr/share/man...
Processing manual pages under /usr/share/man...
Checking for stray cats under /usr/share/man...
Checking for stray cats under /var/cache/man...
```

**Diagnose:** If `apropos` says `nothing appropriate`, the index is
missing or empty; `mandb` (as `root`) rebuilds it. If `grep "(5)"` prints
nothing, no section 5 page matches; in this lab the page
`editorconfig-format (5)` exists on purpose.

**Reset:** `rm -f ~/practice/edit.txt`. Type `exit` to leave the root
environment.

**Check:** What do the numbers in parentheses tell you? Answer: the
manual section: 1 is user commands, 5 is file formats, 8 is system
administration commands.

**Covers:** C-Step09-022..C-Step09-029

## Unit U-Step09-search: Search Inside a Page {#u-step09-search}

**Book:** *Ten Steps to Linux Survival*, [man, is that info apropos?](../../Step09.md#man-is-that-info-apropos)

**Objective:** Find the option for a task inside a long page, by piping
or saving `man` output and searching it with `grep -i`.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell operations
```

*Container Bash:*

```bash
lab reset
cd ~/practice
```

**Predict:** You want to copy a folder with `cp`. Which words do you
search for in `man cp`: `recurs` or `folder`?

**Trace:** Covers C-Step09-030, C-Step09-031 and C-Step09-032.

*Container Bash:*

```bash
man cp | grep -i "recurs"
man cp > cp.txt
grep -i "recurs" cp.txt
```

*Output:*

```text
              copy contents of special files when recursive
       -R, -r, --recursive
              copy directories recursively
              copy contents of special files when recursive
       -R, -r, --recursive
              copy directories recursively
```

**Vary:** Search for the word that tells you how to keep file attributes
(C-Step09-033, C-Step09-034).

*Container Bash:*

```bash
grep -i "preserv" cp.txt | head -n 3
man man | head -n 1
```

**Expect:** Lines that describe `-p` and `--preserve`, and the heading
line of the page for `man` itself.

*Output:*

```text
              same as -dR --preserve=all
       -d     same as --no-dereference --preserve=links
       -p     same as --preserve=mode,ownership,timestamps
MAN(1)                        Manual pager utils                        MAN(1)
```

**Diagnose:** If `grep` prints nothing, try a shorter word (`recurs`, not
`recursively`) and keep the `-i` so that case does not matter.

**Reset:** `rm -f ~/practice/cp.txt ~/practice/ls.txt ~/practice/edit.txt`

**Check:** Why do both `man cp | grep ...` and `grep ... cp.txt` show the
same lines? Answer: both read the same text; `man` does not use its pager
when the output goes to a pipe or a file. The book's web-search advice and
links (C-Step09-038, C-Step09-039) have no command to run.

**Covers:** C-Step09-030..C-Step09-034, C-Step09-038..C-Step09-039
