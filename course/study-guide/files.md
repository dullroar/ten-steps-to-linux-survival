# Ten Steps to Linux Survival Study Guide: Files and Directories

This is the second part of *Ten Steps to Linux Survival Study Guide*. It goes with the book *Ten Steps to Linux Survival* (chapter "File Under Directories") and with *Ten Steps to Linux Survival Curriculum*, which gives the route through all units: [the curriculum](../curriculum.md).

## How to use this guide

Every unit has the same moves: **predict**, **run**, **observe**, **explain**, **log**. Write down what you expect before you press Enter, then compare. Keep one learning log line per unit: `Prediction`, `Observed`, `Why`.

- *Host shell:* is your own computer's terminal, in the book directory. You only use it to open the lab.
- *Container Bash:* is the Bash prompt inside the practice lab (`learner@lab:~/practice$`). It is a disposable container: nothing touches your computer, and `exit` removes it all.
- *Output:* is what the lab printed when this guide was written. Dates, sizes, numbers and process lists differ on your machine; each unit says which.

Open the lab for this part with the command below. Every unit starts with `lab prepare files LESSON`, which builds the files that the unit needs in `~/practice` or in `~/sandbox`. A lesson never depends on another, and it is safe to repeat.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

The first unit that needs administrator rights (permissions with `chown`) uses a separate root practice container. Its unit says how to open it.

## Unit U-Step02: Where Things Live {#u-step02}

