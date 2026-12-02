# Search: find, grep and pipes

This is part of *Ten Steps to Linux Survival Study Guide*. It goes with the chapters "Finding Meaning", "Grokking `grep`" and "“Just a Series of Pipes”" of *Ten Steps to Linux Survival* (the book). The route through all units is in *Ten Steps to Linux Survival Curriculum*: [curriculum](../curriculum.md).

## How to use this guide

Every unit has the same shape: **predict**, **run**, **observe**, **explain**. Write your prediction down before you run anything. Then run the commands, compare, and write one sentence that explains any difference.

*Host shell* blocks are typed on your own computer, in the book directory. *Container Bash* blocks are typed at the Bash prompt inside the practice container. Never type a `docker` command inside the container.

Everything here runs in a disposable container. It has no network, nothing from your computer is mounted, and `exit` throws it all away. Nothing you type can change your computer.

Start the container for this group from the host:

*Host shell:*

```sh
bash exercises/linux/env/docker.sh build
bash exercises/linux/env/docker.sh shell search
```

The first line is needed only once. The second opens Bash as the user `learner` in `~/practice`, with the folders `Foo` and `Invoices` ready. Inside the container, `lab prepare search LESSON` creates the starting files of a unit and `lab reset` rebuilds `~/practice` from scratch.

What your sample may do differently:

- The order of names printed by `find` depends on the disk. Your lines can come in another order than the samples here. Pipe to `sort` when you need a fixed order.
- Dates, times and inode numbers in `ls -l` and `find -ls` output differ on every run.
- The sample outputs below were produced by running the commands in the lab image. A line of three dots means that output was shortened.

**Learning log.** For each unit, keep three lines in a text file: what you predicted, what you observed, and one sentence that explains the difference (or "no difference"). The evidence line at the end of each unit says what to keep.

## Unit U-Step03: Find Things by Walking a Tree {#u-step03}

