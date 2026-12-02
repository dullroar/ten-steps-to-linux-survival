# Ten Steps to Linux Survival Study Guide: Getting Started

This is the first part of *Ten Steps to Linux Survival Study Guide*. It goes with the book *Ten Steps to Linux Survival* and with *Ten Steps to Linux Survival Curriculum*, which gives the route through all units: [the curriculum](../curriculum.md). This part covers the introduction, "Some History" and "Come Out of Your Shell".

## How to use this guide

Every unit follows the same five moves: **predict**, **run**, **observe**, **explain**, **log**. Before you run a command, write down what you expect. Run it. Compare what you saw with what you wrote. If they differ, find out why before you go on. Then write one line in your learning log.

A learning log entry has three parts. Keep it in any text file on your own computer.

```text
Prediction: what I expected to see
Observed:   what I really saw
Why:        one sentence that explains the difference, or "same"
```

**Two places to type.** Each block has a label that tells you where to type it.

- *Host shell:* is the terminal of your own computer, in the book directory. You use it only to build and start the practice lab.
- *Container Bash:* is the Bash prompt inside the practice lab. It looks like `learner@lab:~/practice$`. Everything you do there happens in a disposable container. Nothing touches your computer, and `exit` removes it all.
- *Output:* is what you should see. Some parts differ on your machine (process numbers, times, sizes, dates, kernel versions). The text of a unit says which parts.

Lines that print nothing are normal in Linux: no output means success.

**Starting the lab.** The first unit walks you through it. In short, on the host:

*Host shell:*

```sh
bash exercises/linux/env/docker.sh build
bash exercises/linux/env/docker.sh shell start
```

Inside the lab, `lab prepare start LESSON` makes the files that a unit needs and `lab reset` gives you a fresh `~/practice`.

## Unit U-Step-1: Start the Lab and Make Your Practice Directory {#u-step-1}

