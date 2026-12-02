# Study Guide: And So On (admin)

This file belongs to *Ten Steps to Linux Survival Study Guide*, the
companion of the book *Ten Steps to Linux Survival*. The route through
all the units is in *Ten Steps to Linux Survival Curriculum*
([curriculum](../curriculum.md)). The units follow the chapter "And So
On" (system files, services, packages, finding programs, cron, rebooting,
signals and exit status) and the Appendices (cheat sheet and worked
examples).

## How to use this guide

Work each unit in four moves: predict, run, observe, explain. Write your
prediction down before you press Enter, then compare it with what you see.

**Two kinds of prompt.** A block labeled *Host shell* is typed on your own
computer, in the book directory. A block labeled *Container Bash* is typed
at the Bash prompt inside the practice lab. A block labeled *Output* shows
what you should see.

**Three places to work.** Every one of them is a disposable container. When
you type `exit`, it is removed. Nothing here changes your own computer.

| You need | Host command | What it gives you |
| --- | --- | --- |
| Everyday commands | `bash exercises/linux/env/docker.sh shell admin` | The ordinary `learner` shell, without `sudo`. |
| `sudo` or root | `bash exercises/linux/env/docker.sh root --as learner admin` | The same user, with `sudo` working. |
| A root prompt | `bash exercises/linux/env/docker.sh root admin` | You are `root` at a `#` prompt. |
| Reboot, shutdown | `bash exercises/linux/env/docker.sh machine up admin` | A small machine with a real init (see the unit on rebooting). |

Inside a container, `lab list admin` lists the lessons, `lab prepare admin
LESSON` sets one up in `~/practice/admin/LESSON`, and `lab reset` deletes
`~/practice` and builds it again. Each lesson is independent.

**Variable output.** Process numbers, dates, sizes and file counts depend
on your run. Each unit says which parts differ. The sample outputs were
run in the lab image on 2026-12-02.

**Learning log.** After each unit write one line in your notes: the unit
ID, your prediction, what you saw, and one sentence that explains any
difference.

## Unit U-Step10: Look Around /etc {#u-step10}