**Book:** *Ten Steps to Linux Survival*, [Finding Meaning](../../Step03.md#finding-meaning)

**Objective:** Run `find` with no arguments, with `-print`, with `-type f` and with `-type d`, and say which entries each one lists.

**Lab:** Directory: `~/practice/Foo`. The folder `Foo` holds the files `a`, `b`, `c` and the folder `d`, which holds the file `e`.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell search
```

*Container Bash:*

```sh
cd Foo
```

**Predict:** Write down the six names that plain `find` will print. Then write down which names `find . -type f` leaves out.

**Trace:** C-Step03-001..C-Step03-007 (the four `find` commands), and C-Step03-008 (the comparison). Type each line and look at the result.

*Container Bash:*

```sh
find
find . -true -print
find . -type f
find . -type d
```

*Output:*

```text
.
./b
./d
./d/e
./a
./c
.
./b
./d
./d/e
./a
./c
./b
./d/e
./a
./c
.
./d
```

The first six lines come from `find`, the next six from `find . -true -print` (they are the same command), the four after them from `-type f` and the last two from `-type d`. Your order can differ. Now prove that the first two are the same:

*Container Bash:*

```sh
diff <(find | sort) <(find . -true -print | sort)
echo diff-status=$?
```

*Output:*

```text
diff-status=0
```

`diff` prints nothing when the two lists are the same, and its status is 0.

**Vary:** Find one entry by its name.

*Container Bash:*

```sh
find . -name e
```

**Expect:** One line, `./d/e`. (C-Step03-009)

**Diagnose:** If `find` says `No such file or directory`, you are not in `~/practice/Foo`; type `cd ~/practice/Foo`. If you see more names than six, you started `find` somewhere else (for example your home folder).

**Reset:** `cd ~/practice`, then `lab reset` if `Foo` looks changed.

**Check:** Which two entries does `find . -type d` print? Answer: `.` and `./d`, the folder you are in and the folder `d`. Evidence: your three-line log entry for this unit.

**Covers:** C-Step03-001..C-Step03-009

## Unit U-Step03-exec: Tests and Actions Together {#u-step03-exec}

**Book:** *Ten Steps to Linux Survival*, [Finding Meaning](../../Step03.md#finding-meaning)

**Objective:** Predict which files a `find` with `-name`, `-newer` and `-exec` selects, and run a command on each one.

**Lab:** Directory: `~/practice/Foo/Lab` (you build it below). The tree has two folders of old files, new files and a marker file `logchecker.csv` whose time is between the old and the new files.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell search
```

*Container Bash:*

```sh
cd ~/practice/Foo
```

**Predict:** The marker `logchecker.csv` is dated 2020-01-02. Two `old.dat` files are dated 2020-01-01 and three `new.dat` files are dated 2020-01-03, but only two of the new files sit in folders `0004` to `0009`. Write down which files `find` will pass to the checker.

**Trace:** C-Step03-011..C-Step03-018. Build the stand-in tree, then run the book's `find`:

*Container Bash:*

```sh
mkdir -p Lab/logs/0004 Lab/logs/0005 Lab/logs/0010 && cd Lab
touch -d '2020-01-01 10:00' logs/0004/old.dat logs/0005/old.dat
touch -d '2020-01-02 10:00' logchecker.csv
touch -d '2020-01-03 10:00' logs/0004/new.dat logs/0005/new.dat logs/0010/new.dat
printf '#!/bin/bash\necho "checked $1"\n' > checker && chmod +x checker
cat checker
find logs/000[4-9] -name \*.dat -newer logchecker.csv -exec ./checker \{\} \;
```

*Output:*

```text
#!/bin/bash
echo "checked $1"
checked logs/0004/new.dat
checked logs/0005/new.dat
```

The old files fail `-newer`. The folder `0010` is outside `000[4-9]`. Stay in `Lab`; the next unit uses it.

**Vary:** Two changes, one at a time (C-Step03-019, C-Step03-020). Then the intended failure (C-Step03-010, C-Step03-021): the book's original command points at a network share that your container does not have.

*Container Bash:*

```sh
find logs/000[4-9] -name \*.dat -exec ./checker \{\} \;
find logs/000[4-9] -name new.\* -newer logchecker.csv -exec ./checker \{\} \;
cd ~/practice
find //myserver/myshare/logs/000[4-9] -name \*.dat -newer logchecker.csv \
    -exec /home/myuser/Sandbox/FileCheckers/logchecker \{\} \;
echo status=$?
```

**Expect:** The first `find` also checks the two `old.dat` files (four lines, new and old). The second prints the same two lines as the trace. The third prints an error and the status is 1:

*Output:*

```text
find: ‘logchecker.csv’: No such file or directory
status=1
```

The share does not exist, and `logchecker.csv` is not in `~/practice` either. GNU `find` checks the `-newer` file before it looks at the path, so it names that file first.

**Diagnose:** If the first command prints nothing, you are not in `Lab`, or you did not run the `touch` lines. If `./checker` says `Permission denied`, rerun the `printf ... && chmod +x checker` line. If the `-newer` result lists old files, the `touch -d` dates were not set; run those lines again.

**Reset:** `cd ~/practice/Foo && rm -rf Lab`, then start the unit again.

**Check:** Why is `logs/0010/new.dat` never checked? Answer: the starting point `logs/000[4-9]` matches only the folders `0004` to `0009`; `0010` is not among them. Evidence: the log line with your predicted list and the real list.

**Covers:** C-Step03-010..C-Step03-021

## Unit U-Step03-quote: The Backslash and the Quotes {#u-step03-quote}

**Book:** *Ten Steps to Linux Survival*, [What's With the Backslashes?](../../Step03.md#whats-with-the-backslashes)

**Objective:** Explain why `-name *.dat` fails when the shell expands the star, and use a backslash or quotes to stop that.

**Lab:** Directory: `~/practice/Foo/Lab`. If you did not do the previous unit, the setup lines are repeated here.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell search
```

*Container Bash:*

```sh
cd Foo
mkdir -p Lab/logs/0004 Lab/logs/0005 Lab/logs/0010 && cd Lab
touch -d '2020-01-01 10:00' logs/0004/old.dat logs/0005/old.dat
touch -d '2020-01-02 10:00' logchecker.csv
touch -d '2020-01-03 10:00' logs/0004/new.dat logs/0005/new.dat logs/0010/new.dat
touch here.dat other.dat
```

**Predict:** The folder now holds two `.dat` files (`here.dat` and `other.dat`) next to the folder `logs`. For each of the three commands below, write down whether it lists the five `.dat` files in `logs`, and what Bash does to the `*` before `find` starts. The shell reads the line first.

**Trace:** C-Step03-023..C-Step03-028.

*Container Bash:*

```sh
find logs -name \*.dat
find logs -name '*.dat'
find logs -name *.dat
echo status=$?
rm here.dat other.dat
```

*Output:*

```text
logs/0010/new.dat
logs/0004/new.dat
logs/0004/old.dat
logs/0005/new.dat
logs/0005/old.dat
logs/0010/new.dat
logs/0004/new.dat
logs/0004/old.dat
logs/0005/new.dat
logs/0005/old.dat
find: paths must precede expression: `other.dat'
find: possible unquoted pattern after predicate `-name'?
status=1
```

The first two commands print the same five names (the order may differ). The third prints no names. It prints two lines on the error stream, and its status is 1. Bash saw `*.dat` and replaced it with `here.dat other.dat`, so `find` received `-name here.dat other.dat`, and the second name has no meaning there. The message even tells you the cause: a possibly unquoted pattern after `-name`.

**Vary:** The same idea with `{}` and the semicolon of `-exec` (C-Step03-029, C-Step03-030). Quote the semicolon, then leave it bare:

*Container Bash:*

```sh
find logs -name new.dat -exec echo {} ';'
find logs -name new.dat -exec echo {}\;
echo status=$?
```

**Expect:** The first command prints three lines (`logs/0010/new.dat`, `logs/0004/new.dat` and `logs/0005/new.dat`, in any order). The second prints one error line and the status is 1:

*Output:*

```text
find: missing argument to `-exec'
status=1
```

Here the shell glued `{}` and the backslash-semicolon into one word, `{};`, so `find` never saw its own closing `;`.

**Diagnose:** If the unquoted `find` prints files instead of an error, the folder holds at most one `.dat` file next to `logs`, so Bash had only one name to hand over. Make sure `here.dat` and `other.dat` exist (`ls *.dat`). If `rm` says the files are missing, you removed them already.

**Reset:** `cd ~/practice/Foo && rm -rf Lab`.

**Check:** Which of the three spellings are safe: `\*.dat`, `'*.dat'`, `*.dat`? Answer: the first two. They keep the star away from the shell, so `find` reads the pattern itself. Evidence: the two error lines of the unquoted command in your log.

**Covers:** C-Step03-022..C-Step03-030

## Unit U-Step03-actions: Print, Report, List, Delete {#u-step03-actions}

**Book:** *Ten Steps to Linux Survival*, [Useful find Actions](../../Step03.md#useful-find-actions)

**Objective:** Use `-print`, `-printf`, `-ls` and `-delete`, and say what each one writes.

**Lab:** Directory: `~/practice/Foo/Lab/lab` (the unit makes it). Three empty files `a`, `b` and `c` are in it.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell search
```

*Container Bash:*

```sh
cd Foo
mkdir -p Lab && cd Lab
mkdir lab && cd lab
touch a b c
```

**Predict:** `-delete` removes what `find` matched. Before you run `find . -name b -delete`, write down which files will be left. Before `find . -delete`, write down whether the folder `lab` itself stays.

**Trace:** C-Step03-035..C-Step03-041.

*Container Bash:*

```sh
find . -type f -print
find . -type f -printf "%p\n%u\n%TY-%Tm-%TdT%TT\n\n"
find . -type f -ls
find . -name b -delete
find . -type f
```

*Output:*

```text
./b
./a
./c
./b
learner
2026-12-02T14:07:25.3644530060

./a
learner
2026-12-02T14:07:25.3644530060

./c
learner
2026-12-02T14:07:25.3644530060

  1905030      0 -rw-r--r--   1 learner  learner         0 Dec  2 14:07 ./b
  1905029      0 -rw-r--r--   1 learner  learner         0 Dec  2 14:07 ./a
  1905053      0 -rw-r--r--   1 learner  learner         0 Dec  2 14:07 ./c
./a
./c
```

The names, the order, the time stamps and the inode numbers in your run will differ. What stays the same is the shape. `-printf` prints three lines per file (name, owner, time) and an empty line. `-ls` prints one long line per file. After `-delete` the last `find` lists only `./a` and `./c`.

**Vary:** `-delete` on the starting point itself (C-Step03-043, C-Step03-044), then the same report in a clean `scratch` folder (C-Step03-031..C-Step03-033):

*Container Bash:*

```sh
find . -delete
ls -A
cd ..
pwd
lab prepare search scratch
cd ~/practice/scratch
touch a b c
ls -l
find . -type f -printf "%p\n%u\n%TY-%Tm-%TdT%TT\n\n"
```

**Expect:** `find . -delete` removes everything below `.`; `ls -A` prints nothing (the folder `lab` is empty but stays). `pwd` prints the full path of the folder above, which is `Lab` inside `Foo` inside `practice` in the home folder of `learner`. In `scratch`, `ls -l` starts with `total 0` and lists three zero-byte files, and `-printf` prints the same three-line reports as before.

**Diagnose:** If `find . -delete` removes more than you expected, you started it in the wrong folder; check `pwd` first. If `mkdir lab` says the folder exists, an earlier run left it: `cd ~/practice/Foo/Lab && rm -rf lab`.

**Reset:** `lab reset` rebuilds `~/practice` from scratch.

**Check:** What does `find . -type f -print` do that `find . -type f` does not? Answer: nothing; `-print` is the default action. The comparison `diff <(find . -type f -print | sort) <(find . -type f | sort)` prints nothing (C-Step03-042). Evidence: your log with the `-printf` report of one file.

**Covers:** C-Step03-031..C-Step03-045

## Unit U-Step04: grep Looks for Text {#u-step04}

**Book:** *Ten Steps to Linux Survival*, [Grokking grep](../../Step04.md#grokking-grep)

**Objective:** Use `grep` to find a word in files, tell a shell wildcard from a `grep` pattern, and read the status 1 of a search with no match.

**Lab:** Directory: `~/practice/grepdemo` (the unit makes it).

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell search
```

*Container Bash:*

```sh
cd ~/practice
mkdir grepdemo && cd grepdemo
```

**Predict:** `ls ca*t` uses the shell star (it means "anything"). `grep 'ca*t'` uses the pattern star (it means "zero or more `a` before this"). For the file names `cat` and `cart`, write down which one each command matches.

**Trace:** C-Step04-006..C-Step04-016.

*Container Bash:*

```sh
touch a b c
echo This sequence of characters is called a \"string\". > d
cat d
grep is *
touch cat cart
ls ca*t
echo cart | grep -c 'ca*t'
echo status=$?
echo caat | grep -c 'ca*t'
```

*Output:*

```text
This sequence of characters is called a "string".
d:This sequence of characters is called a "string".
cart
cat
0
status=1
1
```

`grep is *` searched every file that the shell listed. Only `d` holds "is", and `grep` puts the file name in front of the match because it was given more than one file. `ls ca*t` lists both names. The pattern `ca*t` matches `caat` but not `cart`, so the count for `cart` is 0, and `grep` ends with status 1 when nothing matched.

**Vary:** What does the shell do to a star that you do not quote? (C-Step04-017, C-Step04-018.) Then repeat the file creation in an empty folder (C-Step04-001..C-Step04-005):

*Container Bash:*

```sh
echo ca*t
echo 'ca*t'
cd ..
lab prepare search scratch
cd scratch
touch a b c
echo This sequence of characters is called a \"string\". > d
grep is *
```

**Expect:** `echo ca*t` prints `cart cat` (the shell replaced the pattern with the names of the files it matched). `echo 'ca*t'` prints `ca*t`. In `scratch`, the last command prints the same `d:This sequence...` line as before, with status 0.

**Diagnose:** If `grep is *` prints several lines, other files in the folder hold "is"; use a fresh folder.

**Reset:** `cd ~/practice && rm -rf grepdemo scratch`.

**Check:** What do you read from `0` and `status=1` after `echo cart | grep -c 'ca*t'`? Answer: `grep` counted zero matching lines; with no match its status is 1, which is "not found", not "crashed". Evidence: your log with the two numbers.

**Covers:** C-Step04-001..C-Step04-019

## Unit U-Step04-regex: Patterns, Case and Line Ends {#u-step04-regex}

**Book:** *Ten Steps to Linux Survival*, [Expressing Yourself Regularly](../../Step04.md#expressing-yourself-regularly)

**Objective:** Use `-i`, `-n`, `-c`, `-E`, `|`, `^` and `$` on a small invoice file and predict how many lines each search prints.

**Lab:** Directory: `~/practice`. The file `invoices` is the sorted content of the folder `Invoices`: eleven lines, each with a part, a name and a price.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell search
```

*Container Bash:*

```sh
cd ~/practice
cat Invoices/* | sort > invoices
cat invoices
wc -l invoices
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
11 invoices
```

**Predict:** Write down how many lines you expect from `grep tractor invoices`, from `grep -i tractor invoices`, and from `grep -E "400$" invoices`.

**Trace:** C-Step04-022..C-Step04-033, C-Step04-040.

*Container Bash:*

```sh
grep tractor invoices
echo status=$?
grep Tractor invoices
grep -i tractor invoices
grep -i -n tractor invoices
```

*Output:*

```text
status=1
Tractor brakes  300
Tractor motor   1000
Tractor tires   2000
Tractor brakes  300
Tractor motor   1000
Tractor tires   2000
4:Tractor brakes  300
5:Tractor motor   1000
6:Tractor tires   2000
```

The first search is case sensitive: "tractor" is not "Tractor", so nothing prints and the status is 1. The second spells it right. `-i` ignores case. `-n` puts the line number in front.

**Vary:** Counting and patterns (C-Step04-041..C-Step04-051):

*Container Bash:*

```sh
grep -i -c tractor invoices
grep -E "Tractor|Truck" invoices | wc -l
grep -E "400$" invoices
grep -E "^Truck" invoices
grep -c -E "^Truck.*400$" invoices
grep -E "[ny]" invoices
```

**Expect:** `3`; then `8`; then four lines that end in `400` (`Combine brakes  400` and three `Truck   tires   400`); then the five `Truck` lines; then `3`; then four lines: the three `Combine` lines and `Truck   winch   100`, because each has an `n` or a `y` somewhere.

**Diagnose:** If `grep -E "400$" invoices` prints nothing, look at your quotes: without them the shell treats the dollar sign as a variable. If numbers differ, check the file with `cat -A invoices`; a line that ends in a space will not match `$`.

**Reset:** `rm -f ~/practice/invoices`, then repeat the `cat Invoices/* | sort > invoices` line.

**Check:** Why does `grep -E "[ny]" invoices` not print `Tractor` lines? Answer: no word on those lines holds the letter `n` or `y` ("Tractor brakes 300" has neither). Evidence: your prediction and the real line count of each search.

**Covers:** C-Step04-020..C-Step04-051

## Unit U-Step04-recursive: Searching Folders {#u-step04-recursive}

**Book:** *Ten Steps to Linux Survival*, [Groveling With grep](../../Step04.md#groveling-with-grep)

**Objective:** Search a whole folder tree with `grep -R`, compare it with `find ... -exec grep`, and keep a log file with `>` and `>>`.

**Lab:** Directory: `~/practice`. A folder `FileCheckers` is built with three small files. Only two of them contain the word `pdfinfo`.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell search
```

*Container Bash:*

```sh
cd ~/practice
mkdir -p FileCheckers
echo '# pdfinfo, too. If pdfinfo thinks it is junk' > FileCheckers/otschecker
echo 'pdfinfo=`pdfinfo "$1"`' > FileCheckers/pdfchecker
echo 'nothing to see' > FileCheckers/README.md
```

**Predict:** Write down which files `grep -R -i pdfinfo *` will report, and whether `README.md` is one of them.

**Trace:** C-Step04-056..C-Step04-070.

*Container Bash:*

```sh
grep -R -i pdfinfo *
grep -R -i pdfinfo .
grep -R -i -l pdfinfo *
find . -type f -exec grep -H -i pdfinfo \{\} \;
```

*Output:*

```text
FileCheckers/otschecker:# pdfinfo, too. If pdfinfo thinks it is junk
FileCheckers/pdfchecker:pdfinfo=`pdfinfo "$1"`
./FileCheckers/otschecker:# pdfinfo, too. If pdfinfo thinks it is junk
./FileCheckers/pdfchecker:pdfinfo=`pdfinfo "$1"`
FileCheckers/otschecker
FileCheckers/pdfchecker
./FileCheckers/otschecker:# pdfinfo, too. If pdfinfo thinks it is junk
./FileCheckers/pdfchecker:pdfinfo=`pdfinfo "$1"`
```

`-R` goes into folders. `-l` prints only the names of files with a match. When you start from `.` the names begin with `./`, the same as with `find`. The long form with `find` and `grep -H` finds the same two lines (the `-H` makes `grep` print the file name even for one file).

**Vary:** A log that you build up (C-Step04-072..C-Step04-083). Write the hits to a log, add a new file, and add only the new hits with `>>`. Then see what a single `>` does:

*Container Bash:*

```sh
find . ! -name pdfinfo.log -type f -exec grep -H -i pdfinfo \{\} \; > pdfinfo.log
cat pdfinfo.log
sleep 1
echo 'one more pdfinfo line' > FileCheckers/newchecker
find . ! -name pdfinfo.log -newer pdfinfo.log -type f -exec grep -H -i pdfinfo \{\} \; >> pdfinfo.log
cat pdfinfo.log
wc -l < pdfinfo.log
find . ! -name pdfinfo.log -newer pdfinfo.log -type f -exec grep -H -i pdfinfo \{\} \; > pdfinfo.log
wc -c < pdfinfo.log
```

**Expect:** The first `cat` shows the two hits. After the `>>` run the log has three lines (the two old hits, then `./FileCheckers/newchecker:one more pdfinfo line`) and `wc -l` prints `3`. After the last command `wc -c` prints `0`: the `>` emptied the log before `find` ran, and now nothing is newer than the (empty) log.

**Diagnose:** If the log has only the new line, you used `>` where the book says `>>`. If `grep` prints a hit from `pdfinfo.log` itself, you left out `! -name pdfinfo.log`; the log would then feed itself.

**Reset:** `cd ~/practice && rm -rf FileCheckers pdfinfo.log`.

**Check:** What makes the log empty in the last command? Answer: the shell opens `pdfinfo.log` with `>` and empties it before `find` starts. Evidence: the `3` and the `0` in your log.

**Covers:** C-Step04-052..C-Step04-083

## Unit U-Step04-awk: awk Picks Columns {#u-step04-awk}

**Book:** *Ten Steps to Linux Survival*, [Gawking at awk](../../Step04.md#gawking-at-awk)

**Objective:** Use `awk` to print chosen fields with a field separator and to add up a column.

**Lab:** Directory: `~/practice`. The file `invoices` comes from the previous unit, and `passwd.txt` is a two-line sample made here.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell search
```

*Container Bash:*

```sh
cd ~/practice
cat Invoices/* | sort > invoices
printf 'root:x:0:0:root:/root:/bin/bash\ndaemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin\n' > passwd.txt
```

**Predict:** `awk` splits each line into fields: `$1`, `$2`, `$3`. In `invoices` the price is field 3. Write down the total of all prices, then the total for `Truck` lines only. The prices of `Truck` are 200, 400, 400, 400 and 100.

**Trace:** C-Step04-086..C-Step04-091.

*Container Bash:*

```sh
awk -F":" '{ print "username: " $1 "\t\tuid:" $3 }' passwd.txt
awk '{ total += $3 } END { print total }' invoices
awk '$1 == "Truck" { total += $3 } END { print total }' invoices
```

*Output:*

```text
username: root		uid:0
username: daemon		uid:1
9200
1500
```

`-F":"` says the fields are separated by a colon, so field 1 is the account name and field 3 the user number. The script runs for each line; `END` runs once after the last line.

**Vary:** The other part (C-Step04-092) and the real account list of the container (C-Step04-084, C-Step04-093):

*Container Bash:*

```sh
awk '$1 == "Tractor" { total += $3 } END { print total }' invoices
awk -F":" '{ print "username: " $1 "\t\tuid:" $3 }' /etc/passwd | head -3
```

**Expect:** `3300`, then three lines starting with `username: root`, `username: daemon` and `username: bin` (with `uid:0`, `uid:1` and `uid:2`). The `| head -3` only shortens the output for the guide; the real command prints one line for every account.

**Diagnose:** If `awk` prints nothing for `Truck`, the word is spelled with another case or you used single `=` instead of `==`. If the total is `0`, the file `invoices` is missing or empty; rebuild it with the `cat Invoices/* | sort > invoices` line.

**Reset:** `rm -f ~/practice/passwd.txt`.

**Check:** What does `9200` add up? Answer: every price in `invoices`, the three groups together: Combine 4400, Tractor 3300 and Truck 1500, so 9200. Evidence: the three totals in your log.

**Covers:** C-Step04-084..C-Step04-093

## Unit U-Step05: Standard Input and the Pipe {#u-step05}

**Book:** *Ten Steps to Linux Survival*, [“Just a Series of Pipes”](../../Step05.md#just-a-series-of-pipes)

**Objective:** Show that `cat` with no file reads what you type, and that the same text arrives from a here-string or a pipe.

**Lab:** Directory: `~/practice`.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell search
```

*Container Bash:*

```sh
cd ~/practice
```

**Predict:** `cat` with no file name reads from the keyboard (standard input) and writes to the screen (standard output). If you type two lines and then press Ctrl-D, how many times will each line appear on the screen?

**Trace:** C-Step05-001. This one is typed by hand, with the keys shown. Type `cat` and press Enter. The cursor waits on an empty line. Type the first line and press Enter, type the second line and press Enter, then press Ctrl-D alone on an empty line.

*Container Bash:*

```sh
cat
This shows reading from stdin
and writing to stdout.
```

After the Ctrl-D the prompt comes back. The screen showed:

*Output:*

```text
This shows reading from stdin
This shows reading from stdin
and writing to stdout.
and writing to stdout.
```

Each line is on the screen twice. The first copy is your own typing, shown by the terminal. The second copy is what `cat` wrote to standard output. To see that `cat` ended cleanly, type `echo $?` (the status is `0`).

**Vary:** The same text without a keyboard (C-Step05-002..C-Step05-004):

*Container Bash:*

```sh
cat <<< "This shows reading from stdin"
printf '%s\n' 'first line' 'second line' | cat
printf '%s\n' 'other words' | cat
```

**Expect:**

*Output:*

```text
This shows reading from stdin
first line
second line
other words
```

Each line appears once: there is no typing that the terminal can echo, only the output of `cat`.

**Diagnose:** If the prompt does not return after you type your lines, you did not send end of input: press Ctrl-D on an empty line (at the start of a line, not after text). Ctrl-C also stops `cat`, but without the clean status 0.

**Reset:** Type `exit` and start the container again, or just press Ctrl-C.

**Check:** Why did the pipe version print each line once and the keyboard version twice? Answer: with the pipe, the text does not come from the terminal, so the terminal has nothing to echo. Evidence: your prediction (how many times) and the screen you saw.

**Covers:** C-Step05-001..C-Step05-004

## Unit U-Step05-redirect: Where Output Goes {#u-step05-redirect}

**Book:** *Ten Steps to Linux Survival*, [All Magic is Redirection](../../Step05.md#all-magic-is-redirection)

**Objective:** Tell the two output streams apart. Say, for each redirection, what reaches the screen, what lands in which file, and where error messages go.

**Lab:** Directory: `~/practice/data`. It holds three files and a folder. Running `cat` on a folder gives error messages, which makes the two streams easy to see.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell search
```

*Container Bash:*

```sh
cd ~/practice
echo Hello, world > hw
ls -l hw
cat hw
echo Hello again > hw; cat hw
echo Hello, world > hw
cat < hw
mkdir data && cd data
echo This is a > a
echo This is b > b
echo This is c > c
mkdir d
echo This is e > d/e
```

*Output:*

```text
-rw-r--r-- 1 learner learner 13 Dec  2 14:07 hw
Hello, world
Hello again
Hello, world
```

(The date in the `ls -l` line will differ.) The first `cat hw` prints the file, `> hw` the second time replaced it, and the last `cat < hw` reads the file through standard input. (C-Step05-005..C-Step05-010 and C-Step05-017. The `ls -l` line, C-Step05-006, shows the file with size 13: twelve characters and the line end.)

**Predict:** This is the main exercise. The command `find . -exec cat \{\} \;` runs `cat` on `.`, on `./a`, `./b`, `./c`, on the folder `./d` and on `./d/e`. Two of those are folders. Every `cat` of a folder writes an error message (`cat: ...: Is a directory`) on the *error stream* (stream 2). The file contents go to the *output stream* (stream 1). Fill in this table before you run anything:

| Command | On the screen | In the file |
| --- | --- | --- |
| `find . -exec cat \{\} \;` | ? | no file |
| `... 2>/dev/null` | ? | no file |
| `... 2>/tmp/finderrors.log` | ? | ? |
| `... >/tmp/find.log 2>&1` | ? | ? |
| `... >/tmp/find.log` | ? | ? |

**Trace:** C-Step05-016..C-Step05-023 here, the rest in the variation below.

*Container Bash:*

```sh
find . -exec cat \{\} \;
find . -exec cat \{\} \; 2>/dev/null | sort
find . -type f -exec cat \{\} \;
find . -exec cat \{\} \; 2>/tmp/finderrors.log
cat /tmp/finderrors.log
```

*Output:*

```text
cat: .: Is a directory
This is b
cat: ./d: Is a directory
This is e
This is a
This is c
This is a
This is b
This is c
This is e
This is b
This is e
This is a
This is c
This is b
This is e
This is a
This is c
cat: .: Is a directory
cat: ./d: Is a directory
```

Read it in blocks. The first command shows both streams, mixed, in the order `find` visits things (yours can differ). With `2>/dev/null` the errors are thrown away and only the four texts remain. With `-type f` there are no folders, so there are no errors at all. With `2>/tmp/finderrors.log` the screen shows only the four texts and the two errors are in the file, which `cat` then prints.

**Vary:** Errors to a file in the folder above and sorted output (C-Step05-022, C-Step05-023), both streams to one file, to two files, and `>` against `>>` (C-Step05-024..C-Step05-034):

*Container Bash:*

```sh
find . -exec cat \{\} \; 2>../finderrors.log | sort
sort ../finderrors.log
find . -exec cat \{\} \; >/tmp/find.log 2>&1
cat /tmp/find.log
find . -exec cat \{\} \; >../out.log 2>../err.log
grep -c 'Is a directory' ../out.log ../err.log
find . -exec cat \{\} \; >/tmp/find.log
wc -l < /tmp/find.log
find . -exec cat \{\} \; >>/tmp/find.log
wc -l < /tmp/find.log
```

**Expect:** The `2>../finderrors.log | sort` command prints only the four texts, sorted (`This is a`, `This is b`, `This is c`, `This is e`); the next `sort` prints the two error lines from the file (here `./d` sorts before `.`; your locale may order them the other way). The `cat /tmp/find.log` prints all six lines (four texts and two errors) in one file, because `2>&1` sent stream 2 to the same place as stream 1. The `grep -c` prints `../out.log:0` and `../err.log:2`: the errors went to `err.log`, none to `out.log`. The `>` form shows the two errors on the screen (they were not redirected) and `wc -l` prints `4`. With `>>` the same lines are added to the file, the errors show on the screen again, and `wc -l` prints `8`.

*Output:*

```text
This is a
This is b
This is c
This is e
cat: ./d: Is a directory
cat: .: Is a directory
cat: .: Is a directory
This is b
cat: ./d: Is a directory
This is e
This is a
This is c
../out.log:0
../err.log:2
cat: .: Is a directory
cat: ./d: Is a directory
4
cat: .: Is a directory
cat: ./d: Is a directory
8
```

**Diagnose:** If the file has fewer lines than you expect, check the order `>file 2>&1` (put `2>&1` after the `>file`). If your errors appear on the screen when you expected them in a file, the `2>` is missing or has a space in a wrong place. If `mkdir data` says the folder exists, you ran this before: `cd ~/practice && rm -rf data` first.

**Reset:** `cd ~/practice && rm -rf data hw ../out.log ../err.log ../find.log ../finderrors.log /tmp/find.log /tmp/finderrors.log`, or `lab reset`.

**Check:** After `find . -exec cat \{\} \; >/tmp/find.log`, what is on the screen and what is in the file? Answer: the screen shows the two error lines (stream 2 is not redirected); the file holds the four texts (stream 1). Evidence: your filled-in table, with the real result of each row next to your guess.

**Covers:** C-Step05-005..C-Step05-034

## Unit U-Step05-append: Replace or Append {#u-step05-append}

**Book:** *Ten Steps to Linux Survival*, [All Magic is Redirection](../../Step05.md#all-magic-is-redirection)

**Objective:** Show by counting lines that `>` replaces a file and `>>` adds to it.

**Lab:** Directory: `~/practice/scratch`. Use an empty folder, so that other files called `a` and `b` in your practice folders do not match.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell search
```

*Container Bash:*

```sh
cd ~/practice
mkdir scratch && cd scratch
echo This is a > a
echo This is b > b
```

**Predict:** The command below writes two lines to `find.log`. You run it twice with `>`, then once with `>>`. Write down the line count after each step.

**Trace:** C-Step05-055, C-Step05-035..C-Step05-040.

*Container Bash:*

```sh
find . -type f -name '[ab]' -exec cat \{\} \; >find.log
find . -type f -name '[ab]' -exec cat \{\} \; >find.log
wc -l < find.log
find . -type f -name '[ab]' -exec cat \{\} \; >>find.log
wc -l < find.log
```

*Output:*

```text
2
4
```

**Vary:** Run the `>>` command once more and count again.

*Container Bash:*

```sh
find . -type f -name '[ab]' -exec cat \{\} \; >>find.log
wc -l < find.log
```

**Expect:** `6`. Each `>>` adds two lines; a single `>` would have gone back to `2`.

**Diagnose:** If you get `4` after the two `>` runs, a third file matching `[ab]` exists in the folder; you are not in an empty `scratch`. If `find` also lists `./find.log` as a match, that is only the log's name; the pattern `[ab]` matches names of one letter, `a` or `b`.

**Reset:** `cd ~/practice && rm -rf scratch`.

**Check:** What is the difference between `>` and `>>`? Answer: `>` empties the file first (replace); `>>` keeps it and adds to the end (append). Evidence: your three line counts.

**Covers:** C-Step05-035..C-Step05-040, C-Step05-055

## Unit U-Step05-pipeline: Pipelines and tee {#u-step05-pipeline}

**Book:** *Ten Steps to Linux Survival*, [Everyone Line Up](../../Step05.md#everyone-line-up)

**Objective:** Chain commands with `|`, feed a loop from a pipe, and use `tee` to keep a copy of what flows through.

**Lab:** Directory: `~/practice/scratch`.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell search
```

*Container Bash:*

```sh
cd ~/practice
lab prepare search scratch
cd scratch
printf '%s\n' 'dir\one' > a.txt
printf '%s\n' 'dir\two' > b.txt
printf '%s\n' '#!/bin/bash' 'echo "mycmd got: $1"' > mycmd
chmod u+x mycmd
```

**Predict:** `tr '\\' '/'` turns every backslash into a slash. The pipeline below reads the two files, turns the slashes, and runs `./mycmd` on each line. Write down the two lines that `mycmd` will print.

**Trace:** C-Step05-041..C-Step05-048.

*Container Bash:*

```sh
cat *.txt
cat *.txt | tr '\\' '/'
cat *.txt | tr '\\' '/' | while read line ; do ./mycmd "$line" ; done
```

*Output:*

```text
dir\one
dir\two
dir/one
dir/two
mycmd got: dir/one
mycmd got: dir/two
```

Each command adds one stage. `|` connects the output of the left command to the input of the right one.

**Vary:** `tee` writes to a file and also passes the text on (C-Step05-049..C-Step05-054):

*Container Bash:*

```sh
mkdir -p x/y
touch error.log x/error.log x/y/error.log
find . -name error.log | tee errorlogs.txt
find . -name error.log | sort | tee errorlogs.txt
cat errorlogs.txt
find . -name error.log | tee > errorlogs.txt
echo status=$?
cat errorlogs.txt
```

**Expect:** The first `find ... | tee` prints the three names on the screen and writes them to `errorlogs.txt`. With `sort` in the middle the names come out in order: `./error.log`, `./x/error.log`, `./x/y/error.log`. The last form prints nothing on the screen: `tee` with no file name copies its input to standard output, and `> errorlogs.txt` sent that standard output into the file. The status is 0 and the file has the three names.

*Output:*

```text
./error.log
./x/error.log
./x/y/error.log
status=0
```

(This is the `sort | tee` result plus the status line of the last form.)

**Diagnose:** If `./mycmd` says `Permission denied`, the `chmod u+x mycmd` line was missed. If `mycmd` prints a backslash line, the `tr` quoting is wrong: the two backslashes must stay inside single quotes. If the pipeline gives more lines than two, other `.txt` files are in the folder (for example `passwd.txt` from an earlier unit); you are not in `scratch`.

**Reset:** `cd ~/practice && rm -rf scratch`.

**Check:** What does `cat *.txt | tr '\\' '/'` print for the two files? Answer: `dir/one` and `dir/two`. Evidence: your prediction of the two `mycmd` lines next to the real ones.

**Covers:** C-Step05-041..C-Step05-054