**Book:** *Ten Steps to Linux Survival*, [Introduction](../../Step-1.md#introduction)

**Objective:** Build and start the practice lab from the host, run your first commands inside it, fetch the book's practice repository and create the `~/practice` directory with `Foo` and `Invoices` in it.

**Lab:** Directory: `~` (your home directory in the container), then `~/practice`.

The first two commands are typed on the host, in the book directory. The build is needed once (the first build downloads packages, so it needs the network; later builds are quick). The second command opens a new container with a terminal.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh build
bash exercises/linux/env/docker.sh shell start
```

The word `start` also starts a second container named `remotehost` that later units use for `ssh`. When the prompt changes to `learner@lab:~/practice$` you are inside the container. From now on type in *Container Bash*.

*Container Bash:*

```sh
lab prepare start clean
```

**Predict:** Write down (1) which user name `whoami` will print, (2) whether `uname -rv` prints the same kernel text that the book's Colophon shows, and (3) which two names `ls` will show in the new practice directory.

**Trace:** Coverage IDs C-Step-1-005, C-Step-1-006, C-Step-1-007 and C-Colophon-001 (the Colophon's one runnable line, `uname -rv`; see [Colophon](../../Colophon.md#colophon)). This is a real run in the lab. The kernel text on your machine will differ, because the container borrows the kernel of the host computer.

*Container Bash:*

```sh
whoami
```

*Output:*

```text
learner
```

*Container Bash:*

```sh
uname -rv
```

*Output:*

```text
6.6.87.2-microsoft-standard-WSL2 #1 SMP PREEMPT_DYNAMIC Thu Jun  5 18:30:46 UTC 2025
```

`uname -rv` prints the kernel release, then the kernel build text. The book's four Colophon strings are old recorded output, so yours will not match them.

Now fetch the practice repository (a local copy, so no network is needed), create the practice directory and go into it.

*Container Bash:*

```sh
cd ~
git clone /opt/lab/start/ten-steps-to-linux-survival.git && cd ten-steps-to-linux-survival
```

*Output:*

```text
Cloning into 'ten-steps-to-linux-survival'...
done.
```

*Container Bash:*

```sh
bash exercises/linux/workspace.sh start
```

*Output:*

```text
Practice root ready: /home/learner/practice
```

*Container Bash:*

```sh
cd "$(bash exercises/linux/workspace.sh path)"
pwd
```

*Output:*

```text
/home/learner/practice
```

*Container Bash:*

```sh
ls
```

*Output:*

```text
Foo
Invoices
```

`workspace.sh start` printed one line and made `~/practice`. `cd "$(bash exercises/linux/workspace.sh path)"` asks the script where the practice directory is and goes there. It prints nothing.

Then run the book's own self-test for this chapter (C-Step-1-013) from the repository directory. It runs two small checks, prints one line for each, then a summary.

*Container Bash:*

```sh
cd ~/ten-steps-to-linux-survival
python3 exercises/linux/verify.py intro
```

*Output:*

```text
ok   intro/ps
ok   intro/ssh
1 of 1 groups passed
```

**Vary:** Run the start script a second time. It is safe to repeat: it does not change anything that is already there.

*Container Bash:*

```sh
bash exercises/linux/workspace.sh start
```

*Output:*

```text
Practice root ready: /home/learner/practice
```

**Expect:** The second `start` prints the same `Practice root ready:` line. The self-test printed `ok   intro/ps`, `ok   intro/ssh` and `1 of 1 groups passed`.

**Diagnose:** If `git clone` says the target path already exists, you ran it before in this container: `cd ten-steps-to-linux-survival` instead. If `bash: exercises/linux/workspace.sh: No such file or directory` appears, you are not in the cloned directory: type `cd ~/ten-steps-to-linux-survival` first. If the prompt is your own computer's prompt and not `learner@lab`, you are on the host: run the second host command above.

**Reset:** Type `lab reset` in the container for a fresh `~/practice`. To throw everything away, type `exit` (the container is removed) and run `bash exercises/linux/env/docker.sh shell start` on the host again.

**Check:** Question: why does `ls` show only `Foo` and `Invoices` and not the clone `ten-steps-to-linux-survival`? Answer: the clone is in your home directory (`~`), and `ls` lists only the directory you are in, which is `~/practice`. Evidence: a learning log line with your prediction about `uname -rv` and the first and last words you actually saw.

**Covers:** C-Step-1-005..C-Step-1-007, C-Step-1-013, C-Colophon-001

## Unit U-Step-1-conventions: Options, Pipes and the Process List {#u-step-1-conventions}

**Book:** *Ten Steps to Linux Survival*, [Conventions](../../Step-1.md#conventions)

**Objective:** Read a command with a long option, show your running processes as a tree, save the list in a file and search it with `grep`.

**Lab:** Directory: `~/practice`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare start clean
cd ~/practice
```

**Predict:** Before you run `ps -AH`, write down which program you expect at the top of the tree (the one that started everything) and whether `bash` will be indented below it. Also predict how `ps -A` (no `H`) will differ.

**Trace:** Coverage IDs C-Step-1-003, C-Step-1-004, C-Step-1-008, C-Step-1-009 and C-Step-1-011. First the long option `--recursive` (C-Step-1-003). The glob `*.txt` matches one file, so `ls` prints just its name and no folder heading:

*Container Bash:*

```sh
echo hi > a.txt
ls --recursive *.txt
```

*Output:*

```text
a.txt
```

Now the process tree (C-Step-1-004). The option `-A` means all processes and `-H` shows parents and children by indenting the children. The numbers (PID) and the process names below are a real sample from the lab (each command was run at a different moment, so the numbers do not match between samples); your numbers will differ, and the lines marked `...` were left out here.

*Container Bash:*

```sh
ps -AH
```

*Output:*

```text
    PID TTY          TIME CMD
      1 ?        00:00:00 docker-init
      7 ?        00:00:00   entry.sh
...
     32 ?        00:00:00   tmux: server
     33 pts/0    00:00:00     bash
     71 pts/0    00:00:00       ps
```

Save it in a file, search the file, and look at its first line (C-Step-1-008, C-Step-1-009, C-Step-1-011):

*Container Bash:*

```sh
ps -AH > tree.txt
grep bash tree.txt
```

*Output:*

```text
     27 ?        00:00:00       bash
     33 pts/0    00:00:00     bash
```

*Container Bash:*

```sh
head -1 tree.txt
```

*Output:*

```text
    PID TTY          TIME CMD
```

The first command printed nothing; the redirection `>` sent the list into `tree.txt`. The `grep` lines are the rows that contain the word `bash`.

**Vary:** Save the same list without the tree view (C-Step-1-010) and compare.

*Container Bash:*

```sh
ps -A > flat.txt; cat flat.txt
```

*Output:*

```text
    PID TTY          TIME CMD
      1 ?        00:00:00 docker-init
      7 ?        00:00:00 entry.sh
...
     32 ?        00:00:00 tmux: server
     33 pts/0    00:00:00 bash
     87 pts/0    00:00:00 ps
...
```

**Expect:** The header `PID TTY TIME CMD` is the same, but no row is indented. The flat list has no nesting, so you cannot tell which process started which.

**Diagnose:** If `ps -AH` shows only a few rows or only `ps` and `bash`, your container is smaller than this sample; that is fine, look for the indentation of `ps` below `bash`. If `grep bash tree.txt` prints nothing, run `ps -AH > tree.txt` again at the Bash prompt of the lab: the shell you type in is one of the `bash` rows.

**Reset:** Remove the files you made and restore the practice directory with the printed script (C-Step-1-012). It runs from the book directory, which is `/book` in the lab.

*Container Bash:*

```sh
cd /book
bash exercises/linux/workspace.sh reset
```

*Output:*

```text
Practice root ready: /home/learner/practice
```

**Check:** Question: what does `head -1 tree.txt` print? Answer: `    PID TTY          TIME CMD`, the column header. Evidence: paste your first `bash` line from `grep bash tree.txt` in your learning log and say what its indentation means.

**Covers:** C-Step-1-003..C-Step-1-004, C-Step-1-008..C-Step-1-012

## Unit U-Step-1-ssh: Log In to Another Machine {#u-step-1-ssh}

**Book:** *Ten Steps to Linux Survival*, [How to Get There from Here](../../Step-1.md#how-to-get-there-from-here)

**Objective:** Use `ssh` to log in to the lab's second machine, `remotehost`, answer the host-key question, see the prompt change, and see what `ssh` does with a bad user name.

**Lab:** Directory: `~/practice`. The helper machine `remotehost` is started for you by the host command below. It is another disposable container on a private network. You cannot reach anything outside the lab from it.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare network ssh-keys
```

That lesson (it comes from the network lab, but works from any group) gives you the lab's login key for both accounts on `remotehost` and an empty record of known machines, so the first `ssh remotehost` asks you the host-key question.

**Predict:** Write down (1) what `ssh` will ask you the first time, (2) what the prompt will look like on the other machine and (3) which user name `whoami` will print there.

**Trace:** Coverage IDs C-Step-1-014 and C-Step-1-015. Type `yes` at the question, and at the new prompt type `hostname`, `whoami` and `exit`. The fingerprint and the address will differ on your machine, because `remotehost` makes a new host key each time it starts.

*Container Bash:*

```sh
ssh remotehost
```

*Output:*

```text
The authenticity of host 'remotehost (172.18.0.2)' can't be established.
ED25519 key fingerprint is SHA256:T7pRRe8guMBkDowyP8D2HJTujsC1P7HmTPLgD2HOaEk.
This host key is known by the following other names/addresses:
    ~/.ssh/known_hosts:1: remoteserver
    ~/.ssh/known_hosts:2: mysite.com
Are you sure you want to continue connecting (yes/no/[fingerprint])? yes
Warning: Permanently added 'remotehost' (ED25519) to the list of known hosts.
learner@remotehost:~$ hostname
remotehost
learner@remotehost:~$ whoami
learner
learner@remotehost:~$ exit
logout
Connection to remotehost closed.
```

The prompt changed to `learner@remotehost:~$`: you were on the other machine. `exit` brought you back (`logout`, then `Connection to remotehost closed.`). The second login used the user name `myuser` in front of the `@`, so you became that user there (C-Step-1-015). No question this time, because the machine is now a known host.

*Container Bash:*

```sh
ssh myuser@remotehost
```

*Output:*

```text
myuser@remotehost:~$ whoami
myuser
myuser@remotehost:~$ hostname
remotehost
myuser@remotehost:~$ exit
logout
Connection to remotehost closed.
```

**Vary:** Three variations.

*One.* The book also prints `ssh myuser%mypassword@remotehost` (C-Step-1-016). That is Samba syntax, not `ssh` syntax. See what `ssh` does with it. Type any wrong text at each password prompt (typing is hidden), three times.

*Container Bash:*

```sh
ssh myuser%mypassword@remotehost
```

*Output:*

```text
myuser%mypassword@remotehost's password:
Permission denied, please try again.
myuser%mypassword@remotehost's password:
Permission denied, please try again.
myuser%mypassword@remotehost's password:
myuser%mypassword@remotehost: Permission denied (publickey,password).
```

*Container Bash:*

```sh
echo status=$?
```

*Output:*

```text
status=255
```

*Two.* Read the settings `ssh` would use, without opening a connection (C-Step-1-017 and C-Step-1-018). `ssh -G` only prints the configuration, so these two lines need no `remotehost` at all:

*Container Bash:*

```sh
ssh -G remotehost | grep '^hostname'
```

*Output:*

```text
hostname remotehost
```

*Container Bash:*

```sh
ssh -G myuser@remotehost | grep '^user'
```

*Output:*

```text
user myuser
userknownhostsfile /home/learner/.ssh/known_hosts /home/learner/.ssh/known_hosts2
```

The second command also prints a `userknownhostsfile` line, because the pattern `^user` matches it too.

*Three.* Log in with a password and no key (C-Step-1-019). Prepare that state, run `ssh`, answer `yes` at the question, type `mypassword` at the password prompt (hidden), then `hostname`, `whoami` and `exit`:

*Container Bash:*

```sh
lab prepare network ssh-first-connection
```

*Container Bash:*

```sh
ssh myuser@remotehost
```

*Output:*

```text
The authenticity of host 'remotehost (172.18.0.2)' can't be established.
ED25519 key fingerprint is SHA256:Nq/0rQJPSOn+lYoT0A1XNM1mEA4BDA2jACp8dcvTBtA.
This key is not known by any other names.
Are you sure you want to continue connecting (yes/no/[fingerprint])? yes
Warning: Permanently added 'remotehost' (ED25519) to the list of known hosts.
myuser@remotehost's password:
myuser@remotehost:~$ hostname
remotehost
myuser@remotehost:~$ whoami
myuser
myuser@remotehost:~$ exit
logout
Connection to remotehost closed.
```

**Expect:** (One) `ssh` took the whole text `myuser%mypassword` as the user name, found no such account, asked three times for a password and ended with `Permission denied (publickey,password).` The exit status is 255. (Two) `hostname remotehost` and `user myuser`. (Three) The host-key question, then `Warning: Permanently added ...`, then the password prompt, then the prompt `myuser@remotehost:~$`.

**Diagnose:** If you are not asked the host-key question, you already accepted the key: run `lab prepare network ssh-keys` again to forget it. If `ssh: Could not resolve hostname remotehost`, you started the container with `docker.sh shell` and no group: leave and start it with `docker.sh shell start`. If you are stuck at a `remotehost` prompt, type `exit`.

**Reset:** Type `exit` until you see `learner@lab`. Then `lab prepare network ssh-keys` brings back the first state, or `lab prepare network forget-hosts` deletes only the record of known machines.

**Check:** Question: after `ssh myuser@remotehost` which command proves that you are on another machine? Answer: `hostname` prints `remotehost` (the lab machine's name is `lab`), and `whoami` prints `myuser`. Evidence: a log line with the two names you saw and your fingerprint's first eight characters.

**Covers:** C-Step-1-014..C-Step-1-019

## Unit U-Step00: Which Processes Have a Terminal? {#u-step00}

**Book:** *Ten Steps to Linux Survival*, [Why Does This Matter?](../../Step00.md#why-does-this-matter)

**Objective:** Explain why `ps -a` lists so little in a terminal window, and list every process with `ps -A`.

**Lab:** Directory: `~/practice`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare start clean
cd ~/practice
```

**Predict:** `ps -a` means "all processes that have a terminal, except the shell you type in". Write down how many rows you expect under the header, and whether you expect to see `bash`.

**Trace:** Coverage IDs C-Step00-003 and C-Step00-004. The process number below is a sample; yours will differ.

*Container Bash:*

```sh
ps -a
```

*Output:*

```text
    PID TTY          TIME CMD
     64 pts/0    00:00:00 ps
```

*Container Bash:*

```sh
ps -a | head -1
```

*Output:*

```text
    PID TTY          TIME CMD
```

Only `ps` itself is listed. The `bash` you type into is the session leader of its terminal, and `ps -a` leaves session leaders out. When the output goes into a pipe (`| head -1`) there is no terminal at all, so the header may be the only line.

**Vary:** List every process, then keep only the `bash` rows (C-Step00-005).

*Container Bash:*

```sh
ps -A | grep bash
```

*Output:*

```text
     27 ?        00:00:00 bash
     33 pts/0    00:00:00 bash
```

**Expect:** At least one row whose last column is `bash`. The `?` in the TTY column means "no terminal". The row with `pts/0` is your own shell. The numbers differ on your machine.

**Diagnose:** If `ps -a` lists more rows than `ps`, other processes in your container have a terminal too (for example a second window): that is fine. If `grep` prints nothing, check that you typed `-A` (capital A).

**Reset:** Nothing was changed. To start over, type `lab reset`.

**Check:** Question: why is the shell you type in missing from `ps -a`? Answer: it is the session leader, and `ps -a` shows only processes that have a terminal and are not session leaders. Evidence: one log line with the number of rows that `ps -a` printed and the number that `ps -A` printed.

**Covers:** C-Step00-003..C-Step00-005

## Unit U-Step01: Built-In Commands and `type` {#u-step01}

**Book:** *Ten Steps to Linux Survival*, [bash Built-Ins](../../Step01.md#bash-built-ins)

**Objective:** Tell a built-in command (part of Bash) from a program (a file on disk) with `help` and `type`.

**Lab:** Directory: `~/practice`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare start clean
cd ~/practice
```

**Predict:** Write down whether you think `cd` and `ls` are each a built-in or a program. Then check.

**Trace:** Coverage IDs C-Step01-001 to C-Step01-004. `help` lists the built-ins (the list is long; only the first lines are shown here, and `...` marks the rest). The Bash version in the lab is 5.2; the book printed an older one.

*Container Bash:*

```sh
help
```

*Output:*

```text
GNU bash, version 5.2.21(1)-release (x86_64-pc-linux-gnu)
These shell commands are defined internally.  Type `help' to see this list.
Type `help name' to find out more about the function `name'.
Use `info bash' to find out more about the shell in general.
Use `man -k' or `info' to find out more about commands not in this list.

A star (*) next to a name means that the command is disabled.

...
```

Save the list in a file and find the `cd` line. The line has two columns, so it also holds another built-in's name. Its end is cut here with `...`.

*Container Bash:*

```sh
help > help.txt
grep ' cd ' help.txt
```

*Output:*

```text
 cd [-L|[-P [-e]] [-@]] [dir] ...
```

Now ask which kind each command is:

*Container Bash:*

```sh
type cd; type ls
```

*Output:*

```text
cd is a shell builtin
ls is /usr/bin/ls
```

**Vary:** Ask about `echo` (C-Step01-005). There is also a program `/usr/bin/echo`, but Bash finds its own built-in first.

*Container Bash:*

```sh
type echo
```

*Output:*

```text
echo is a shell builtin
```

**Expect:** `echo is a shell builtin`.

**Diagnose:** If `type ls` says `ls is aliased to ...` you are in a different shell than the lab's (a desktop terminal has an alias). Inside the lab it prints `ls is /usr/bin/ls`. If `help` scrolls away, use `help | less` and press `q` to leave.

**Reset:** `rm -f ~/practice/help.txt`, or `lab prepare start clean`.

**Check:** Question: what does `type cd` print and what does that tell you? Answer: `cd is a shell builtin`: `cd` is code inside Bash, which is why it can change the directory of your own shell. Evidence: log line with the two `type` results.

**Covers:** C-Step01-001..C-Step01-005

## Unit U-Step01-shebang: The First Line of a Script {#u-step01-shebang}

**Book:** *Ten Steps to Linux Survival*, [bash Built-Ins](../../Step01.md#bash-built-ins)

**Objective:** Write a two-line script, make it executable, run it, and see how its first line (`#!`, the shebang) picks the program that runs it.

**Lab:** Directory: `~/practice`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare start clean
cd ~/practice
```

**Predict:** The script `hello.sh` will start with `#!/bin/bash`. Write down what it prints. Then predict what happens if the first line names a program that does not exist.

**Trace:** Coverage IDs C-Step01-006, C-Step01-007, C-Step01-009 and C-Step01-010. `printf` writes the two lines, `chmod u+x` lets you (the owner, `u`) execute the file, and `./hello.sh` runs it from the current directory.

*Container Bash:*

```sh
printf '%s\n' '#!/bin/bash' 'echo Hello, World!' > hello.sh; chmod u+x hello.sh; ./hello.sh
```

*Output:*

```text
Hello, World!
```

*Container Bash:*

```sh
head -n 1 hello.sh
```

*Output:*

```text
#!/bin/bash
```

The same script with the first line changed to `dash`, another shell that Ubuntu ships (C-Step01-007):

*Container Bash:*

```sh
printf '%s\n' '#!/bin/dash' 'echo Hello, World!' > hello.sh; chmod u+x hello.sh; ./hello.sh
```

*Output:*

```text
Hello, World!
```

**Vary:** Now name a program that does not exist (C-Step01-011, C-Step01-012, C-Step01-008 and C-Step01-013). The second command makes it executable.

*Container Bash:*

```sh
printf '%s\n' '#!/nonexistent/dash' 'echo Hello, World!' > hello.sh
chmod u+x hello.sh
./hello.sh
```

*Output:*

```text
bash: ./hello.sh: cannot execute: required file not found
```

*Container Bash:*

```sh
echo status=$?
```

*Output:*

```text
status=127
```

**Expect:** The file exists and is executable, but the shell cannot find the interpreter named on its first line. Bash 5.2 says `cannot execute: required file not found` and the status is 127. The book printed the older wording `bad interpreter: No such file or directory`; both mean the same. Repair it by writing the `#!/bin/bash` line again (C-Step01-014):

*Container Bash:*

```sh
printf '%s\n' '#!/bin/bash' 'echo Hello, World!' > hello.sh; ./hello.sh
```

*Output:*

```text
Hello, World!
```

**Diagnose:** If you see `Permission denied`, you forgot `chmod u+x hello.sh`. If you see `No such file or directory` for `./hello.sh`, you are in the wrong directory: `cd ~/practice`.

**Reset:** `lab prepare start clean` deletes `hello.sh` and the other files of this chapter's exercises.

**Check:** Question: the file `hello.sh` exists and is executable, so why did `./hello.sh` fail? Answer: its first line names the interpreter `/nonexistent/dash`, which does not exist, so the system could not start it (status 127). Evidence: log line with the exact error text you saw.

**Covers:** C-Step01-006..C-Step01-014

## Unit U-Step01-environment: Reading the Environment {#u-step01-environment}

**Book:** *Ten Steps to Linux Survival*, [Everything You Know is (Almost) Wrong](../../Step01.md#everything-you-know-is-almost-wrong)

**Objective:** List the shell's variables with `set`, read one with `$NAME`, and show that names are case sensitive.

**Lab:** Directory: `~/practice`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare start clean
cd ~/practice
```

**Predict:** Write down what `echo $HOME` will print for the user `learner`, and what `echo $home` (lower case) will print.

**Trace:** Coverage IDs C-Step01-015, C-Step01-017, C-Step01-018 and C-Step01-019. `set` prints every variable and function of the shell, so the list is very long (more than 50 lines; only the first line is shown, `...` marks the rest). The book printed the author's own values. Yours are the lab's.

*Container Bash:*

```sh
set
```

*Output:*

```text
BASH=/usr/bin/bash
...
```

*Container Bash:*

```sh
echo $HOME
```

*Output:*

```text
/home/learner
```

Save the long list in a file and pick out two variables with `grep -E` (extended patterns; `^` means "at the start of the line", `|` means "or"):

*Container Bash:*

```sh
set > set.txt
grep -E '^(HOME|PATH)=' set.txt
```

*Output:*

```text
HOME=/home/learner
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
```

**Vary:** Change the case of the name (C-Step01-020 and C-Step01-021).

*Container Bash:*

```sh
echo $home
echo $HOME
```

*Output:*

```text
/home/learner
```

**Expect:** `echo $home` prints an empty line, because no variable `home` exists. `echo $HOME` prints `/home/learner`. Names are case sensitive.

**Diagnose:** If `grep` prints more than two lines, your pattern is missing the `^` or the quotes. If `set.txt` is missing, run `set > set.txt` again from `~/practice`.

**Reset:** `rm -f ~/practice/set.txt` or `lab prepare start clean`.

**Check:** Question: why does `echo $home` print an empty line and not an error? Answer: Bash replaces an unknown variable with nothing. Evidence: log line with the two lines `grep` printed for `HOME` and `PATH`.

**Covers:** C-Step01-015..C-Step01-021

## Unit U-Step01-variables: A Variable for One Command Only {#u-step01-variables}

**Book:** *Ten Steps to Linux Survival*, [You're a Product of Your Environment (Variables)](../../Step01.md#youre-a-product-of-your-environment-variables)

**Objective:** Give a variable to one command by putting `NAME=value` in front of it, and show that the variable does not stay in your shell.

**Lab:** Directory: `~/practice`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare start clean
cd ~/practice
```

**Predict:** The script `myscript` prints the variable `FOO`. Write down what `FOO=myval ./myscript` will print and what `echo "after: [$FOO]"` will print on the next line.

**Trace:** Coverage IDs C-Step01-024 to C-Step01-029. The first command makes the script, the second makes it executable.

*Container Bash:*

```sh
printf '%s\n' '#!/bin/bash' 'echo "FOO=$FOO"' > myscript
chmod u+x myscript
FOO=myval ./myscript
```

*Output:*

```text
FOO=myval
```

*Container Bash:*

```sh
echo "after: [$FOO]"
```

*Output:*

```text
after: []
```

The variable existed only while `myscript` ran (C-Step01-029 shows the empty brackets).

**Vary:** A different value (C-Step01-030) and three variables at once (C-Step01-031). The script prints only `FOO`, so the other two are set but not shown. `~/practice/myscript` is the full path of the script, so the command works from any directory.

*Container Bash:*

```sh
FOO=other ./myscript
```

*Output:*

```text
FOO=other
```

*Container Bash:*

```sh
FOO=myval BAR=yourval BAZ=ourvals ~/practice/myscript
```

*Output:*

```text
FOO=myval
```

Then look at what is running (C-Step01-032). The first line is the header; the list shows your shell and the `ps` itself. Other rows (hidden here by `...`) and all numbers differ on your machine.

*Container Bash:*

```sh
ps -x
```

*Output:*

```text
    PID TTY      STAT   TIME COMMAND
...
     33 pts/0    Ss     0:00 bash -l
     64 pts/0    R+     0:00 ps -x
...
```

**Expect:** The first value is `FOO=myval` and then `after: []`. `FOO=other` prints `FOO=other`. The three-variable line still prints only `FOO=myval`, because the script asks for `FOO` only.

**Diagnose:** `bash: ./myscript: Permission denied` means the `chmod u+x myscript` step was skipped. `FOO=` printed empty means you typed the assignment on its own line (a separate command), which sets it only in your shell and does not pass it to the script.

**Reset:** `lab prepare start clean`

**Check:** Question: why is `after: []` empty? Answer: `FOO=myval ./myscript` gives `FOO` to that one command, not to your shell. Evidence: log line with your prediction of the `after:` line and what you saw.

**Covers:** C-Step01-024..C-Step01-032

## Unit U-Step01-substitution: Keep a Command's Answer in a Variable {#u-step01-substitution}

**Book:** *Ten Steps to Linux Survival*, [You're a Product of Your Environment (Variables)](../../Step01.md#youre-a-product-of-your-environment-variables)

**Objective:** Store the output of a command in a variable with backticks or `$(...)` and print it.

**Lab:** Directory: `~/practice`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare start clean
cd ~/practice
```

**Predict:** `file --brief --mime-type header.tex` says what kind of file `header.tex` is. Write down what it will print for a file that holds the text `Plain text`.

**Trace:** Coverage IDs C-Step01-033, C-Step01-034 and C-Step01-035. The first command makes the file. Backticks run the command and put what it printed into `FILETYPE`; nothing is printed at that moment.

*Container Bash:*

```sh
echo Plain text > header.tex
FILETYPE=`file --brief --mime-type header.tex`
echo $FILETYPE
```

*Output:*

```text
text/plain
```

**Vary:** The modern form `$(...)` does the same (C-Step01-036). The `;` runs the second command after the first.

*Container Bash:*

```sh
FILETYPE=$(file --brief --mime-type header.tex); echo $FILETYPE
```

*Output:*

```text
text/plain
```

**Expect:** Both forms print `text/plain`.

**Diagnose:** If `echo $FILETYPE` prints an empty line, the assignment and the `echo` ran in different shells (for example you opened a new terminal between them). Do both in the same shell. If `file` says `cannot open`, check that you are in `~/practice` and that `header.tex` exists.

**Reset:** `lab prepare start clean`

**Check:** Question: what is the difference between `FILETYPE=$(file ...)` and a plain `file ...`? Answer: with `FILETYPE=$(...)` the answer is stored in the variable and not printed; a plain `file ...` prints it. Evidence: log line with the text your variable held.

**Covers:** C-Step01-033..C-Step01-036

## Unit U-Step01-histignore: Keep a Command Out of the History {#u-step01-histignore}

**Book:** *Ten Steps to Linux Survival*, [You're a Product of Your Environment (Variables)](../../Step01.md#youre-a-product-of-your-environment-variables)

**Objective:** Set `HISTIGNORE` in a fresh shell, run a command that matches it and see that the command is missing from the `history`.

**Lab:** Directory: `~/practice`. You start a second Bash inside the first one; `exit` returns to the first.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare start clean
cd ~/practice
```

**Predict:** `HISTIGNORE="*smbclient*"` tells Bash not to remember any command that contains `smbclient`. Write down which of `echo visible-command` and `echo smbclient-secret` you expect to see in the `history`.

**Trace:** Coverage IDs C-Step01-037 to C-Step01-044. `bash -i` starts a new interactive Bash; the prompt looks the same. `export` makes the setting available to programs this shell starts, and `declare -p` prints how the variable is defined (`-x` means exported).

*Container Bash:*

```sh
bash -i
export HISTIGNORE="*smbclient*"
declare -p HISTIGNORE
```

*Output:*

```text
declare -x HISTIGNORE="*smbclient*"
```

Run both commands and show the history. The `history` command is itself recorded, and so are the commands you typed first.

*Container Bash:*

```sh
echo visible-command
```

*Output:*

```text
visible-command
```

*Container Bash:*

```sh
echo smbclient-secret
```

*Output:*

```text
smbclient-secret
```

*Container Bash:*

```sh
history
```

*Output:*

```text
    1  export HISTIGNORE="*smbclient*"
    2  declare -p HISTIGNORE
    3  echo visible-command
    4  history
```

**Vary:** Run `history` again (C-Step01-043) and then leave the second shell (C-Step01-044).

*Container Bash:*

```sh
history
```

*Output:*

```text
    1  export HISTIGNORE="*smbclient*"
    2  declare -p HISTIGNORE
    3  echo visible-command
    4  history
```

*Container Bash:*

```sh
exit
```

*Output:*

```text
exit
```

**Expect:** The first `history` lists `echo visible-command` and never `echo smbclient-secret`. The second `history` shows the same list: the repeated `history` was not stored a second time. After `exit` you are back in the first shell.

**Diagnose:** If `echo smbclient-secret` is in your history, the export happened in a different shell than the echo. Run `bash -i` again and repeat all steps in that one shell. The commands you typed before `export` finished are recorded normally (the first lines of the sample history).

**Reset:** Type `exit` if you are still in the second shell. A new container (`exit` the lab, then run the host command again) starts with a clean history.

**Check:** Question: which command is missing from `history` and why? Answer: `echo smbclient-secret`, because it matches the pattern `*smbclient*` in `HISTIGNORE`. Evidence: your history list with the entry numbers.

**Covers:** C-Step01-037..C-Step01-044

## Unit U-Step01-user: Who Am I? {#u-step01-user}

**Book:** *Ten Steps to Linux Survival*, [Who Am I?](../../Step01.md#who-am-i)

**Objective:** Show that the variable `USER` and the command `whoami` can disagree, and say which one tells the truth.

**Lab:** Directory: `~/practice`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare start clean
cd ~/practice
```

**Predict:** Write down what `echo $USER` and `whoami` print for you. Then predict what they print after you set `USER=somebody-else`.

**Trace:** Coverage IDs C-Step01-045 to C-Step01-047. The lab's user is `learner`; the book printed the author's name.

*Container Bash:*

```sh
echo $USER
```

*Output:*

```text
learner
```

*Container Bash:*

```sh
whoami
```

*Output:*

```text
learner
```

**Vary:** Change the variable and ask again (C-Step01-048 and C-Step01-049). The assignment prints nothing.

*Container Bash:*

```sh
USER=somebody-else
echo $USER; whoami
```

*Output:*

```text
somebody-else
learner
```

**Expect:** `somebody-else` from `echo $USER` and `learner` from `whoami`. `USER` is only a variable you can change; `whoami` asks the system who is running the command.

**Diagnose:** If `echo $USER` prints an empty line, the variable is not set in your shell; `whoami` still works. If you do not see `learner`, you are not in the lab: check the prompt.

**Reset:** Close this shell with `exit` and open a new one, or type `USER=learner`.

**Check:** Question: which one do programs trust to know who you are, `$USER` or `whoami`? Answer: `whoami` (the system's answer); `$USER` is only a setting that anyone can change. Evidence: a log line with the two lines of your last output.

**Covers:** C-Step01-045..C-Step01-049

## Unit U-Step01-path: Where Does the Shell Find Commands? {#u-step01-path}

**Book:** *Ten Steps to Linux Survival*, [Paths (a Part of Any Balanced Shrubbery)](../../Step01.md#paths-a-part-of-any-balanced-shrubbery)

**Objective:** Read `PATH`, show that a script outside it is "not found", then add its directory to `PATH` and run it by name.

**Lab:** Directory: `~/practice`

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare start clean
cd ~/practice
```

**Predict:** Write down what `mytool` will do before you change `PATH`, and what it will do after.

**Trace:** Coverage IDs C-Step01-050 to C-Step01-055. `PATH` is a list of directories separated by `:`; Bash looks in each, in order, for the command you type.

*Container Bash:*

```sh
echo $PATH
```

*Output:*

```text
/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
```

Make a small script `mytool` in a new directory `bin` and try to run it by name. It exists, but `bin` is not on the `PATH`:

*Container Bash:*

```sh
mkdir -p bin
printf '%s\n' '#!/bin/bash' 'echo found-by-path' > bin/mytool
chmod u+x bin/mytool
mytool
```

*Output:*

```text
bash: mytool: command not found
```

**Vary:** Add `bin` to the end of the list (C-Step01-056), run the tool by name (C-Step01-057), and ask where Bash found it (C-Step01-058). Then print `PATH` again (C-Step01-060).

*Container Bash:*

```sh
PATH="$PATH:$PWD/bin"
mytool
```

*Output:*

```text
found-by-path
```

*Container Bash:*

```sh
type -P mytool
```

*Output:*

```text
/home/learner/practice/bin/mytool
```

*Container Bash:*

```sh
echo $PATH
```

*Output:*

```text
/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/home/learner/practice/bin
```

**Expect:** `mytool` now prints `found-by-path`, `type -P` prints the full path of the file, and `PATH` ends with `:/home/learner/practice/bin`.

**Diagnose:** `mytool: command not found` after the change means the `PATH=` line went wrong: look for a typo or a missing `$PWD`. `Permission denied` means the script is not executable (`chmod u+x bin/mytool`). The change only lasts for this shell.

**Reset:** `lab prepare start clean` deletes `bin`. Open a new shell to get the old `PATH` back.

**Check:** Question: which step made `mytool` findable? Answer: adding `$PWD/bin` to `PATH`; the script itself did not change. Evidence: log line with your `PATH` before and after (just the last entry is enough).

**Covers:** C-Step01-050..C-Step01-058, C-Step01-060

## Unit U-Step01-lazy: Let Tab Type for You {#u-step01-lazy}

**Book:** *Ten Steps to Linux Survival*, [Getting Lazy](../../Step01.md#getting-lazy)

**Objective:** Use the `Tab` key to complete a file name, including a name with spaces, and move a file into a folder.

**Lab:** Directory: `~/Documents`. The lesson `documents` makes the folder `~/Documents` that the book shows.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare start documents
cd ~/Documents
```

**Predict:** Only one file name in the folder starts with `D`. Write down what you expect Bash to do when you type `mv D` and press `Tab`.

**Trace:** Coverage IDs C-Step01-061 to C-Step01-064. First list the folder. `ls` on a terminal puts quotes around a name that has spaces.

*Container Bash:*

```sh
ls
```

*Output:*

```text
'Disabled User Accounts.csv'   elsewhere   LOLcatz.jpg   MyResume.md
```

Type `mv D` and press the `Tab` key once, but do **not** press Enter. Bash completes the line and puts a backslash before each space (that is how a space is written in a name):

*Container Bash:*

```sh
mv Disabled\ User\ Accounts.csv
```

Press `Ctrl` and `u` together to clear the line, or press Enter to run the move (C-Step01-062).

**Vary:** Now the same in your own practice folder (the book's Try it, C-Step01-065 to C-Step01-072). Go to `~/practice` first (`cd ~/practice`). Type the lines below, then type `ls elsewhere/Dis`, press `Tab`, then Enter. The file has moved into `elsewhere`, so `Tab` has to look inside it. `compgen -f -- D` lists the names that start with `D`, which is what `Tab` uses.

*Container Bash:*

```sh
mkdir -p Documents/elsewhere
cd Documents
touch "Disabled User Accounts.csv" LOLcatz.jpg MyResume.md
compgen -f -- D
```

*Output:*

```text
Disabled User Accounts.csv
```

*Container Bash:*

```sh
mv Disabled\ User\ Accounts.csv elsewhere/.
ls elsewhere
```

*Output:*

```text
'Disabled User Accounts.csv'
```

*Container Bash:*

```sh
ls elsewhere/Disabled\ User\ Accounts.csv
```

*Output:*

```text
'elsewhere/Disabled User Accounts.csv'
```

**Expect:** The completed command is `ls elsewhere/Disabled\ User\ Accounts.csv` and `ls` prints the name in quotes. The directory `Documents` of this try-out is `~/practice/Documents`.

**Diagnose:** If `Tab` does nothing, press it twice: Bash then lists the possible names. If nothing starts with the letters you typed, nothing can be completed. In the first part, if `mv D` and `Tab` shows nothing, your folder is not `~/Documents` (check with `pwd`).

**Reset:** `lab prepare start documents` rebuilds `~/Documents`; `lab prepare start clean` removes `~/practice/Documents`.

**Check:** Question: why does the completed name contain backslashes? Answer: `\ ` (backslash then space) tells Bash that the space belongs to the file name and does not separate two arguments. Evidence: a log line with the completed command exactly as it appeared on your screen.

**Covers:** C-Step01-061..C-Step01-072

## Unit U-Step01-hidden: Dot Files {#u-step01-hidden}

**Book:** *Ten Steps to Linux Survival*, [Getting Lazy](../../Step01.md#getting-lazy)

**Objective:** Show that `ls` hides names that begin with a dot and that `ls -a` shows them.

**Lab:** Directory: `~` (home), then `~/practice`.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell start
```

*Container Bash:*

```sh
lab prepare start clean
lab prepare start history
cd ~
```

The second lesson writes a real `.bash_history` file, like the one a shell leaves behind after use.

**Predict:** Write down which of `.bashrc`, `.profile` and `practice` you expect to see with plain `ls` and which with `ls -a`.

**Trace:** Coverage ID C-Step01-073. The dot files in your home are settings files for your shell.

*Container Bash:*

```sh
ls -a
```

*Output:*

```text
.  ..  .bash_history  .bash_logout  .bashrc  practice  .profile
```

**Vary:** Make a folder with one hidden and one normal file (C-Step01-074 to C-Step01-077), and compare `ls`, `ls -a` and a search for the hidden name.

*Container Bash:*

```sh
cd ~/practice
mkdir lsa; cd lsa; touch .hidden shown
ls
```

*Output:*

```text
shown
```

*Container Bash:*

```sh
ls -a
```

*Output:*

```text
.  ..  .hidden  shown
```

*Container Bash:*

```sh
ls -a | grep -x .hidden
```

*Output:*

```text
.hidden
```

**Expect:** Plain `ls` prints only `shown`. `ls -a` also prints `.` (this folder), `..` (the folder above) and `.hidden`. `grep -x .hidden` prints the line `.hidden` only for the `-a` listing.

**Diagnose:** If `ls -a` shows no dot files in your home, you are not in `~`; type `cd ~`. If `mkdir lsa` says `File exists`, the folder is already there: `cd lsa`.

**Reset:** `lab prepare start clean` removes `~/practice/lsa`.

**Check:** Question: what do `.` and `..` mean in the listing? Answer: `.` is the current folder and `..` is its parent folder. Evidence: the one-line output of `ls -a | grep -x .hidden` in your log.

**Covers:** C-Step01-073..C-Step01-077