**Book:** *Ten Steps to Linux Survival*, [One-Stop Shopping](../../Step10.md#one-stop-shopping)

**Objective:** List `/etc`, pick out two files by exact name, and open
the manual page of one of them.

**Lab:** Directory: `~/practice/admin/etc`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell admin
```

*Container Bash:*

```bash
lab prepare admin etc
cd ~/practice/admin/etc
```

**Predict:** `/etc` holds system settings as text files. Will the names
`group` and `hosts` both be in it?

**Trace:** Covers C-Step10-001, C-Step10-003 and C-Step10-004. The `-x`
option of `grep` matches the whole line, so only that exact name prints.

*Container Bash:*

```bash
ls /etc | grep -x group
ls /etc | grep -x hosts
```

*Output:*

```text
group
hosts
```

**Vary:** List every name in `/etc` that starts with `h`, and read the
manual page for `hosts` (C-Step10-006, C-Step10-007).

*Container Bash:*

```bash
ls -d /etc/h*
man 5 hosts | head -n 1
```

**Expect:** The list holds only paths that start with `/etc/h`, including
`/etc/hosts`. The page header is `hosts(5)` for file formats.

*Output:*

```text
/etc/host.conf
/etc/hostname
/etc/hosts
/etc/hosts.allow
/etc/hosts.deny
hosts(5)                      File Formats Manual                     hosts(5)
```

**Diagnose:** If `grep -x group` prints nothing, check that you typed `-x`
and the name in lowercase. The full `/etc` listing (C-Step10-002,
C-Step10-005) differs from one system to another.

**Reset:** Nothing to restore. `lab prepare admin etc` makes the scratch
folder again.

**Check:** Why does `grep -x group` print one line, while `grep group` would
print more? Answer: `-x` requires the whole line to equal `group`; without
it, any name that contains `group` matches.

**Covers:** C-Step10-001..C-Step10-007

## Unit U-Step10-services: Start and Stop a Service {#u-step10-services}

**Book:** *Ten Steps to Linux Survival*, [Service Station](../../Step10.md#service-station)

**Objective:** List the service scripts in `/etc/init.d`, stop, start and
restart the Samba service, and confirm that the server process runs.

**Lab:** Directory: `~`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh root admin
```

You are `root` at a `#` prompt in a disposable container. Stopping Samba
here affects only this container.

*Container Bash:*

```bash
lab prepare admin services
cd ~
```

**Predict:** After `/etc/init.d/samba stop`, will `pgrep -x smbd` print a
process number? What exit status do you expect?

**Trace:** Covers C-Step10-008, C-Step10-009 and C-Step10-010.

*Container Bash:*

```bash
ls /etc/init.d | head -n 8
/etc/init.d/samba stop
pgrep -x smbd
echo "pgrep=$?"
/etc/init.d/samba start
```

*Output:*

```text
cron
dnsmasq
nmbd
procps
rsync
samba
samba-ad-dc
smbd
[ ok ] Stopping Samba daemons: nmbd smbd.
pgrep=1
[ ok ] Starting Samba daemons: nmbd smbd.
```

`pgrep` printed nothing, and its status is 1: no `smbd` runs.

**Vary:** Restart the service and check the server is back (C-Step10-011).

*Container Bash:*

```bash
/etc/init.d/samba restart
pgrep -x smbd > /dev/null && echo smbd running
```

**Expect:** Two `[ ok ]` lines, stopping and then starting, and then
`smbd running`.

*Output:*

```text
[ ok ] Stopping Samba daemons: nmbd smbd.
[ ok ] Starting Samba daemons: nmbd smbd.
smbd running
```

**Diagnose:** If you see `Permission denied`, you are the `learner`, not
`root`: start the root prompt with `docker.sh root admin` (without
`--as learner`). If `samba` is missing from `/etc/init.d`, you are not in
the `admin` lab.

**Reset:** `lab prepare admin services`. Type `exit` to leave and remove
the container.

**Check:** Which process names does the service control? Answer: `nmbd`
and `smbd`, as the `[ ok ]` lines say.

**Covers:** C-Step10-008..C-Step10-011

## Unit U-Step10-packages: Update, Install and Remove Packages {#u-step10-packages}

**Book:** *Ten Steps to Linux Survival*, [Package Management](../../Step10.md#package-management)

**Objective:** Refresh the package lists, simulate and run an upgrade,
install a package from the lab's local repository, run the program, and
remove it.

**Lab:** Directory: `~/practice/admin/packages`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh root --as learner admin
```

This container has `sudo` and uses a tiny local repository on disk; it
cannot reach the internet and cannot change your computer.

*Container Bash:*

```bash
lab prepare admin packages
cd ~/practice/admin/packages
```

**Predict:** The program `traceroute` was removed from this lab on
purpose. Before you install it, what does `which traceroute` print?

**Trace:** Covers C-Step10-012, C-Step10-016 and C-Step10-017. Update
first: without a package list, `apt-get install` has nothing to choose
from.

*Container Bash:*

```bash
which traceroute; echo "status=$?"
sudo apt-get update
sudo apt-get install traceroute
traceroute -n -m 1 127.0.0.1
```

*Output:*

```text
status=1
Get:1 file:/opt/lab/admin/repo ./ InRelease
Ign:1 file:/opt/lab/admin/repo ./ InRelease
Get:2 file:/opt/lab/admin/repo ./ Release
Ign:2 file:/opt/lab/admin/repo ./ Release
Get:3 file:/opt/lab/admin/repo ./ Packages [1,338 B]
Reading package lists...
...
The following NEW packages will be installed:
  traceroute
0 upgraded, 1 newly installed, 0 to remove and 0 not upgraded.
Need to get 0 B/60.5 kB of archives.
After this operation, 162 kB of additional disk space will be used.
Get:1 file:/opt/lab/admin/repo ./ traceroute 1:2.1.5-1 [60.5 kB]
...
Setting up traceroute (1:2.1.5-1) ...
...
traceroute to 127.0.0.1 (127.0.0.1), 1 hops max, 60 byte packets
 1  127.0.0.1  0.036 ms  0.015 ms  0.010 ms
```

The package sizes and the `debconf` warning lines (about no dialog
program) are trimmed or differ. Times differ for you.

**Vary:** Upgrade checks (C-Step10-013, C-Step10-014, C-Step10-015), then
remove the package (C-Step10-018 and the remove form of C-Step10-017). The
upgrade commands find nothing to do. `remove` asks `Do you want to
continue? [Y/n]`: type `y` and press Enter.

*Container Bash:*

```bash
sudo apt-get dist-upgrade
sudo apt-get upgrade
sudo apt-get --simulate dist-upgrade
sudo apt-get remove traceroute
which traceroute; echo "status=$?"
```

**Expect:** Each upgrade ends with `0 upgraded, 0 newly installed, 0 to
remove and 0 not upgraded.` The removal lists `traceroute` under `The
following packages will be REMOVED:`, and afterwards `which` prints nothing
and the status is 1. Add `sudo apt-get purge traceroute` to also remove
its settings (it has none left to remove, and it asks the same question).

*Output:*

```text
Calculating upgrade... Done
0 upgraded, 0 newly installed, 0 to remove and 0 not upgraded.
...
The following packages will be REMOVED:
  traceroute
0 upgraded, 0 newly installed, 1 to remove and 0 not upgraded.
After this operation, 162 kB disk space will be freed.
Do you want to continue? [Y/n] y
Removing traceroute (1:2.1.5-1) ...
status=1
```

**Diagnose:** If `apt-get install` says `has no installation candidate`,
you skipped `sudo apt-get update`. If it asks for a password or says
`no new privileges`, you are in the ordinary shell and not in
`docker.sh root --as learner admin`. If `remove` prints `Abort.`, you
typed anything other than `y` at the question.

**Reset:** Type `exit` to remove the container, or `lab prepare admin
packages`.

**Check:** Which command refreshes the list of what is available, and
which one changes the installed software? Answer: `apt-get update` only
refreshes the lists; `install`, `remove`, `upgrade` change what is
installed.

**Covers:** C-Step10-012..C-Step10-018

## Unit U-Step10-deb: Install a Downloaded .deb File {#u-step10-deb}

**Book:** *Ten Steps to Linux Survival*, [Other Sources](../../Step10.md#other-sources)

**Objective:** Install a package file with `dpkg -i`, run the installed
program, and see why the book warns about software from outside the
distribution.

**Lab:** Directory: `~/practice/admin/packages`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh root --as learner admin
```

*Container Bash:*

```bash
lab prepare admin packages
cd ~/practice/admin/packages
ls
```

**Predict:** The lesson leaves a file `somesoftware.deb` in the folder.
What do you expect to find in `/usr/local/bin` after `dpkg -i`?

**Trace:** Covers C-Step10-019.

*Container Bash:*

```bash
sudo dpkg -i somesoftware.deb
somesoftware
```

*Output:*

```text
Selecting previously unselected package somesoftware.
(Reading database ... 25918 files and directories currently installed.)
Preparing to unpack somesoftware.deb ...
Unpacking somesoftware (1.0) ...
Setting up somesoftware (1.0) ...
somesoftware 1.0
```

The count of files differs for you.

**Vary:** Try the same command as the ordinary user, in the ordinary
shell. Leave with `exit` and start `docker.sh shell admin` (host shell).
Then type:

*Container Bash:*

```bash
lab prepare admin packages
cd ~/practice/admin/packages
dpkg -i somesoftware.deb
```

**Expect:** A refusal, because installing a package changes system
folders, and only `root` may do that:

*Output:*

```text
dpkg: error: requested operation requires superuser privilege
```

**Diagnose:** If `dpkg` says the file does not exist, run `lab prepare
admin packages` and check with `ls`. If it reports missing dependencies,
the file is not the lab's own.

**Reset:** `exit` removes the container, and the installed program with it.

**Check:** Why does the book prefer the distribution's repository over a
downloaded file? Answer: a repository tracks the versions and the
dependencies of the packages, while a file you downloaded is something
you must track and update yourself.

**Covers:** C-Step10-019

## Unit U-Step10-which: Which Program Will Run {#u-step10-which}

**Book:** *Ten Steps to Linux Survival*, [Which which is Which?](../../Step10.md#which-which-is-which)

**Objective:** Find where a command lives with `which`, read its status
when it finds nothing, and list every copy with `which -a`.

**Lab:** Directory: `~/practice/admin/which`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell admin
```

*Container Bash:*

```bash
lab prepare admin which
cd ~/practice/admin/which
```

**Predict:** What does `which curl` print, and what do you expect
`which no-such-command-here` to print and to return?

**Trace:** Covers C-Step10-020, C-Step10-022 and C-Step10-023 (an
intended failure).

*Container Bash:*

```bash
which curl
which sh
which no-such-command-here
echo $?
```

*Output:*

```text
/usr/bin/curl
/usr/bin/sh
1
```

`which` printed nothing for the missing name; the `1` is the status that
`echo $?` printed.

**Vary:** List all copies of `ls` on your path (C-Step10-025).

*Container Bash:*

```bash
which -a ls
```

**Expect:** One path per copy, here two:

*Output:*

```text
/usr/bin/ls
/bin/ls
```

**Diagnose:** If `which` prints nothing for `curl`, you may not be in the
`admin` lab. A missing program gives status 1 and no message.

**Reset:** Nothing to restore.

**Check:** What does the status 1 of `which` tell a script? Answer: the
program was not found on the search path.

**Covers:** C-Step10-020..C-Step10-025

## Unit U-Step10-locate: Find Files by Name {#u-step10-locate}

**Book:** *Ten Steps to Linux Survival*, [Which which is Which?](../../Step10.md#which-which-is-which)

**Objective:** Search with `locate` and with `find`, and see why a new
file is found by `find` at once but by `locate` only after the database is
updated.

**Lab:** Directory: `~/practice/admin/locate`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell admin
```

*Container Bash:*

```bash
lab prepare admin locate
cd ~/practice/admin/locate
```

**Predict:** You create `lib/md5demo.txt`. Which of `find` and `locate`
will see it right away?

**Trace:** Covers C-Step10-026, C-Step10-027 to C-Step10-030 and
C-Step10-032 (an intended failure).

*Container Bash:*

```bash
locate md5 | head -n 3
mkdir lib
touch lib/md5demo.txt lib/other.txt
find . -name 'md5*'
locate md5demo
echo "status=$?"
```

*Output:*

```text
/usr/bin/md5sum
/usr/bin/md5sum.textutils
/usr/include/openssl/md5.h
./lib/md5demo.txt
status=1
```

`find` read the disk now and found the file. `locate` printed nothing and
returned 1: its database is built earlier, so it does not know the new
file yet. The other paths differ for you.

**Vary:** Update the database as the administrator, and search the whole
disk with `find` (C-Step10-033 and C-Step10-034). `updatedb` needs `sudo`,
so use the root exercise environment:

*Host shell:*

```bash
bash exercises/linux/env/docker.sh root --as learner admin
```

*Container Bash:*

```bash
lab prepare admin locate
cd ~/practice/admin/locate
mkdir lib; touch lib/md5demo.txt
locate md5demo
echo "status=$?"
sudo updatedb
locate md5demo
find / -name '*md5*' 2>/dev/null | head -n 3
```

**Expect:** The first `locate` prints nothing (status 1). After
`updatedb`, it prints the absolute path of the file. The `find /` command
lists many paths containing `md5`, such as `/usr/bin/md5sum`. The `2>/dev/null`
hides the messages about folders you may not read.

*Output:*

```text
status=1
/home/learner/practice/admin/locate/lib/md5demo.txt
```

The `find /` lines differ for you and arrive in no fixed order.

**Diagnose:** If `locate` says `command not found`, you are not in the
`admin` lab. If `sudo` says `no new privileges`, use `docker.sh root --as
learner admin`.

**Reset:** `lab prepare admin locate`.

**Check:** Which command reads the disk now, and which reads a database?
Answer: `find` reads the disk now; `locate` reads a database that is
updated from time to time (or by `sudo updatedb`).

**Covers:** C-Step10-026..C-Step10-034

## Unit U-Step10-foo: Why `foo` Is Not Found but `./foo` Runs {#u-step10-foo}

**Book:** *Ten Steps to Linux Survival*, [Which which is Which?](../../Step10.md#which-which-is-which)

**Objective:** Explain why a program in the current folder needs `./` in
front, and run it by its full path or by `./`.

**Lab:** Directory: `~/practice/admin/foo-try`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell admin
```

*Container Bash:*

```bash
lab prepare admin foo-try
cd ~/practice/admin/foo-try
```

**Predict:** You make a script named `foo` and mark it executable. Will
typing just `foo` run it?

**Trace:** Covers C-Step10-039 to C-Step10-045. The script prints `foo
ran`.

*Container Bash:*

```bash
printf '#!/bin/bash\necho foo ran\n' > foo
chmod +x foo
foo
echo "status=$?"
./foo
$PWD/foo
```

*Output:*

```text
bash: line 5: foo: command not found
status=127
foo ran
foo ran
```

The first line holds `foo: command not found`; your shell can print it
without `line 5`, and a stock system may offer a suggestion after it. The
status 127 means "command not found".

**Vary:** Print the search path (C-Step10-046). Then read the file `~/foo`
that the lesson `foo-book` makes (C-Step10-035, C-Step10-036, C-Step10-037,
C-Step10-038).

*Container Bash:*

```bash
echo $PATH
lab prepare admin foo-book
cd ~
ls -l foo
foo
$HOME/foo
./foo
```

**Expect:** The path is a list of folders separated by colons, with no `.`
and no empty element. `ls -l` shows `-rwxrwx---`; plain `foo` is not
found; the other two run the script.

*Output:*

```text
/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
-rwxrwx--- 1 learner learner 25 Dec  2 14:05 foo
bash: line 23: foo: command not found
foo ran
foo ran
```

The date and the line number differ for you.

**Diagnose:** If `./foo` says `Permission denied`, the file is not
executable: run `chmod +x foo`. If it says `bad interpreter`, check the
first line `#!/bin/bash`.

**Reset:** `lab prepare admin foo-try` (and `foo-book` for `~/foo`).

**Check:** Why is the current folder not in `PATH`? Answer: for safety. A
program in the folder you happen to be in should not run by accident when
you type a short name.

**Covers:** C-Step10-035..C-Step10-046

## Unit U-Step10-cron: Schedules with cron {#u-step10-cron}

**Book:** *Ten Steps to Linux Survival*, [Over and Over and Over](../../Step10.md#over-and-over-and-over)

**Objective:** Open your crontab, read the five time fields of a line,
and edit another user's crontab with `sudo` in a real editor.

**Lab:** Directory: `~/practice/admin/cron`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell admin
```

*Container Bash:*

```bash
lab prepare admin cron
cd ~/practice/admin/cron
```

**Predict:** The five fields are minute, hour, day of month, month and day
of week. What do you expect `0 5 * * 1` to mean?

**Trace:** Covers C-Step10-047 (with the editor program `cat`, so
that no editor opens), C-Step10-049, C-Step10-050 and C-Step10-051.

*Container Bash:*

```bash
export EDITOR=cat
crontab -e
printf '# m h  dom mon dow   command\n0 5 * * 1 tar -zcf /var/backups/home.tgz /home/\n' > sample.cron
grep -v '^#' sample.cron | awk '{print "minute=" $1, "hour=" $2, "dom=" $3, "mon=" $4, "dow=" $5}'
```

*Output:*

```text
no crontab for learner - using an empty one
# Edit this file to introduce tasks to be run by cron.
# 
# Each task to run has to be defined through a single line
...
# For more information see the manual pages of crontab(5) and cron(8)
# 
# m h  dom mon dow   command
No modification made
minute=0 hour=5 dom=* mon=* dow=1
```

`0 5 * * 1` is 5 a.m. every Monday. The comment block is trimmed.

**Vary:** Change the line to run at 22:30 every day (C-Step10-053). Then
edit the crontab of the other user `otheruser` (C-Step10-054). That needs
`sudo`, so use the root exercise environment.

*Container Bash:*

```bash
printf '30 22 * * * /bin/true\n' > sample.cron
grep -v '^#' sample.cron | awk '{print "minute=" $1, "hour=" $2, "dom=" $3, "mon=" $4, "dow=" $5}'
```

*Output:*

```text
minute=30 hour=22 dom=* mon=* dow=*
```

*Host shell:*

```bash
bash exercises/linux/env/docker.sh root --as learner admin
```

*Container Bash:*

```bash
export EDITOR=vi
sudo crontab -e -u otheruser
```

In `vi`, press `G` (go to the end), `o` (open a new line below), type
`0 5 * * 1 /bin/true`, press Esc, then type `:wq` and press Enter.

**Expect:** `crontab: installing new crontab`. Then check:

*Container Bash:*

```bash
sudo crontab -l -u otheruser | tail -n 2
crontab -l
```

*Output:*

```text
# m h  dom mon dow   command
0 5 * * 1 /bin/true
no crontab for learner
```

Your own crontab did not change: the edit was for `otheruser` only.

**Diagnose:** If `crontab -e` asks you to select an editor, set `EDITOR`
first (`export EDITOR=vi`). If `vi` is hard to leave, press Esc and type
`:q!` to quit without saving.

**Reset:** `lab prepare admin cron`. Type `exit` to remove the root
container.

**Check:** What does the line `0 5 * * 1` run, and when? Answer: its
command, at 5:00 a.m. on every Monday.

**Covers:** C-Step10-047..C-Step10-054

## Unit U-Step10-machine: Reboot and Shut Down the Lab Machine {#u-step10-machine}

**Book:** *Ten Steps to Linux Survival*, [Start Me Up](../../Step10.md#start-me-up)

**Objective:** Run `sudo reboot` and `sudo shutdown -h now` on a lab
machine, and see which files survive a reboot and what a shutdown leaves.

**Lab:** Directory: `~`

**Reassurance.** These two commands act on the disposable lab machine, a
small container with its own init program. They do not reboot or shut
down your computer. The only real risk is losing what you made inside
that machine, and the last step removes it.

*Host shell:*

```bash
bash exercises/linux/env/docker.sh machine up admin
bash exercises/linux/env/docker.sh machine shell admin
```

*Container Bash:*

```bash
echo kept > ~/keep.txt
echo gone > /tmp/gone.txt
ls ~/keep.txt /tmp/gone.txt
```

**Predict:** After a reboot, which of the two files survives: the one in
your home directory or the one in `/tmp`? Will the session stay open?

**Trace:** Covers C-Step10-055 (`sudo reboot`). The command does not
return: it ends your session, and the machine starts again by itself.

*Container Bash:*

```bash
sudo reboot
```

*Output:*

```text
learner@lab:~/practice$ sudo reboot
```

Your terminal returns to the host. Wait about ten seconds, then ask the
machine (host shell):

*Host shell:*

```bash
bash exercises/linux/env/docker.sh machine status admin
bash exercises/linux/env/docker.sh machine shell admin
```

*Container Bash:*

```bash
ls ~/keep.txt
ls /tmp/gone.txt
exit
```

*Output:*

```text
state running boots 2 exit-code 0
learner@lab:~/practice$ ls ~/keep.txt
/home/learner/keep.txt
learner@lab:~/practice$ ls /tmp/gone.txt
ls: cannot access '/tmp/gone.txt': No such file or directory
```

The machine counts its boots (`boots 2`). A file in your home directory
survives a reboot; files in `/tmp` and `/run` do not.

**Vary:** Shut down instead of rebooting (C-Step10-056). Enter the machine
and type the command. After it, the session ends and the machine stays down.

*Container Bash:*

```bash
sudo shutdown -h now
```

*Host shell:*

```bash
bash exercises/linux/env/docker.sh machine status admin
bash exercises/linux/env/docker.sh machine shell admin
```

**Expect:** The machine has stopped and does not restart by itself. The
status and the refusal read:

*Output:*

```text
state exited boots 2 exit-code 130
docker.sh: machine admin/box is not running (state exited); use: docker.sh machine up admin box
```

The exit code 130 is how this lab marks a halt (a reboot ends with 129 and
the machine comes back). To work again, remove the stopped machine and
start a new one:

*Host shell:*

```bash
bash exercises/linux/env/docker.sh machine down admin
bash exercises/linux/env/docker.sh machine up admin
```

**Diagnose:** If you try to enter the machine too early after a reboot,
wait a few seconds and run `machine status admin` until it says `state
running`. If `machine up` says a machine already runs, use `machine shell
admin`. If a shell does not accept `sudo reboot`, you are in the ordinary
`docker.sh shell`, not in the machine.

**Reset:** `bash exercises/linux/env/docker.sh machine down admin` removes
the machine and everything in it.

**Check:** What did the file in `/tmp` do after the reboot, and what does
that say about where to keep things? Answer: it was gone; keep anything you
need in your home directory, not in `/tmp`.

**Covers:** C-Step10-055..C-Step10-056

## Unit U-Step10-signals: Send a Signal with kill {#u-step10-signals}

**Book:** *Ten Steps to Linux Survival*, [Turn on Your Signals](../../Step10.md#turn-on-your-signals)

**Objective:** Start a process, kill it with signal 9 in three spellings,
and read the status 137 that `wait` reports.

**Lab:** Directory: `~/practice/admin/signals`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell admin
```

*Container Bash:*

```bash
lab prepare admin signals
cd ~/practice/admin/signals
```

**Predict:** A process killed by signal 9 reports the status 128 plus 9.
What number is that?

**Trace:** Covers C-Step10-057, C-Step10-061, C-Step10-062 and
C-Step10-063. `$!` is the number of the last background process.

*Container Bash:*

```bash
sleep 60 &
kill -s 9 $!
wait $!
echo $?
```

*Output:*

```text
137
```

The shell also prints a notice that `sleep 60` was `Killed`.

**Vary:** The two other spellings and the name of signal 9 (C-Step10-058,
C-Step10-059, C-Step10-064 to C-Step10-071).

*Container Bash:*

```bash
sleep 60 & kill -9 $!; wait $!; echo $?
sleep 60 & kill -s SIGKILL $!; wait $!; echo $?
kill -l 9
```

**Expect:** The first two print `137` again, and `kill -l 9` prints the
name of signal 9.

*Output:*

```text
137
137
KILL
```

**Diagnose:** If the number is not 137, the process ended in another way
(for example it finished first). If `kill` says `No such process`, the
command ran after the process was gone.

**Reset:** `pkill -x sleep`, then `lab prepare admin signals`.

**Check:** What do `kill -s 9`, `kill -9` and `kill -s SIGKILL` have in
common? Answer: they send the same signal, KILL (number 9), which the
process cannot ignore.

**Covers:** C-Step10-057..C-Step10-071

## Unit U-Step10-status: Exit Status {#u-step10-status}

**Book:** *Ten Steps to Linux Survival*, [Exit, Smiling](../../Step10.md#exit-smiling)

**Objective:** Read the status `$?` of a command that works and of one
that fails.

**Lab:** Directory: `~/practice/admin/status`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell admin
```

*Container Bash:*

```bash
lab prepare admin status
cd ~/practice/admin/status
```

**Predict:** `ls foo` works and `ls bar` fails. What status do you expect
after each one?

**Trace:** Covers C-Step10-072 to C-Step10-079 (C-Step10-074 is an
intended error).

*Container Bash:*

```bash
touch foo
ls foo
echo $?
ls bar
echo $?
```

*Output:*

```text
foo
0
ls: cannot access 'bar': No such file or directory
2
```

The book prints the older `ls: cannot access bar:` without quotes; today
the name is quoted.

**Vary:** Hide the message and keep the status (C-Step10-081).

*Container Bash:*

```bash
ls bar 2>/dev/null; echo $?
```

**Expect:** Nothing on screen except the status `2`.

**Diagnose:** If you see `1` or another number for `ls bar`, you are not
using GNU `ls`. If `ls foo` fails, run `touch foo` first.

**Reset:** `lab prepare admin status`.

**Check:** What does `echo $?` print right after a command that works?
Answer: `0`. A failure prints a non-zero number (here `2`).

**Covers:** C-Step10-072..C-Step10-081

## Unit U-Step10-chain: Chain Commands with && and || {#u-step10-chain}

**Book:** *Ten Steps to Linux Survival*, [Exit, Smiling](../../Step10.md#exit-smiling)

**Objective:** Predict whether the second command runs after `&&` and
after `||`, and check the final status.

**Lab:** Directory: `~/practice/admin/status`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell admin
```

*Container Bash:*

```bash
lab prepare admin status
cd ~/practice/admin/status
```

**Predict:** `ls foo && ls bar` runs `ls bar` only if `ls foo` works.
`ls foo || ls bar` runs `ls bar` only if `ls foo` fails. What does each
line print, and what status is left?

**Trace:** Covers C-Step10-082 to C-Step10-085. The folder holds `foo`.

*Container Bash:*

```bash
ls foo && ls bar
echo $?
ls foo || ls bar
echo $?
```

*Output:*

```text
foo
ls: cannot access 'bar': No such file or directory
2
foo
0
```

**Vary:** Swap the order, so the failing command is first (C-Step10-086
to C-Step10-089).

*Container Bash:*

```bash
ls bar && ls foo
echo $?
ls bar || ls foo
echo $?
```

**Expect:** After `&&` with a failing first command, nothing else runs
and the status is `2`. After `||`, the second command runs and prints
`foo`, and the status is 0.

*Output:*

```text
ls: cannot access 'bar': No such file or directory
2
ls: cannot access 'bar': No such file or directory
foo
0
```

**Diagnose:** If `ls foo` fails, the lesson state is gone: run `lab prepare
admin status` again.

**Reset:** `lab prepare admin status`.

**Check:** Which operator runs the second command only after a failure?
Answer: `||`.

**Covers:** C-Step10-082..C-Step10-089

## Unit U-Step10-true: true, false and Quiet Chains {#u-step10-true}

**Book:** *Ten Steps to Linux Survival*, [Exit, Smiling](../../Step10.md#exit-smiling)

**Objective:** Use `true` and `false` as statuses of 0 and 1, and read the
status of four chains with their error messages hidden.

**Lab:** Directory: `~/practice/admin/status`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell admin
```

*Container Bash:*

```bash
lab prepare admin status
cd ~/practice/admin/status
```

**Predict:** `true` always works and `false` always fails. What do `echo
$?` print after each?

**Trace:** Covers C-Step10-090 to C-Step10-093 and C-Step10-102.

*Container Bash:*

```bash
true; echo $?
false; echo $?
```

*Output:*

```text
0
1
```

**Vary:** Four chains with the message hidden (C-Step10-094 to
C-Step10-101). Read the status of the last command, which is the `echo`.

*Container Bash:*

```bash
touch foo
ls foo && ls bar 2>/dev/null; echo $?
ls foo || ls bar 2>/dev/null; echo $?
ls bar 2>/dev/null && ls foo; echo $?
ls bar 2>/dev/null || ls foo; echo $?
```

**Expect:** The first chain prints `foo` and then `2`: `ls bar` fails with
2 and `$?` still holds that 2 when `echo` runs. The second prints `foo`
and `0`. The third prints only `2`. The fourth prints `foo` and `0`.

*Output:*

```text
foo
2
foo
0
2
foo
0
```

**Diagnose:** If you get `0` where you expected `2`, read what the `echo`
checks: the last command of the line before the semicolon.

**Reset:** `lab prepare admin status`.

**Check:** Which of the four lines prints no `foo`, and why? Answer: the
third, because `ls bar` fails, so `&&` skips `ls foo`.

**Covers:** C-Step10-090..C-Step10-102

## Unit U-Appendices-help: Cheat Sheet Keys {#u-appendices-help}

**Book:** *Ten Steps to Linux Survival*, [Cheat Sheet](../../Appendices.md#cheat-sheet)

**Objective:** Open `man` and `info` from the cheat sheet and leave both
with `q`.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell admin
```

*Container Bash:*

```bash
cd ~/practice
```

**Predict:** Which single key leaves both readers?

**Trace:** Covers C-Appendices-001 and C-Appendices-002 (keys). Type each
command, look at the screen, press `q`, then print the status.

*Container Bash:*

```bash
man man
echo "status=$?"
info
echo "status=$?"
```

*Output:*

```text
 Manual page man(1) line 1 (press h for help or q to quit)
status=0
File: dir,      Node: Top,      This is the top of the INFO tree.
status=0
```

**Vary:** Print only the first line of the manual page, with no pager.

*Container Bash:*

```bash
man man | head -n 1
```

**Expect:** One line, and no key is needed because no pager opens:

*Output:*

```text
MAN(1)                        Manual pager utils                        MAN(1)
```

**Diagnose:** If a screen does not respond, press `q`. In `info`, `q`
leaves the whole program.

**Reset:** Nothing to restore.

**Check:** What status do both programs return after `q`? Answer: 0.

**Covers:** C-Appendices-001..C-Appendices-003

## Unit U-Appendices: Find Lines with a Pipe of greps {#u-appendices}

**Book:** *Ten Steps to Linux Survival*, [Keep It Simple, Stupid](../../Appendices.md#keep-it-simple-stupid)

**Objective:** Use two `grep` commands in a pipe to find lines that have
an opening bracket but no closing one.

**Lab:** Directory: `~/practice/admin/markdown`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell admin
```

*Container Bash:*

```bash
lab prepare admin markdown
cd ~/practice/admin/markdown
```

**Predict:** The folder holds `one.md` and `two.md`. The first `grep`
keeps lines with `[`; the second drops lines with `]`. Which lines are
left?

**Trace:** Covers C-Appendices-004.

*Container Bash:*

```bash
grep '\[' *.md | grep -v ']'
```

*Output:*

```text
one.md:See [Important System
two.md:if [ $rc != 0 -a -n "$pdfinfo"
```

**Vary:** Count the lines (C-Appendices-006). Then replay the book's
chain on the two files with the checker script (C-Appendices-005), which
runs from the book folder `/book`.

*Container Bash:*

```bash
grep '\[' *.md | grep -v ']' | wc -l
cd /book && python3 exercises/linux/verify.py appendix
```

**Expect:** The count is `2`. The script prints one `ok` line for each
appendix case, and ends with `1 of 1 groups passed`.

*Output:*

```text
2
ok   appendix/X-app-chain
ok   appendix/X-app-grep-chain
ok   appendix/X-app-script
1 of 1 groups passed
```

**Diagnose:** If `grep` prints nothing, run `lab prepare admin markdown`
and `cd` into the folder. If the script says it cannot find the file,
check that you are in `/book`.

**Reset:** `lab prepare admin markdown`.

**Check:** Why does `[ $rc = 0 ]` not appear in the result? Answer: its
line also holds `]`, so `grep -v ']'` drops it.

**Covers:** C-Appendices-004..C-Appendices-006

## Unit U-Appendices-chain: Make Files with && {#u-appendices-chain}

**Book:** *Ten Steps to Linux Survival*, [Chain Gangs](../../Appendices.md#chain-gangs)

**Objective:** Build a folder with files in one line using `&&`, do the
same in separate steps, and see `&&` stop a chain after a failure.

**Lab:** Directory: `~/practice/admin/chain`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell admin
```

*Container Bash:*

```bash
lab prepare admin chain
cd ~/practice/admin/chain
```

**Predict:** `mkdir -p scratch/d && cd scratch && touch a b c d/e` does
four things. What will `ls` show at the end?

**Trace:** Covers C-Appendices-007 and C-Appendices-008, and the long
form C-Appendices-009 to C-Appendices-014. The Try-it box asks for a
scratch folder in place of `/tmp/foo`.

*Container Bash:*

```bash
mkdir -p scratch/d && cd scratch && touch a b c d/e
ls
cd ..
```

*Output:*

```text
a
b
c
d
```

`ls` prints the names in columns on a terminal and one per line in a pipe.

**Vary:** Run `cd nodir && touch x` (C-Appendices-015, C-Appendices-016, an
intended failure) and check with `ls` that no `x` appeared.

*Container Bash:*

```bash
cd nodir && touch x
echo "status=$?"
ls
```

**Expect:** `cd` fails, so `touch` never runs. You see the error and the
status 1, and `ls` does not show `x`:

*Output:*

```text
bash: cd: nodir: No such file or directory
status=1
```

**Diagnose:** If the first command says `No such file or directory`, you
are in a folder that does not exist. Use `cd ~/practice/admin/chain`.

**Reset:** `rm -rf ~/practice/admin/chain/scratch`, or `lab prepare admin
chain`.

**Check:** Why did `touch x` not run? Answer: `&&` runs the second
command only when the first one succeeds.

**Covers:** C-Appendices-007..C-Appendices-016

## Unit U-Appendices-script: Install a Program from Source {#u-appendices-script}

**Book:** *Ten Steps to Linux Survival*, [Simple Scripts](../../Appendices.md#simple-scripts)

**Objective:** Run a script that installs packages, builds a small
program from source with `cmake` and `make`, installs it, and ends with a
running program.

**Lab:** Directory: `~/practice/admin/installrdp`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh root --as learner admin
```

This is the root exercise environment: `sudo` works, the package
repository is a local folder, and the "FreeRDP" source is a small stand-in
project inside the lab. Nothing leaves the container and nothing touches
your computer.

*Container Bash:*

```bash
lab prepare admin installrdp
cd ~/practice/admin/installrdp
cat installrdp
```

**Predict:** The script installs packages, clones the source, builds it,
installs it and runs `xfreerdp --version`. What do you expect the last
two lines to be?

**Trace:** Covers C-Appendices-017 and C-Appendices-019. The script is
the book's, with two changes for the lab: a local `git clone` address and
a shorter package list. The run takes about a minute; the output below is
trimmed.

*Container Bash:*

```bash
sudo bash ./installrdp
```

*Output:*

```text
...
Cloning into 'FreeRDP'...
done.
...
The following NEW packages will be installed:
  libcunit1 libcunit1-dev
...
[ 33%] Built target freerdp
[ 50%] Building C object CMakeFiles/xfreerdp.dir/xfreerdp.c.o
[ 66%] Linking C executable xfreerdp
[ 66%] Built target xfreerdp
[100%] Built target freerdp-tests
...
Install the project...
...
-- Installing: /usr/local/bin/xfreerdp
...
/usr/local/bin/xfreerdp
xfreerdp: FreeRDP stand-in 1.1.0 (OpenSSL 3.0.13 30 Jan 2024)
```

The last two lines come from `which xfreerdp` and `xfreerdp --version`.
Library versions, file counts and progress lines differ for you.

**Vary:** Remove a name from the package list and run the script again
(C-Appendices-018).

*Container Bash:*

```bash
sed -i 's/ libcunit1-dev//' installrdp
grep -n 'apt-get -y install build' installrdp
sudo bash ./installrdp
```

**Expect:** The changed package list shows in the `grep` line, and the
second run still ends with the same two lines, because the package is
already installed:

*Output:*

```text
6:sudo apt-get -y install build-essential cmake libssl-dev
...
/usr/local/bin/xfreerdp
xfreerdp: FreeRDP stand-in 1.1.0 (OpenSSL 3.0.13 30 Jan 2024)
```

**Diagnose:** If `sudo` says `no new privileges`, you are not in
`docker.sh root --as learner admin`. If `git clone` says the folder
exists, you ran the script before: that line is harmless here. If a
program cannot find its library, check that `/etc/ld.so.conf.d/freerdp.conf`
exists and run `sudo ldconfig`.

**Reset:** `exit` removes the container with everything the script
installed. `lab prepare admin installrdp` restores the script.

**Check:** Why does the script use `echo ... | sudo tee file` and not `sudo
echo ... > file`? Answer: the `>` is done by your own shell, before `sudo`
runs, so a normal user gets `Permission denied`; `tee` runs under `sudo`
and does the write as `root`. Evidence: your log line holds the last two
lines of the run.

**Covers:** C-Appendices-017..C-Appendices-019