**Book:** *Ten Steps to Linux Survival*, [File Under "Directories"](../../Step02.md#file-under-directories)

**Objective:** Find `etc` and `usr` in the top directory, create the practice directory with the book's script and put it back with `reset`.

**Lab:** Directory: `~/practice`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files orientation
cd ~/practice
```

**Predict:** Write down which of `etc`, `usr`, `bin` and `home` you expect `ls /` to show.

**Trace:** Coverage IDs C-Step02-001, C-Step02-003, C-Step02-004, C-Step02-005 and C-Step02-006. `/` is the top of the whole directory tree. The script runs from the book directory (`/book` in the lab); running `start` again is safe.

*Container Bash:*

```sh
ls /
```

*Output:*

```text
bin  bin.usr-is-merged  book  boot  dev  etc  home  lib  lib64  lib.us ...
```

*Container Bash:*

```sh
cd /book
bash exercises/linux/workspace.sh start
```

*Output:*

```text
Practice root ready: /home/learner/practice
```

*Container Bash:*

```sh
cd ~/practice
ls / | grep -x -e etc -e usr
```

*Output:*

```text
etc
usr
```

**Vary:** Look inside `/usr` (C-Step02-007).

*Container Bash:*

```sh
ls /usr
```

*Output:*

```text
bin  games  include  lib  lib64  libexec  local  sbin  share  src
```

**Expect:** `ls /` lists `bin`, `etc`, `home`, `usr` and more (the long line is cut here with `...`). `ls / | grep -x -e etc -e usr` prints exactly `etc` and `usr`. `/usr` holds `bin`, `lib` and `share`, among others.

**Diagnose:** If `bash: exercises/linux/workspace.sh: No such file or directory` appears, you did not `cd /book` first. If `grep` prints nothing, check that you typed `-x` (whole-line match) and the two `-e` patterns.

**Reset:** Make a mess, then restore the practice directory with the book's script (C-Step02-008):

*Container Bash:*

```sh
touch scratch-file && mkdir Lab && echo damaged > Foo/a
ls
```

*Output:*

```text
Foo  Invoices  Lab  scratch-file
```

*Container Bash:*

```sh
cd /book
bash exercises/linux/workspace.sh reset
```

*Output:*

```text
Practice root ready: /home/learner/practice
```

The scratch file, the new `Lab` folder and the damaged `Foo/a` are gone after `reset`; only `Foo` and `Invoices` remain. (The `touch` line is only there to make something to clean up.)

**Check:** Question: what does `reset` do to files you made in `~/practice`? Answer: it deletes the practice directory and builds `Foo` and `Invoices` again, so your own files are gone. Evidence: a log line with what `ls` showed after the reset.

**Covers:** C-Step02-001..C-Step02-008

## Unit U-Step02-listing: Listing Files {#u-step02-listing}

**Book:** *Ten Steps to Linux Survival*, [Looking at Files](../../Step02.md#looking-at-files)

**Objective:** Read the four forms of `ls` (`ls`, `ls -a`, `ls -l`, `ls -al`) and explain each column of the long listing.

**Lab:** Directory: `~/practice`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files listing
cd ~/practice
```

**Predict:** Write down which hidden name `ls -a` will add to the practice directory, and which two special names it will add to the listing of `Foo`.

**Trace:** Coverage IDs C-Step02-009 to C-Step02-012. The dates in the long listing are the moment your lab was built; yours differ.

*Container Bash:*

```sh
ls
```

*Output:*

```text
Foo  Invoices
```

*Container Bash:*

```sh
ls -a
```

*Output:*

```text
.  ..  Foo  Invoices  .practice-root
```

*Container Bash:*

```sh
ls -l
```

*Output:*

```text
total 8
drwxr-xr-x 3 learner learner 4096 Dec  2 14:19 Foo
drwxr-xr-x 2 learner learner 4096 Dec  2 14:19 Invoices
```

*Container Bash:*

```sh
ls -al
```

*Output:*

```text
total 20
drwxr-xr-x 4 learner learner 4096 Dec  2 14:19 .
drwxr-x--- 1 learner learner 4096 Dec  2 14:19 ..
drwxr-xr-x 3 learner learner 4096 Dec  2 14:19 Foo
drwxr-xr-x 2 learner learner 4096 Dec  2 14:19 Invoices
-rw-r--r-- 1 learner learner   58 Dec  2 14:19 .practice-root
```

`ls -a` showed `.` (this directory), `..` (its parent) and the hidden file `.practice-root`, which marks the practice directory. In `ls -l` the first character of a line is the type (`-` file, `d` directory), then nine permission characters, a link count, the owner, the group, the size, the date and the name.

**Vary:** Go into `Foo` and repeat all four (C-Step02-013 to C-Step02-020). Then run three in one line with `;` (C-Step02-019).

*Container Bash:*

```sh
cd Foo
ls
```

*Output:*

```text
a  b  c  d
```

*Container Bash:*

```sh
ls -a
```

*Output:*

```text
.  ..  a  b  c  d
```

*Container Bash:*

```sh
ls -l
```

*Output:*

```text
total 4
-rw-r--r-- 1 learner learner    0 Dec  2 14:19 a
-rw-r--r-- 1 learner learner    0 Dec  2 14:19 b
-rw-r--r-- 1 learner learner    0 Dec  2 14:19 c
drwxr-xr-x 2 learner learner 4096 Dec  2 14:19 d
```

*Container Bash:*

```sh
ls -al
```

*Output:*

```text
total 12
drwxr-xr-x 3 learner learner 4096 Dec  2 14:19 .
drwxr-xr-x 4 learner learner 4096 Dec  2 14:19 ..
-rw-r--r-- 1 learner learner    0 Dec  2 14:19 a
-rw-r--r-- 1 learner learner    0 Dec  2 14:19 b
-rw-r--r-- 1 learner learner    0 Dec  2 14:19 c
drwxr-xr-x 2 learner learner 4096 Dec  2 14:19 d
```

*Container Bash:*

```sh
ls; ls -a; ls -l
```

*Output:*

```text
a  b  c  d
.  ..  a  b  c  d
total 4
-rw-r--r-- 1 learner learner    0 Dec  2 14:19 a
-rw-r--r-- 1 learner learner    0 Dec  2 14:19 b
-rw-r--r-- 1 learner learner    0 Dec  2 14:19 c
drwxr-xr-x 2 learner learner 4096 Dec  2 14:19 d
```

**Expect:** In `Foo`, `a`, `b` and `c` are empty files (size 0) and `d` is a directory (type `d`, size 4096). Owner and group are `learner` (C-Step02-020).

**Diagnose:** If `ls -l` shows `total` but no rows, the directory is empty. If your `Foo` is empty or missing, run `lab reset`.

**Reset:** `lab reset`

**Check:** Question: how do you tell a file from a directory in `ls -l`? Answer: the first character of the line is `-` for a file and `d` for a directory. Evidence: one `ls -l` line of yours with the owner and size marked.

**Covers:** C-Step02-009..C-Step02-020

## Unit U-Step02-parameters: Options, Short and Long {#u-step02-parameters}

**Book:** *Ten Steps to Linux Survival*, [A Brief Detour Around Parameters](../../Step02.md#a-brief-detour-around-parameters)

**Objective:** Use short and long options (`-r` and `--reverse`, `-R` and `--recursive`, `-a` and `--all`) and show that they do the same thing.

**Lab:** Directory: `~/practice`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files parameters
cd ~/practice
```

**Predict:** `-r` reverses the order and `-R` goes into subdirectories. Write down what `ls -r` prints in `Foo` and what `ls -R` adds.

**Trace:** Coverage IDs C-Step02-023, C-Step02-026 to C-Step02-031. `diff` compares two things and prints nothing when they are the same. `<( ... )` hands `diff` the output of a command as if it were a file.

*Container Bash:*

```sh
cd ~/practice
ls -r
```

*Output:*

```text
Invoices  Foo
```

*Container Bash:*

```sh
cd ~/practice/Foo
ls -r
```

*Output:*

```text
d  c  b  a
```

*Container Bash:*

```sh
ls -R
```

*Output:*

```text
.:
a  b  c  d

./d:
e
```

*Container Bash:*

```sh
ls -a > /dev/null
diff <(ls -a) <(ls --all)
```

**Vary:** The long names (C-Step02-032):

*Container Bash:*

```sh
ls --reverse; ls --recursive
```

*Output:*

```text
d  c  b  a
.:
a  b  c  d

./d:
e
```

Long options can be stacked as words (C-Step02-025). In a folder that holds a backup name `x~`, `--almost-all` hides `.` and `..` and `--ignore-backups` hides `x~`:

*Container Bash:*

```sh
cd ~/sandbox/lsdemo
ls -a
```

*Output:*

```text
.  ..  a  b  c  d  x~
```

*Container Bash:*

```sh
ls --recursive --almost-all --ignore-backups
```

*Output:*

```text
.:
a  b  c  d

./d:
e
```

Two commands change files, so try them only here (C-Step02-024 and C-Step02-022). `tar xvf` unpacks an archive; `rm --recursive --force *` deletes everything in the current directory without asking, so do it only in the sandbox folder:

*Container Bash:*

```sh
cd ~/sandbox/untar
tar xvf backup.tar
```

*Output:*

```text
Foo/
Foo/b
Foo/d/
Foo/d/e
Foo/a
Foo/c
```

*Container Bash:*

```sh
cd ~/sandbox/rm-demo
ls -a
```

*Output:*

```text
.  ..  sub  x  y
```

*Container Bash:*

```sh
rm --recursive --force *
ls -a
```

*Output:*

```text
.  ..
```

**Expect:** The short and long forms give the same lines. The `diff` printed nothing, which means "no difference". The recursive listing prints `.:` and `./d:` headings.

**Diagnose:** If `diff` prints lines starting with `<` or `>`, the two commands differ; check your spelling (`--all`, not `--al`). If `ls -r` shows `Foo` and `Invoices` in the practice directory you are one level up; `cd Foo`.

**Reset:** `lab prepare files parameters` rebuilds the sandbox folders; `lab reset` restores `~/practice`.

**Check:** Question: why can you not tell the short and long forms apart by their output? Answer: they are two spellings of the same option; the long names are easier to read in scripts. Evidence: the two `diff` lines in your log (empty output, with your own words).

**Covers:** C-Step02-021..C-Step02-032

## Unit U-Step02-viewing: Looking Inside Files {#u-step02-viewing}

**Book:** *Ten Steps to Linux Survival*, [More Poking at Files](../../Step02.md#more-poking-at-files)

**Objective:** Show a whole file with `cat`, a page at a time with `less`, the end of a file with `tail`, and ask what kind of file something is with `file`.

**Lab:** Directory: `~/practice`. The lesson makes the script `installrdp` and a 30-line log `local.log`; the image has `/var/log/dmesg` and `/var/log/syslog`.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files viewing
cd ~/practice
```

**Predict:** Write down how many lines `tail` shows when you give it no number, and what `file installrdp` will call the script.

**Trace:** Coverage IDs C-Step02-033, C-Step02-041, C-Step02-037 and C-Step02-038. The output of `cat installrdp` is the 22-line script; only the start is shown here.

*Container Bash:*

```sh
cat installrdp
```

*Output:*

```text
#!/bin/bash
sudo apt-get -y install git
cd ~
git clone git://github.com/FreeRDP/FreeRDP.git
cd FreeRDP
sudo apt-get -y install build-essential git-core cmake libssl-dev libx11-dev lib
...
```

*Container Bash:*

```sh
file installrdp
```

*Output:*

```text
installrdp: Bourne-Again shell script, ASCII text executable
```

`tail` prints the last 10 lines by default; `-n 15` asks for 15 (the long lines are cut with `...`):

*Container Bash:*

```sh
cd /var/log
tail dmesg
```

*Output:*

```text
[    3.913318] Bluetooth: BNEP socket layer initialized
[    3.914888] Bluetooth: RFCOMM TTY layer initialized
[    3.914895] Bluetooth: RFCOMM socket layer initialized
[    3.914900] Bluetooth: RFCOMM ver 1.11
[    3.935772] init: failsafe main process (732) killed by TERM signal
[    4.046700] init: cups main process (896) killed by HUP signal
[    4.046710] init: cups main process ended, respawning
[    4.186239] init: samba-ad-dc main process (919) terminated with st ...
[    4.328999] r8169 0000:02:00.0 eth0: link down
[    4.329037] IPv6: ADDRCONF(NETDEV_UP): eth0: link is not ready
```

*Container Bash:*

```sh
tail -n 15 dmesg
```

*Output:*

```text
[    3.899169] Bluetooth: HCI socket layer initialized
[    3.899170] Bluetooth: L2CAP socket layer initialized
[    3.899179] Bluetooth: SCO socket layer initialized
[    3.913306] Bluetooth: BNEP (Ethernet Emulation) ver 1.3
[    3.913309] Bluetooth: BNEP filters: protocol multicast
[    3.913318] Bluetooth: BNEP socket layer initialized
[    3.914888] Bluetooth: RFCOMM TTY layer initialized
[    3.914895] Bluetooth: RFCOMM socket layer initialized
[    3.914900] Bluetooth: RFCOMM ver 1.11
[    3.935772] init: failsafe main process (732) killed by TERM signal
[    4.046700] init: cups main process (896) killed by HUP signal
[    4.046710] init: cups main process ended, respawning
[    4.186239] init: samba-ad-dc main process (919) terminated with st ...
[    4.328999] r8169 0000:02:00.0 eth0: link down
[    4.329037] IPv6: ADDRCONF(NETDEV_UP): eth0: link is not ready
```

**Vary:** Page through a file with `less` (C-Step02-035 and C-Step02-036). This needs a real terminal and your keyboard: type `less local.log`. Space shows the next page, `/line 2` searches forward, `q` quits. These are the screens in a 10-line terminal.

*Container Bash:*

```sh
less local.log
```

The first screen (the last line is `less`'s status line):

*Output:*

```text
line 1
line 2
line 3
line 4
line 5
line 6
line 7
line 8
line 9
local.log
```

After pressing Space:

*Output:*

```text
line 10
line 11
line 12
line 13
line 14
line 15
line 16
line 17
line 18
:
```

After typing `/line 2[0-9]` and Enter, the first match is at the top:

*Output:*

```text
line 20
line 21
line 22
line 23
line 24
line 25
line 26
line 27
line 28
:
```

Then follow a file as it grows (C-Step02-039 and C-Step02-040): `tail -f syslog` prints the last lines and keeps waiting. A line that another terminal appends to the file shows up at the bottom, and `Ctrl-C` stops the command. The sample below was run with such a line appended while `tail -f` waited. The first ten lines it printed (the old end of the file) are left out and marked `...`.

*Container Bash:*

```sh
tail -f syslog
```

*Output:*

```text
...
Dec 13 19:24:01 host demo: this line was appended while tail -f was running
^C
```

*Container Bash:*

```sh
echo status=$?
```

*Output:*

```text
status=130
```

**Expect:** In `less` each key changes the screen as shown, and `q` brings the prompt back. `tail -f` shows the last 10 lines and then the appended line, and `Ctrl-C` ends it (the `^C` appears and the status is 130).

**Diagnose:** If `less` seems stuck, press `q`. If `tail -f` does not return, press `Ctrl-C` (it does not close the shell). If `tail dmesg` says `No such file or directory`, you are not in `/var/log`.

**Reset:** `q` leaves `less`, `Ctrl-C` leaves `tail -f`. `lab prepare files viewing` rebuilds the practice files.

**Check:** Question: how do you leave `less`? Answer: press `q`. Evidence: a log line with the first line the screen showed after you pressed Space.

**Covers:** C-Step02-033..C-Step02-041

## Unit U-Step02-standins: Make Your Own Sample Files {#u-step02-standins}

**Book:** *Ten Steps to Linux Survival*, [More Poking at Files](../../Step02.md#more-poking-at-files)

**Objective:** Build stand-in files with `printf` and `seq`, look at them with `cat`, `file` and `tail`, and follow a growing file with a background job.

**Lab:** Directory: `~/practice/Foo`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files standins
cd ~/practice/Foo
```

**Predict:** Write down what `file sample.sh` will say about a file whose first line is `#!/bin/bash`.

**Trace:** Coverage IDs C-Step02-042 to C-Step02-050. First go up to `~/practice`, write a three-line script, then a 30-line log. `seq 1 30` counts from 1 to 30 and `sed` puts `line ` in front of each number.

*Container Bash:*

```sh
cd ..
printf '#!/bin/bash\necho first\necho second\n' > sample.sh
cat sample.sh
```

*Output:*

```text
#!/bin/bash
echo first
echo second
```

*Container Bash:*

```sh
file sample.sh
```

*Output:*

```text
sample.sh: Bourne-Again shell script, ASCII text executable
```

*Container Bash:*

```sh
seq 1 30 | sed 's/^/line /' > local.log
tail local.log
```

*Output:*

```text
line 21
line 22
line 23
line 24
line 25
line 26
line 27
line 28
line 29
line 30
```

*Container Bash:*

```sh
tail -n 15 local.log
```

*Output:*

```text
line 16
line 17
line 18
line 19
line 20
line 21
line 22
line 23
line 24
line 25
line 26
line 27
line 28
line 29
line 30
```

**Vary:** A plain text file (C-Step02-051), then `tail -f` as a background job that writes into a file (C-Step02-052 to C-Step02-057). The `&` at the end of a line starts the command in the background. `kill %1` ends job number 1.

*Container Bash:*

```sh
printf 'Just some words.\n' > notes; file notes
```

*Output:*

```text
notes: ASCII text
```

*Container Bash:*

```sh
tail -f local.log > followed.txt &
```

*Output:*

```text
[1] 95
```

*Container Bash:*

```sh
echo appended after start >> local.log
sleep 1
kill %1
tail -n 1 followed.txt
```

*Output:*

```text
appended after start
[1]+  Terminated              tail -f local.log > followed.txt
```

**Expect:** `file` calls the script `Bourne-Again shell script, ASCII text executable` (because of its `#!/bin/bash` first line) and calls the other file `ASCII text`. `tail` of `local.log` prints `line 21` to `line 30`, and `tail -n 15` prints `line 16` to `line 30`. The background job copied the new line into `followed.txt`.

**Diagnose:** If `kill %1` says `no such job`, the job already ended or you opened a new shell. If `followed.txt` lacks the new line, wait a second and run `tail -n 1 followed.txt` again.

**Reset:** `lab prepare files standins`, then `cd ~/practice/Foo`.

**Check:** Question: what does `&` at the end of a command do? Answer: it runs the command in the background, so you get the prompt back. Evidence: a log line with the last line of `followed.txt`.

**Covers:** C-Step02-042..C-Step02-057

## Unit U-Step02-sorting: Sorting Text {#u-step02-sorting}

**Book:** *Ten Steps to Linux Survival*, [Sorting Things Out](../../Step02.md#sorting-things-out)

**Objective:** Combine three invoice files with `cat`, count their lines with `wc -l` and sort them as text by the whole line or by a chosen column.

**Lab:** Directory: `~/practice/Invoices`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files sorting
cd ~/practice/Invoices
```

**Predict:** The three files together have a few lines each. Write down how many lines `cat *` will print in total, and which line you think sorts first.

**Trace:** Coverage IDs C-Step02-058 to C-Step02-063 and C-Step02-069 to C-Step02-073. `*` stands for every file name in the directory. `|` sends the output of one command into the next. `wc -l` counts lines. `head -n 2` keeps the first two.

*Container Bash:*

```sh
ls
```

*Output:*

```text
ElevatorTrucks  FarmCombines  FarmTractors
```

*Container Bash:*

```sh
cat ElevatorTrucks
```

*Output:*

```text
Truck   brakes  200
Truck   tires   400
Truck   tires   400
Truck   tires   400
Truck   winch   100
```

*Container Bash:*

```sh
cat *
```

*Output:*

```text
Truck   brakes  200
Truck   tires   400
Truck   tires   400
Truck   tires   400
Truck   winch   100
Combine motor   1500
Combine brakes  400
Combine tires   2500
Tractor motor   1000
Tractor brakes  300
Tractor tires   2000
```

*Container Bash:*

```sh
cat * | wc -l
```

*Output:*

```text
11
```

*Container Bash:*

```sh
sort *
```

*Output:*

```text
Combine brakes  400
Combine motor   1500
Combine tires   2500
Tractor brakes  300
Tractor motor   1000
Tractor tires   2000
Truck   brakes  200
Truck   tires   400
Truck   tires   400
Truck   tires   400
Truck   winch   100
```

*Container Bash:*

```sh
sort * | head -n 2
```

*Output:*

```text
Combine brakes  400
Combine motor   1500
```

**Vary:** Sort by a column with `-k` (key). `-k 2` starts at the second word. `-b` ignores the extra blanks before the key (C-Step02-063, C-Step02-064 and C-Step02-073).

*Container Bash:*

```sh
sort -k 2 *
```

*Output:*

```text
Truck   brakes  200
Tractor brakes  300
Combine brakes  400
Tractor motor   1000
Combine motor   1500
Tractor tires   2000
Combine tires   2500
Truck   tires   400
Truck   tires   400
Truck   tires   400
Truck   winch   100
```

*Container Bash:*

```sh
sort -k 3 *
```

*Output:*

```text
Truck   winch   100
Tractor motor   1000
Combine motor   1500
Truck   brakes  200
Tractor tires   2000
Combine tires   2500
Tractor brakes  300
Truck   tires   400
Truck   tires   400
Truck   tires   400
Combine brakes  400
```

*Container Bash:*

```sh
sort -b -k 3 * | head -n 4
```

*Output:*

```text
Truck   winch   100
Tractor motor   1000
Combine motor   1500
Truck   brakes  200
```

**Expect:** `cat * | wc -l` prints `11`. The first two lines of `sort *` start with `Combine`. With `-k 3`, the lines sort as text in the order of their third word. Your `-k 3` order of the four lines with `400` can differ from the book's printed text: this lab's locale breaks the tie differently, and `sort -b -k 3` gives the book's order.

**Diagnose:** If `cat *` prints fewer than 11 lines, you are in the wrong directory; `cd ~/practice/Invoices`. If `sort` complains `No such file`, a name had a space or the glob matched nothing.

**Reset:** `lab reset`

**Check:** Question: why does `sort -b -k 3 * | head -n 4` start with `Truck winch 100`, then `Tractor motor 1000`? Answer: it sorts the third word as text, and the text `100` comes before `1000`, which comes before `1500` and `200`. Evidence: your four lines in the log, with a sentence on why `1000` is before `200`.

**Covers:** C-Step02-058..C-Step02-064, C-Step02-069..C-Step02-073, C-Step02-078

## Unit U-Step02-sorting-numeric: Sorting Numbers {#u-step02-sorting-numeric}

**Book:** *Ten Steps to Linux Survival*, [Sorting Things Out](../../Step02.md#sorting-things-out)

**Objective:** Sort by the amount as a number with `-n`, drop duplicates with `-u`, and use the long option names.

**Lab:** Directory: `~/practice/Invoices`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files sorting
cd ~/practice/Invoices
```

**Predict:** Text order puts `1000` before `200`. Write down where `200` will be when you sort numerically.

**Trace:** Coverage IDs C-Step02-065 to C-Step02-068 and C-Step02-074 to C-Step02-077. `-n` compares numbers; `tail -n 3` shows the three largest.

*Container Bash:*

```sh
sort -k 3 -n *
```

*Output:*

```text
Truck   winch   100
Truck   brakes  200
Tractor brakes  300
Combine brakes  400
Truck   tires   400
Truck   tires   400
Truck   tires   400
Tractor motor   1000
Combine motor   1500
Tractor tires   2000
Combine tires   2500
```

*Container Bash:*

```sh
sort -k 3 -n * | head -n 3
```

*Output:*

```text
Truck   winch   100
Truck   brakes  200
Tractor brakes  300
```

*Container Bash:*

```sh
sort -k 3 -n * | tail -n 3
```

*Output:*

```text
Combine motor   1500
Tractor tires   2000
Combine tires   2500
```

**Vary:** Remove repeated lines with `-u` (unique), once with short and once with long names (C-Step02-067, C-Step02-068, C-Step02-076 and C-Step02-077). Then use `LC_ALL=C` to switch to plain byte order for one command (C-Step02-079).

*Container Bash:*

```sh
sort -k 3 -n -u *
```

*Output:*

```text
Truck   winch   100
Truck   brakes  200
Tractor brakes  300
Truck   tires   400
Tractor motor   1000
Combine motor   1500
Tractor tires   2000
Combine tires   2500
```

*Container Bash:*

```sh
sort --key 3 --numeric-sort --unique *
```

*Output:*

```text
Truck   winch   100
Truck   brakes  200
Tractor brakes  300
Truck   tires   400
Tractor motor   1000
Combine motor   1500
Tractor tires   2000
Combine tires   2500
```

*Container Bash:*

```sh
LC_ALL=C sort -k 2 * | head -n 2; LC_ALL=C sort -b -k 2 * | head -n 2
```

*Output:*

```text
Truck   brakes  200
Truck   tires   400
Truck   brakes  200
Tractor brakes  300
```

**Expect:** The numeric sort lists `Truck winch 100`, `Truck brakes 200`, `Tractor brakes 300`, ... up to `2500`. The unique forms print 8 lines, the same ones for short and long names. `LC_ALL=C` changes the tie order a little.

**Diagnose:** If more than 8 lines appear with `-u`, you left out `-k 3` or `-n`. If both forms differ, check that the long names are spelled `--key 3 --numeric-sort --unique`.

**Reset:** `lab reset`

**Check:** Question: why is `200` before `1000` with `-n` but after it without? Answer: `-n` compares the values as numbers; without it the text `1000` sorts before `200` because `1` comes before `2`. Evidence: the first three lines of your numeric sort.

**Covers:** C-Step02-065..C-Step02-068, C-Step02-074..C-Step02-077, C-Step02-079

## Unit U-Step02-copying: Copy and Move {#u-step02-copying}

**Book:** *Ten Steps to Linux Survival*, [Rearranging Deck Chairs](../../Step02.md#rearranging-deck-chairs)

**Objective:** Copy a file with `cp`, compare it with `cmp`, copy a directory with `-r`, and rename a file with `mv`.

**Lab:** Directory: `~/practice/Invoices` (you move up one level, then make a scratch directory).

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files copying
cd ~/practice/Invoices
```

**Predict:** `cp diary.txt diary.bak` leaves two files. Write down what `cmp` prints when two files are identical.

**Trace:** Coverage IDs C-Step02-085 to C-Step02-096. `cmp` prints nothing if the files are the same. `cp -r` (long form `--recursive`) copies a directory and its contents.

*Container Bash:*

```sh
cd ..
mkdir scratch
cd scratch
echo "dear diary" > diary.txt
cp diary.txt diary.bak
cmp diary.txt diary.bak
mkdir thisdir
touch thisdir/one thisdir/two
cp -r thisdir thatdir
cp --recursive thisdir thatdir2
ls thatdir thatdir2
```

*Output:*

```text
thatdir:
one  two

thatdir2:
one  two
```

**Vary:** `mv` moves or renames (C-Step02-097 to C-Step02-101). Rename a log, then rename the backup.

*Container Bash:*

```sh
touch thismonth.log
mv thismonth.log lastmonth.log
ls *.log
```

*Output:*

```text
lastmonth.log
```

*Container Bash:*

```sh
mv diary.bak old.txt
ls
```

*Output:*

```text
diary.txt  lastmonth.log  old.txt  thatdir  thatdir2  thisdir
```

**Expect:** `cmp` printed nothing. `ls thatdir thatdir2` printed `one  two` for each directory. After the moves, `ls *.log` shows only `lastmonth.log`, and the scratch directory holds `old.txt` and no `diary.bak`.

**Diagnose:** If `cp` says `omitting directory`, add `-r`. If `mv` seems to do nothing, check with `ls`: the file now has the new name. If `scratch` already exists, `mkdir` says `File exists`; use `cd scratch`.

**Reset:** `rm -r ~/practice/scratch` or `lab reset`.

**Check:** Question: what is the difference between `cp` and `mv`? Answer: `cp` keeps the original and makes a second file; `mv` leaves only the new name. Evidence: your final `ls` of the scratch directory.

**Covers:** C-Step02-080..C-Step02-101

## Unit U-Step02-removing: Delete With Care {#u-step02-removing}

**Book:** *Ten Steps to Linux Survival*, [Making Files Disappear](../../Step02.md#making-files-disappear)

**Objective:** Delete a file with `rm`, see how a stray space in `rm * .bak` deletes the wrong files, and delete only `*.bak` safely.

**Lab:** Directory: `~/practice/scratch`. Delete only inside this scratch directory: `rm` has no trash can.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files removing
cd ~/practice/scratch
```

**Predict:** Write down which files you think `rm * .bak` removes. Look closely at the space between `*` and `.bak`.

**Trace:** Coverage IDs C-Step02-108 to C-Step02-116. The space makes two arguments: `*` (every file) and `.bak` (a file called `.bak`).

*Container Bash:*

```sh
touch desktop.ini
rm desktop.ini
mkdir MyDissertation
cd MyDissertation
touch Bibliography.bak Bibliography.doc Dissertation.bak Dissertation.doc
ls
```

*Output:*

```text
Bibliography.bak  Bibliography.doc  Dissertation.bak  Dissertation.doc
```

*Container Bash:*

```sh
rm * .bak
```

*Output:*

```text
rm: cannot remove '.bak': No such file or directory
```

*Container Bash:*

```sh
ls
```

**Vary:** The correct pattern is `*.bak`, with no space (C-Step02-117 to C-Step02-122). Make the four files again and delete only the backups.

*Container Bash:*

```sh
touch Bibliography.bak Bibliography.doc Dissertation.bak Dissertation.doc
ls *.bak
```

*Output:*

```text
Bibliography.bak  Dissertation.bak
```

*Container Bash:*

```sh
rm *.bak
ls
```

*Output:*

```text
Bibliography.doc  Dissertation.doc
```

*Container Bash:*

```sh
rm -rf *; ls
```

**Expect:** `rm * .bak` removed all four files and complained `rm: cannot remove '.bak': No such file or directory` (the status is 1). The next `ls` printed nothing. `rm *.bak` removed only the two `.bak` files and left the `.doc` files. The last line `rm -rf *; ls` empties the directory.

**Diagnose:** If `rm` asks `remove regular empty file?`, answer `y`. If `rm *.bak` says `No such file`, the files are not here; check with `ls`. A deleted file cannot be undone; the lesson rebuilds it.

**Reset:** `lab prepare files removing`

**Check:** Question: what did the space in `rm * .bak` do? Answer: it made `*` and `.bak` two separate arguments, so every file was deleted. Evidence: the exact error line you saw.

**Covers:** C-Step02-102..C-Step02-122

## Unit U-Step02-touching: touch and mkdir {#u-step02-touching}

**Book:** *Ten Steps to Linux Survival*, [touch Me](../../Step02.md#touch-me)

**Objective:** Create empty files and set their times with `touch`, and create directories (and the parents above them) with `mkdir`.

**Lab:** Directory: `~/practice/scratch/MyDissertation`; the commands go up one level first.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files touching
cd ~/practice/scratch/MyDissertation
```

**Predict:** Write down what `ls -l` will show for the date of `old.doc` after `touch -d '2000-01-01 00:00' old.doc`, and what it will show after a plain `touch old.doc`.

**Trace:** Coverage IDs C-Step02-137 to C-Step02-146. A plain `touch` makes an empty file or sets the time to now. `-d` and `-t` set a time of your choice. The `ls -l` lines show your own times for the first command and `Dec 24  2014` for the last.

*Container Bash:*

```sh
cd ..
touch NewEmptyDissertation.doc
ls -l NewEmptyDissertation.doc
```

*Output:*

```text
-rw-r--r-- 1 learner learner 0 Dec  2 14:22 NewEmptyDissertation.doc
```

*Container Bash:*

```sh
touch -d '2000-01-01 00:00' old.doc
ls -l old.doc
```

*Output:*

```text
-rw-r--r-- 1 learner learner 0 Jan  1  2000 old.doc
```

*Container Bash:*

```sh
touch old.doc
ls -l old.doc
```

*Output:*

```text
-rw-r--r-- 1 learner learner 0 Dec  2 14:22 old.doc
```

*Container Bash:*

```sh
touch -t 201412242300 NewEmptyDissertation.doc
ls -l NewEmptyDissertation.doc
```

*Output:*

```text
-rw-r--r-- 1 learner learner 0 Dec 24  2014 NewEmptyDissertation.doc
```

**Vary:** Directories (C-Step02-147 to C-Step02-154). `mkdir Xyzzy/Something` fails because `Xyzzy` does not exist yet; `--parents` creates the missing parents (it is also valid for `p/q/r`).

*Container Bash:*

```sh
cd ../Foo
mkdir Bar
ls
```

*Output:*

```text
a  b  Bar  c  d
```

*Container Bash:*

```sh
mkdir Xyzzy/Something
```

*Output:*

```text
mkdir: cannot create directory ‘Xyzzy/Something’: No such file or directory
```

*Container Bash:*

```sh
mkdir --parents Xyzzy/Something
ls Xyzzy
```

*Output:*

```text
Something
```

*Container Bash:*

```sh
mkdir --parents p/q/r
ls p/q
```

*Output:*

```text
r
```

**Expect:** The `2000` date, then the current time after the plain `touch`. `mkdir Xyzzy/Something` printed `mkdir: cannot create directory ‘Xyzzy/Something’: No such file or directory` (with curly quotes). After `--parents`, `ls Xyzzy` shows `Something`.

**Diagnose:** If `ls -l old.doc` says `No such file`, you are in another directory. If `mkdir` says `File exists`, the directory is already there.

**Reset:** `lab prepare files touching`

**Check:** Question: why did the first `mkdir Xyzzy/Something` fail and the second one work? Answer: the first needs `Xyzzy` to exist; `--parents` makes it. Evidence: the two lines of output (the error and `Something`) in your log.

**Covers:** C-Step02-123..C-Step02-154

## Unit U-Step02-navigating: Where Am I? {#u-step02-navigating}

**Book:** *Ten Steps to Linux Survival*, [Navigating Through Life](../../Step02.md#navigating-through-life)

**Objective:** Move with `cd` (absolute, home and relative paths), print the current directory with `pwd`, and use `..` to refer to the parent directory.

**Lab:** Directory: `~/practice/Foo`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files navigating
cd ~/practice/Foo
```

**Predict:** Write down what `pwd` prints after `cd /etc`, after a bare `cd`, and after `cd ~/practice`.

**Trace:** Coverage IDs C-Step02-155 to C-Step02-161 and C-Step02-177 to C-Step02-188. `cd` with no argument, and `cd ~`, both go to your home directory. `cd ~myuser` goes to the home directory of the user `myuser`, an account that exists in the lab. `eval "cd ~$(id -un)"` builds that same command with your own user name.

*Container Bash:*

```sh
cd /etc
pwd
```

*Output:*

```text
/etc
```

*Container Bash:*

```sh
whoami; pwd
```

*Output:*

```text
learner
/etc
```

*Container Bash:*

```sh
cd
pwd
```

*Output:*

```text
/home/learner
```

*Container Bash:*

```sh
cd /etc
cd ~
pwd
```

*Output:*

```text
/home/learner
```

*Container Bash:*

```sh
cd ~myuser
pwd
```

*Output:*

```text
/home/myuser
```

*Container Bash:*

```sh
cd /etc
eval "cd ~$(id -un)"
pwd
```

*Output:*

```text
/home/learner
```

**Vary:** Build a small tree and use `..` (C-Step02-189 to C-Step02-199). `..` always means the parent directory, so from `Baz` you can list the sibling `Bar` as `../Bar`.

*Container Bash:*

```sh
cd ~/practice
pwd
```

*Output:*

```text
/home/learner/practice
```

*Container Bash:*

```sh
mkdir Lab
cd Lab
mkdir Bar Baz
cd Bar
touch a b c
cd ../Baz
touch d e f
ls ..
```

*Output:*

```text
Bar  Baz
```

*Container Bash:*

```sh
ls ../Bar
```

*Output:*

```text
a  b  c
```

*Container Bash:*

```sh
ls ..; ls ../Bar
```

*Output:*

```text
Bar  Baz
a  b  c
```

*Container Bash:*

```sh
ls ../Bar/..
```

*Output:*

```text
Bar  Baz
```

**Expect:** `pwd` prints `/etc`, then `/home/learner`, then `/home/learner/practice`. `ls ..` shows `Bar  Baz`, `ls ../Bar` shows `a  b  c` and `ls ../Bar/..` shows `Bar  Baz` again.

**Diagnose:** If `cd` says `No such file or directory`, check the spelling and whether you used a relative path from the wrong place; type `pwd`. If `mkdir Lab` says `File exists`, `cd Lab`.

**Reset:** `lab reset`

**Check:** Question: from `~/practice/Lab/Baz`, how do you list the files of `Bar`? Answer: `ls ../Bar` (go up one level, then into `Bar`). Evidence: the output `a  b  c` in your log.

**Covers:** C-Step02-155..C-Step02-199

## Unit U-Step02-permissions-root: Owners and Modes at the Root Prompt {#u-step02-permissions-root}

**Book:** *Ten Steps to Linux Survival*, [May I?](../../Step02.md#may-i)

**Objective:** Change the owner (`chown`), the group (`chgrp`) and the mode (`chmod`) of a file as the administrator, and make a script executable.

**Lab:** Directory: `~/sandbox/root-demo` in the root practice container. Changing the owner needs administrator rights, so this unit uses a separate, disposable container where you are `root` (the prompt ends in `#`). Nothing in it touches your computer. The user and group `git` exist there.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh root files
```

*Container Bash:*

```sh
lab prepare files permissions
cd ~/sandbox/root-demo
```

**Predict:** (First type `whoami`: it prints `root`.) The file `foo` is owned by `root` with mode `-rwxr--r--`. Write down what `ls -l` will show after `chown git foo`, then after `chgrp git foo`.

**Trace:** Coverage IDs C-Step02-202 to C-Step02-208. `chown git foo` sets the owner; `chgrp git foo` sets the group; `chmod g+x,o-r foo` gives the group execute and takes read from others (`g` group, `o` others, `u` owner).

*Container Bash:*

```sh
ls -l
```

*Output:*

```text
total 4
-rwxr--r-- 1 root root 17 Dec  2 14:24 foo
```

*Container Bash:*

```sh
chown git foo
ls -l
```

*Output:*

```text
total 4
-rwxr--r-- 1 git root 17 Dec  2 14:24 foo
```

*Container Bash:*

```sh
chgrp git foo
ls -l
```

*Output:*

```text
total 4
-rwxr--r-- 1 git git 17 Dec  2 14:24 foo
```

*Container Bash:*

```sh
chmod g+x,o-r foo
ls -l
```

*Output:*

```text
total 4
-rwxr-x--- 1 git git 17 Dec  2 14:24 foo
```

**Vary:** Change all the bits (C-Step02-210 to C-Step02-213). `chmod u+rwx,g+rwx,o- foo` names the letters; `chmod 770 foo` uses numbers: 4 is read, 2 is write, 1 is execute, so 7 is all three. Then make a new `foo` that is not executable and see the refusal and the fix (C-Step02-214 to C-Step02-219).

*Container Bash:*

```sh
chmod u+rwx,g+rwx,o- foo
ls -l
```

*Output:*

```text
total 4
-rwxrwx--- 1 git git 17 Dec  2 14:24 foo
```

*Container Bash:*

```sh
chmod 770 foo
ls -l
```

*Output:*

```text
total 4
-rwxrwx--- 1 git git 17 Dec  2 14:24 foo
```

*Container Bash:*

```sh
rm -f foo
echo "echo Hello world" > foo
ls -l
```

*Output:*

```text
total 4
-rw-r--r-- 1 root root 17 Dec  2 14:24 foo
```

*Container Bash:*

```sh
./foo
```

*Output:*

```text
bash: ./foo: Permission denied
```

*Container Bash:*

```sh
chmod u+x foo
ls -l
```

*Output:*

```text
total 4
-rwxr--r-- 1 root root 17 Dec  2 14:24 foo
```

*Container Bash:*

```sh
./foo
```

*Output:*

```text
Hello world
```

**Expect:** After `chown git foo` the owner column says `git` and the group still `root`; after `chgrp git foo` both say `git`. The modes read `-rwxr-x---` then `-rwxrwx---` (twice, the same). The new file is `-rw-r--r--` and `./foo` fails with `Permission denied` even for root (status 126), because nobody has the execute bit. After `chmod u+x foo` it prints `Hello world`.

**Diagnose:** If `chown: invalid user: 'git'`, you are not in the root container: leave with `exit` and start it with the host command above. If `Operation not permitted` appears, you are not root.

**Reset:** `lab prepare files permissions` rebuilds `foo`. `exit` removes the whole root container.

**Check:** Question: what number does `chmod` need for `rwxrwx---`? Answer: `770`. Evidence: your `ls -l` line with the mode and owner after `chmod 770 foo`.

**Covers:** C-Step02-202..C-Step02-219

## Unit U-Step02-permissions: Permissions as a Normal User {#u-step02-permissions}

**Book:** *Ten Steps to Linux Survival*, [May I?](../../Step02.md#may-i)

**Objective:** Read the permissions of system files, set the mode of your own file, and see `Permission denied` when a script has no execute bit.

**Lab:** Directory: `~/practice/Lab/Baz`; the commands go to `~/practice/scratch`.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files permissions
cd ~/practice/Lab/Baz
```

**Predict:** Write down who will be allowed to run `./foo2` right after you write it with `echo ... > foo2`.

**Trace:** Coverage IDs C-Step02-200, C-Step02-201, C-Step02-220 to C-Step02-222. System files are owned by `root`; you can read the listing but not change them. The first line of `ls -l` output is the `total`; the dates are the lab's.

*Container Bash:*

```sh
ls -l /etc/init.d
```

*Output:*

```text
total 44
-rwxr-xr-x 1 root root 3103 Feb 27  2024 cron
-rwxr-xr-x 1 root root 4859 Sep 10 17:49 dnsmasq
-rwxr-xr-x 1 root root 1287 Mar 18  2026 nmbd
-rwxr-xr-x 1 root root  959 Mar 24  2024 procps
-rwxr-xr-x 1 root root 4417 Apr 12  2024 rsync
-rwxr-xr-x 1 root root 1645 Sep  9 13:45 samba-ad-dc
-rwxr-xr-x 1 root root 1630 Mar 18  2026 smbd
...
```

*Container Bash:*

```sh
ls -l /etc | head -n 5
```

*Output:*

```text
total 704
-rw-r--r-- 1 root root    3444 Jul  5  2023 adduser.conf
drwxr-xr-x 1 root root    4096 Dec  2 01:34 alternatives
drwxr-xr-x 4 root root    4096 Dec  2 01:34 apparmor.d
drwxr-xr-x 8 root root    4096 Nov 10 14:48 apt
```

*Container Bash:*

```sh
ls -ld /usr/bin
```

*Output:*

```text
drwxr-xr-x 1 root root 4096 Dec  2 01:34 /usr/bin
```

**Vary:** Your own file (C-Step02-223 to C-Step02-235). First a path mistake (C-Step02-223): `scratch` is not below `Baz`, so `cd scratch` fails. The full path works. Then set the mode step by step. `chgrp "$(id -gn)"` puts your own group name in.

*Container Bash:*

```sh
cd scratch
```

*Output:*

```text
bash: cd: scratch: No such file or directory
```

*Container Bash:*

```sh
cd ~/practice/scratch
echo "echo hi" > foo
chmod 744 foo
ls -l foo
```

*Output:*

```text
-rwxr--r-- 1 learner learner 8 Dec  2 14:23 foo
```

*Container Bash:*

```sh
chgrp "$(id -gn)" foo
chmod g+x,o-r foo
ls -l foo
```

*Output:*

```text
-rwxr-x--- 1 learner learner 8 Dec  2 14:23 foo
```

*Container Bash:*

```sh
chmod u+rwx,g+rwx,o- foo
ls -l foo
```

*Output:*

```text
-rwxrwx--- 1 learner learner 8 Dec  2 14:23 foo
```

*Container Bash:*

```sh
chmod 770 foo
ls -l foo
```

*Output:*

```text
-rwxrwx--- 1 learner learner 8 Dec  2 14:23 foo
```

*Container Bash:*

```sh
chmod 750 foo
ls -l foo
```

*Output:*

```text
-rwxr-x--- 1 learner learner 8 Dec  2 14:23 foo
```

The script test (C-Step02-236 to C-Step02-240): a new file has no execute bit, so running it fails until you add one.

*Container Bash:*

```sh
echo "echo Hello world" > foo2
./foo2
```

*Output:*

```text
bash: ./foo2: Permission denied
```

*Container Bash:*

```sh
chmod u+x foo2
./foo2
```

*Output:*

```text
Hello world
```

**Expect:** `cd scratch` printed `bash: cd: scratch: No such file or directory`. The modes read `-rwxr--r--`, `-rwxr-x---`, `-rwxrwx---`, `-rwxrwx---` and `-rwxr-x---`. `./foo2` first printed `bash: ./foo2: Permission denied` and, after `chmod u+x foo2`, `Hello world`.

**Diagnose:** If `./foo2` still says `Permission denied`, check the mode with `ls -l foo2`; you need an `x` in the first group. If you see `command not found`, you left out the `./`.

**Reset:** `lab prepare files permissions`

**Check:** Question: why can you not run a new script at once? Answer: new files get no execute bit; `chmod u+x` adds it for the owner. Evidence: `ls -l foo2` before and after in your log.

**Covers:** C-Step02-200..C-Step02-201, C-Step02-220..C-Step02-240

## Unit U-Step02-zip: zip and unzip {#u-step02-zip}

**Book:** *Ten Steps to Linux Survival*, ["I'll Send You a Tar Ball"](../../Step02.md#ill-send-you-a-tar-ball)

**Objective:** Pack a directory into a `.zip` file, list its contents, and unpack it, answering the question when files already exist.

**Lab:** Directory: `~/sandbox/zip-demo`, then `~/practice`.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files archives
cd ~/sandbox/zip-demo
```

**Predict:** Write down what `zip -r Foo Foo` will print for each file, and whether it will also print the empty directories.

**Trace:** Coverage IDs C-Step02-241 to C-Step02-247. First build the sample (an empty `Foo`, then files in it), then pack it. The long `adding:` lines show each name; `stored 0%` means the file was empty.

*Container Bash:*

```sh
cd Foo
touch a b c
mkdir d
touch d/e
cd ..
zip -r Foo Foo
```

*Output:*

```text
  adding: Foo/ (stored 0%)
  adding: Foo/b (stored 0%)
  adding: Foo/d/ (stored 0%)
  adding: Foo/d/e (stored 0%)
  adding: Foo/a (stored 0%)
  adding: Foo/c (stored 0%)
```

*Container Bash:*

```sh
ls -l Foo.zip
```

*Output:*

```text
-rw-r--r-- 1 learner learner 854 Dec  2 14:23 Foo.zip
```

**Vary:** Unpack over existing files (C-Step02-248). `unzip Foo` finds `Foo.zip` by itself and asks before replacing: press `A` for "all". This is typed at a real terminal; `echo changed > Foo/a` makes the file differ first.

*Container Bash:*

```sh
echo changed > Foo/a
unzip Foo
```

*Output:*

```text
Archive:  Foo.zip
replace Foo/b? [y]es, [n]o, [A]ll, [N]one, [r]ename: A
 extracting: Foo/b
 extracting: Foo/d/e
 extracting: Foo/a
 extracting: Foo/c
```

*Container Bash:*

```sh
ls -s Foo/a
```

*Output:*

```text
0 Foo/a
```

Now the same on the practice `Foo` (C-Step02-260 to C-Step02-264): list the archive with `unzip -l`, and with Python's zip reader as a second tool.

*Container Bash:*

```sh
cd ~/practice
zip -r Foo Foo
```

*Output:*

```text
  adding: Foo/ (stored 0%)
  adding: Foo/Bar/ (stored 0%)
  adding: Foo/Xyzzy/ (stored 0%)
  adding: Foo/Xyzzy/Something/ (stored 0%)
  adding: Foo/b (stored 0%)
  adding: Foo/d/ (stored 0%)
  adding: Foo/d/e (stored 0%)
  adding: Foo/a (stored 0%)
  adding: Foo/c (stored 0%)
```

*Container Bash:*

```sh
unzip -l Foo.zip
```

*Output:*

```text
Archive:  Foo.zip
  Length      Date    Time    Name
---------  ---------- -----   ----
        0  2026-12-02 14:23   Foo/
        0  2026-12-02 14:23   Foo/Bar/
        0  2026-12-02 14:23   Foo/Xyzzy/
        0  2026-12-02 14:23   Foo/Xyzzy/Something/
        0  2026-12-02 14:23   Foo/b
        0  2026-12-02 14:23   Foo/d/
        0  2026-12-02 14:23   Foo/d/e
        0  2026-12-02 14:23   Foo/a
        0  2026-12-02 14:23   Foo/c
---------                     -------
        0                     9 files
```

*Container Bash:*

```sh
python3 -m zipfile -l Foo.zip
```

*Output:*

```text
File Name                                             Modified             Size
Foo/                                           2026-12-02 14:23:20            0
Foo/Bar/                                       2026-12-02 14:23:20            0
Foo/Xyzzy/                                     2026-12-02 14:23:20            0
Foo/Xyzzy/Something/                           2026-12-02 14:23:20            0
Foo/b                                          2026-12-02 14:23:20            0
Foo/d/                                         2026-12-02 14:23:18            0
Foo/d/e                                        2026-12-02 14:23:20            0
Foo/a                                          2026-12-02 14:23:20            0
Foo/c                                          2026-12-02 14:23:20            0
```

**Expect:** The first `zip` printed six `adding:` lines. `unzip Foo` asked `replace Foo/...? [y]es, [n]o, [A]ll, [N]one, [r]ename:`; after `A`, `Foo/a` was an empty file (size 0) again. The listings name each member, including `Foo/d/e`.

**Diagnose:** If `zip: command not found`, you are not in the lab. If `unzip` waits, type `A` and Enter, or `N`. If `unzip -l` says `cannot find`, run `zip -r Foo Foo` in `~/practice` first.

**Reset:** `lab prepare files archives`

**Check:** Question: why does `unzip` ask a question? Answer: the files already exist and it will not overwrite them without your answer. Evidence: the `replace` line from your screen.

**Covers:** C-Step02-241..C-Step02-248, C-Step02-259..C-Step02-264

## Unit U-Step02-tar: tar and gzip {#u-step02-tar}

**Book:** *Ten Steps to Linux Survival*, ["I'll Send You a Tar Ball"](../../Step02.md#ill-send-you-a-tar-ball)

**Objective:** Make a tar archive and a compressed one, list them, unpack them somewhere else and prove that the copy is identical.

**Lab:** Directory: `~/sandbox/tar-demo`, then `~/practice`.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files archives
cd ~/sandbox/tar-demo
```

**Predict:** `tar cvf` writes an archive and `gzip` compresses it. Write down whether `Foo.tar.gz` will be bigger or smaller than `Foo.tar`.

**Trace:** Coverage IDs C-Step02-250 to C-Step02-253. `c` creates, `v` is verbose (prints names), `f` names the file.

*Container Bash:*

```sh
tar cvf Foo.tar Foo/*
```

*Output:*

```text
Foo/a
Foo/b
Foo/c
Foo/d/
Foo/d/e
```

*Container Bash:*

```sh
ls -l Foo.tar
```

*Output:*

```text
-rw-r--r-- 1 learner learner 10240 Dec  2 14:22 Foo.tar
```

*Container Bash:*

```sh
gzip Foo.tar
ls -l Foo.tar.gz
```

*Output:*

```text
-rw-r--r-- 1 learner learner 182 Dec  2 14:22 Foo.tar.gz
```

**Vary:** The Try it on the practice `Foo` (C-Step02-265 to C-Step02-276). `tar tf` lists an archive. The long option forms make an identical archive, which `cmp` proves by printing nothing. `z` compresses; `gzip -t` tests the result; extract it into `elsewhere` and compare with `diff -r`.

*Container Bash:*

```sh
cd ~/practice
tar cvf Foo.tar Foo/*
```

*Output:*

```text
Foo/a
Foo/b
Foo/Bar/
Foo/c
Foo/d/
Foo/d/e
Foo/Xyzzy/
Foo/Xyzzy/Something/
```

*Container Bash:*

```sh
tar tf Foo.tar
```

*Output:*

```text
Foo/a
Foo/b
Foo/Bar/
Foo/c
Foo/d/
Foo/d/e
Foo/Xyzzy/
Foo/Xyzzy/Something/
```

*Container Bash:*

```sh
tar -c -v -f Foo2.tar Foo/*
```

*Output:*

```text
Foo/a
Foo/b
Foo/Bar/
Foo/c
Foo/d/
Foo/d/e
Foo/Xyzzy/
Foo/Xyzzy/Something/
```

*Container Bash:*

```sh
cmp Foo.tar Foo2.tar
tar cvzf Foo.tgz Foo
```

*Output:*

```text
Foo/
Foo/Bar/
Foo/Xyzzy/
Foo/Xyzzy/Something/
Foo/b
Foo/d/
Foo/d/e
Foo/a
Foo/c
```

*Container Bash:*

```sh
ls -l Foo.tgz
```

*Output:*

```text
-rw-r--r-- 1 learner learner 245 Dec  2 14:22 Foo.tgz
```

*Container Bash:*

```sh
gzip -t Foo.tgz
mkdir elsewhere
cd elsewhere
tar xvf ../Foo.tgz
```

*Output:*

```text
Foo/
Foo/Bar/
Foo/Xyzzy/
Foo/Xyzzy/Something/
Foo/b
Foo/d/
Foo/d/e
Foo/a
Foo/c
```

*Container Bash:*

```sh
cd ..
diff -r Foo elsewhere/Foo
tar --create --verbose --file=Foo3.tar Foo/*; cmp Foo.tar Foo3.tar
```

*Output:*

```text
Foo/a
Foo/b
Foo/Bar/
Foo/c
Foo/d/
Foo/d/e
Foo/Xyzzy/
Foo/Xyzzy/Something/
```

**Expect:** The `.tar` file is 10240 bytes; the `.gz` is smaller. `cmp` and `diff -r` print nothing, which means identical. The archive lists the files, `Foo/d/` and `Foo/d/e`. `Foo.tgz` is a small file.

**Diagnose:** If `tar` says `Cannot stat`, the name is wrong or you are in the wrong directory. If `cmp` prints `differ`, one archive was made from other files. If you forgot the `f`, `tar` complains about a missing archive.

**Reset:** `lab prepare files archives`

**Check:** Question: what does `diff -r Foo elsewhere/Foo` printing nothing tell you? Answer: the unpacked copy has exactly the same files and contents. Evidence: the empty output and the names `tar xvf` printed.

**Covers:** C-Step02-249..C-Step02-258, C-Step02-261, C-Step02-265..C-Step02-276

## Unit U-Step02-links: Soft and Hard Links {#u-step02-links}

**Book:** *Ten Steps to Linux Survival*, [Let's link Up!](../../Step02.md#lets-link-up)

**Objective:** Make a soft link (`ln -s`) and a hard link (`ln`), and show with inode numbers that hard links are the same file.

**Lab:** Directory: `~/sandbox/links-demo`, then `~/practice/Foo`.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files links
cd ~/sandbox/links-demo
```

**Predict:** Write down what the first column of `ls -l` shows for a link (`l`?) and what the link count of `b` will be after you add a hard link to it.

**Trace:** Coverage IDs C-Step02-277 to C-Step02-292. A soft link is a small file that holds another name (`Dee -> d`). A hard link is a second name for the same file; the number after the permissions counts the names. `cd Dee` enters the directory through the link, and `pwd` still shows the path you typed.

*Container Bash:*

```sh
ls -l
```

*Output:*

```text
total 4
-rw-r--r-- 1 learner learner    0 Dec  2 14:19 a
-rw-r--r-- 1 learner learner    0 Dec  2 14:19 b
-rw-r--r-- 1 learner learner    0 Dec  2 14:19 c
drwxr-xr-x 2 learner learner 4096 Dec  2 14:19 d
```

*Container Bash:*

```sh
cd d
pwd
```

*Output:*

```text
/home/learner/sandbox/links-demo/d
```

*Container Bash:*

```sh
cd ..
ln -s a MyThesis.doc
ln -s d Dee
ls -l
```

*Output:*

```text
total 4
-rw-r--r-- 1 learner learner    0 Dec  2 14:19 a
-rw-r--r-- 1 learner learner    0 Dec  2 14:19 b
-rw-r--r-- 1 learner learner    0 Dec  2 14:19 c
drwxr-xr-x 2 learner learner 4096 Dec  2 14:19 d
lrwxrwxrwx 1 learner learner    1 Dec  2 14:19 Dee -> d
lrwxrwxrwx 1 learner learner    1 Dec  2 14:19 MyThesis.doc -> a
```

*Container Bash:*

```sh
cd Dee
pwd
```

*Output:*

```text
/home/learner/sandbox/links-demo/Dee
```

*Container Bash:*

```sh
cd ..
ln b B
cd d
ln ../b .
ls -l
```

*Output:*

```text
total 0
-rw-r--r-- 3 learner learner 0 Dec  2 14:19 b
-rw-r--r-- 1 learner learner 0 Dec  2 14:19 e
```

**Vary:** The Try it in the practice `Foo` (C-Step02-293 to C-Step02-302). `stat -c %i` prints the inode number, the file's identity. Hard links share one inode; a soft link has its own.

*Container Bash:*

```sh
cd ~/practice/Foo
ln -s a MyThesis.doc
ln -s d Dee
ln b B
ln b d/b
ls -l
```

*Output:*

```text
total 4
-rw-r--r-- 1 learner learner    0 Dec  2 14:19 a
-rw-r--r-- 3 learner learner    0 Dec  2 14:19 b
-rw-r--r-- 3 learner learner    0 Dec  2 14:19 B
-rw-r--r-- 1 learner learner    0 Dec  2 14:19 c
drwxr-xr-x 2 learner learner 4096 Dec  2 14:19 d
lrwxrwxrwx 1 learner learner    1 Dec  2 14:19 Dee -> d
lrwxrwxrwx 1 learner learner    1 Dec  2 14:19 MyThesis.doc -> a
```

*Container Bash:*

```sh
stat -c %i b B MyThesis.doc
```

*Output:*

```text
1905858
1905858
1903691
```

*Container Bash:*

```sh
ls -li
```

*Output:*

```text
total 4
1905743 -rw-r--r-- 1 learner learner    0 Dec  2 14:19 a
1905858 -rw-r--r-- 3 learner learner    0 Dec  2 14:19 b
1905858 -rw-r--r-- 3 learner learner    0 Dec  2 14:19 B
1905859 -rw-r--r-- 1 learner learner    0 Dec  2 14:19 c
1905741 drwxr-xr-x 2 learner learner 4096 Dec  2 14:19 d
1891283 lrwxrwxrwx 1 learner learner    1 Dec  2 14:19 Dee -> d
1903691 lrwxrwxrwx 1 learner learner    1 Dec  2 14:19 MyThesis.doc -> a
```

**Expect:** The soft links show as `lrwxrwxrwx ... Dee -> d`. After `ln b B` and `ln ../b .` the link count of `b` is 3. In the Try it, `b` and `B` print the same inode number (the numbers differ on your machine) and `MyThesis.doc` another one.

**Diagnose:** If `ln` says `File exists`, the link name is already used. If `ln -s a MyThesis.doc` makes a link that shows in red or `cat` fails, the target `a` is missing; see the next unit.

**Reset:** `lab prepare files links`; `lab reset` restores `~/practice`.

**Check:** Question: how can you prove that `b` and `B` are the same file? Answer: `stat -c %i b B` prints the same inode number twice. Evidence: your two inode numbers.

**Covers:** C-Step02-277..C-Step02-302

## Unit U-Step02-broken: When a Link Breaks {#u-step02-broken}

**Book:** *Ten Steps to Linux Survival*, [I Said "Go Away!", Dammit!](../../Step02.md#i-said-go-away-dammit)

**Objective:** Delete the target of a soft link and see it break, and delete one name of a hard link and see the file survive.

**Lab:** Directory: `~/practice/Foo`. The first four commands rebuild the links of the previous unit.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files links
cd ~/practice/Foo
```

**Predict:** `MyThesis.doc` points at `a`. Write down what `cat MyThesis.doc` will do after `rm a`. For the hard links, write down whether `cat B` still works after `rm b`.

**Trace:** Coverage IDs C-Step02-318 to C-Step02-327. The first four commands make the links (C-Step02-295 to C-Step02-298), then the file `b` gets some text. Removing the names one by one: the data stays as long as one name is left.

*Container Bash:*

```sh
ln -s a MyThesis.doc
ln -s d Dee
ln b B
ln b d/b
echo "This is b." > b
cat B
```

*Output:*

```text
This is b.
```

*Container Bash:*

```sh
cat d/b
```

*Output:*

```text
This is b.
```

*Container Bash:*

```sh
rm b
cat b
```

*Output:*

```text
cat: b: No such file or directory
```

*Container Bash:*

```sh
cat B
```

*Output:*

```text
This is b.
```

*Container Bash:*

```sh
rm B
cat d/b
```

*Output:*

```text
This is b.
```

*Container Bash:*

```sh
rm d/b
```

**Vary:** Delete the target of the soft link (C-Step02-328 to C-Step02-332).

*Container Bash:*

```sh
rm a
ls
```

*Output:*

```text
c  d  Dee  MyThesis.doc
```

*Container Bash:*

```sh
cat MyThesis.doc
```

*Output:*

```text
cat: MyThesis.doc: No such file or directory
```

*Container Bash:*

```sh
ls -l
```

*Output:*

```text
total 4
-rw-r--r-- 1 learner learner    0 Dec  2 14:18 c
drwxr-xr-x 2 learner learner 4096 Dec  2 14:18 d
lrwxrwxrwx 1 learner learner    1 Dec  2 14:18 Dee -> d
lrwxrwxrwx 1 learner learner    1 Dec  2 14:18 MyThesis.doc -> a
```

**Expect:** After `rm b`, `cat b` says `cat: b: No such file or directory`, while `cat B` and `cat d/b` still print `This is b.`. After `rm a`, `MyThesis.doc` is still listed (`MyThesis.doc -> a`) but `cat MyThesis.doc` says `No such file or directory`: a broken soft link.

**Diagnose:** If `cat B` fails right after `rm b`, you made `B` as a soft link (`ln -s`) instead of a hard link (`ln`). If `ls -l` shows no `->`, you did not make the soft links.

**Reset:** Restore the practice directory with the book's script (C-Step02-333):

*Container Bash:*

```sh
cd /book
bash exercises/linux/workspace.sh restore
```

*Output:*

```text
Practice root ready: /home/learner/practice
```

**Check:** Question: why does `cat B` still work after `rm b`? Answer: `b`, `B` and `d/b` were three names for one file; removing one name leaves the others. Evidence: the three outputs in your log.

**Covers:** C-Step02-303..C-Step02-333

## Unit U-Step02-disk: Disk Space {#u-step02-disk}

**Book:** *Ten Steps to Linux Survival*, [mount It? I Don't Even Know It's Name!](../../Step02.md#mount-it-i-dont-even-know-its-name)

**Objective:** Read `df` (how full each file system is), `du` (how much space a directory uses) and the human-readable forms, and see a second file system in the lab.

**Lab:** Directory: `/tmp`, then `~/practice`. The lab has a small second file system at `/mnt/files-disk`.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files disk
cd /tmp
```

**Predict:** Write down which one of `df` and `du` reports a file system and which reports a directory.

**Trace:** Coverage IDs C-Step02-334, C-Step02-335 and C-Step02-337 to C-Step02-343. The sizes are in 1K blocks and are different on your machine; the lesson made the folders in `/tmp`.

*Container Bash:*

```sh
du
```

*Output:*

```text
12      ./dutest/plain
4       ./dutest/.hidden
4       ./dutest/VS Crashes
24      ./dutest
4       ./tmux-1000
36      .
```

*Container Bash:*

```sh
cd ~/practice
df
```

*Output:*

```text
Filesystem      1K-blocks      Used Available Use% Mounted on
overlay        1055762868 171840072 830219324  18% /
tmpfs               65536         0     65536   0% /dev
shm                 65536         0     65536   0% /dev/shm
/dev/sdd       1055762868 171840072 830219324  18% /usr/sbin/docker-init
tmpfs                8192         0      8192   0% /mnt/files-disk
tmpfs                   4         0         4   0% /proc/acpi
```

*Container Bash:*

```sh
df .
```

*Output:*

```text
Filesystem      1K-blocks      Used Available Use% Mounted on
overlay        1055762868 171840088 830219308  18% /
```

*Container Bash:*

```sh
du
```

*Output:*

```text
4       ./Foo/d
8       ./Foo
16      ./Invoices
32      .
```

*Container Bash:*

```sh
du -s .
```

*Output:*

```text
32      .
```

**Vary:** Human-readable sizes (C-Step02-344), and a hard link across file systems (C-Step02-334). `/mnt/files-disk` is a different file system, so a hard link cannot reach it.

*Container Bash:*

```sh
df -h; du -h
```

*Output:*

```text
Filesystem      Size  Used Avail Use% Mounted on
overlay        1007G  164G  792G  18% /
tmpfs            64M     0   64M   0% /dev
shm              64M     0   64M   0% /dev/shm
/dev/sdd       1007G  164G  792G  18% /usr/sbin/docker-init
tmpfs           8.0M     0  8.0M   0% /mnt/files-disk
tmpfs           4.0K     0  4.0K   0% /proc/acpi
4.0K    ./Foo/d
8.0K    ./Foo
16K     ./Invoices
32K     .
```

*Container Bash:*

```sh
ln ~/practice/Foo/a /mnt/files-disk/a-link
```

*Output:*

```text
ln: failed to create hard link '/mnt/files-disk/a-link' => '/home/learner/practice/Foo/a': Invalid cross-device link
```

**Expect:** `du` prints a size, a tab and a directory name, ending with `.`. `df` has the header `Filesystem 1K-blocks Used Available Use% Mounted on`; the second file system shows `/mnt/files-disk`. The `ln` fails with `Invalid cross-device link`.

**Diagnose:** If `du` prints many lines, you are in a big directory: use `du -s .` for one total. The device names in your `df` differ from the sample.

**Reset:** `lab reset`. The `/tmp` folders are rebuilt by `lab prepare files disk`.

**Check:** Question: what does `du -s .` give that `du` does not? Answer: one total line for the directory instead of one line per subdirectory. Evidence: your `du -s .` line.

**Covers:** C-Step02-334..C-Step02-345

## Unit U-Step02-softpaths: Links That Point Up {#u-step02-softpaths}

**Book:** *Ten Steps to Linux Survival*, [I'm Seeing Double](../../Step02.md#im-seeing-double)

**Objective:** Make soft links to `.` and `..` and see that one directory can be reached by many paths.

**Lab:** Directory: `~/practice/Foo`. The commands start with `rm -rf *`, which empties `Foo`. Do this only in the lab.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files softpaths
cd ~/practice
```

**Predict:** `d/f` will point to `.` (the directory `d`), and `d/g` to `..` (the directory above `d`). Write down what `ls d/g` will list.

**Trace:** Coverage IDs C-Step02-359 to C-Step02-367. Build the tree `a b c d/e` again, then the two links.

*Container Bash:*

```sh
cd Foo
rm -rf *
mkdir d
touch a b c d/e
ln -s . d/f
ls d/f
```

*Output:*

```text
e  f
```

*Container Bash:*

```sh
ln -s .. d/g
ls d/g
```

*Output:*

```text
a  b  c  d
```

**Vary:** List both links together (C-Step02-368) and then follow a loop (C-Step02-369). Because `d/g` is the parent of `d`, `d/g/d/g` is the same place.

*Container Bash:*

```sh
ls d/f; ls d/g
```

*Output:*

```text
e  f  g
a  b  c  d
```

*Container Bash:*

```sh
ls d/g/d/g
```

*Output:*

```text
a  b  c  d
```

**Expect:** `ls d/f` first shows `e  f` and, once `g` exists, `e  f  g`; `ls d/g` shows `a  b  c  d`. The loop `ls d/g/d/g` lists the same four names again.

**Diagnose:** If `ls d/g` shows an error, you may have typed `ln -s ..` in the wrong directory; the link must be created as `d/g` from `Foo`.

**Reset:** Restore the practice directory with the book's script (C-Step02-370):

*Container Bash:*

```sh
cd /book
bash exercises/linux/workspace.sh restore
```

*Output:*

```text
Practice root ready: /home/learner/practice
```

**Check:** Question: why does `ls d/f` show `g` after you made it? Answer: `d/f` is `d` itself, and `g` was added to `d`. Evidence: your two listings of `d/f`.

**Covers:** C-Step02-346..C-Step02-370

## Unit U-Step02-diff: Find the Differences {#u-step02-diff}

**Book:** *Ten Steps to Linux Survival*, [What's the diff?](../../Step02.md#whats-the-diff)

**Objective:** Compare two files with `diff`, read a hunk such as `1c1` and `7d6`, and use the exit status (0 same, 1 different).

**Lab:** Directory: `~/sandbox/diff`, then `~/practice/scratch`.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell files
```

*Container Bash:*

```sh
lab prepare files diff
cd ~/sandbox/diff
```

**Predict:** Write down which line of `orig.conf` you expect `diff` to report as changed and which as missing in `new.conf`.

**Trace:** Coverage IDs C-Step02-371 and C-Step02-375 to C-Step02-382. First a real file pair: the lesson made `Step02.bak` (this chapter without one paragraph) and `Step02.md`. The lines marked `>` are added in the second file (the lines are cut here with `...`). Then the two small config files.

*Container Bash:*

```sh
diff Step02.bak Step02.md
```

*Output:*

```text
1681a1682,1685
> Most people think of [`diff`](ht ...
> useful, but that is short-sighte ...
> files. For example, I backed up ...
> then typed this introduction to ...
```

*Container Bash:*

```sh
cd ~/practice/scratch
printf 'FOO=1\n\nSOME=THINGS\nSTAY=THE\nSAME=ALWAYS\n\nBAR=Xyzzy\n' > orig.conf
printf 'FOO=2\n\nSOME=THINGS\nSTAY=THE\nSAME=ALWAYS\n\n' > new.conf
cat orig.conf
```

*Output:*

```text
FOO=1

SOME=THINGS
STAY=THE
SAME=ALWAYS

BAR=Xyzzy
```

*Container Bash:*

```sh
cat new.conf
```

*Output:*

```text
FOO=2

SOME=THINGS
STAY=THE
SAME=ALWAYS
```

*Container Bash:*

```sh
diff orig.conf new.conf
```

*Output:*

```text
1c1
< FOO=1
---
> FOO=2
7d6
< BAR=Xyzzy
```

*Container Bash:*

```sh
echo $?
```

*Output:*

```text
1
```

**Vary:** Compare a file with itself and read the exit status (C-Step02-383 to C-Step02-386). `echo $?` prints the status of the last command.

*Container Bash:*

```sh
diff orig.conf orig.conf
echo $?
```

*Output:*

```text
0
```

*Container Bash:*

```sh
diff orig.conf new.conf; echo $?
```

*Output:*

```text
1c1
< FOO=1
---
> FOO=2
7d6
< BAR=Xyzzy
1
```

**Expect:** `diff orig.conf new.conf` prints `1c1`, `< FOO=1`, `---`, `> FOO=2`, then `7d6` and `< BAR=Xyzzy`: line 1 changed, and line 7 of the first file is missing from the second. The status is 1. Comparing a file with itself prints nothing and the status is 0.

**Diagnose:** If `diff` prints nothing for two files that should differ, check that you wrote both files (`cat orig.conf new.conf`). The line numbers in the sandbox example differ from the book's, because the lab's backup file is made from this book.

**Reset:** `lab prepare files diff`; `lab reset` restores `~/practice`.

**Check:** Question: what do `1c1` and `7d6` mean? Answer: line 1 of the first file changed into line 1 of the second; line 7 of the first was deleted (it would be line 6 after it). Evidence: your own `diff` output and the status with `echo $?`.

**Covers:** C-Step02-371..C-Step02-386
