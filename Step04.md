
# Grokking `grep`

***And probably gawking at `awk` while we are at it, which means regular expressions, too. Now we
have two problems.***

> *"Some people, when confronted with a problem, think 'I know, I'll use regular expressions.'
> Now they have two problems."* - Jamie Zawinski 

If the `find` command is useful for finding file system entries based on their attributes, the
[`grep`](http://linux.die.net/man/1/grep) command is good for finding files whose ***contents***
match a [regular expression](https://en.wikipedia.org/wiki/Regular_expression).
You already know a close cousin of a regular expression, the wildcard `*` character from the
`CMD.EXE` prompt and Windows Explorer. It means "match zero or more characters." But a wildcard
(a shell "glob") is not a regular expression: the shell expands it into file names before the
command even starts. Inside a regular expression the `*` means something different: "zero or more
of the item just before it." We'll cover more on regular expressions, or "regexes," in a moment.
\drfnd{grep}{search files}
\drshl{CMD.EXE}
\index{*@\texttt{*} (match zero or more characters)}
\index{regular expressions}

First, an example of `grep`, showing all files in a directory with the pattern "is" in them:

\drcap{\texttt{grep} example}
```bash
~ $ touch a b c
~ $ echo This sequence of characters is called a \"string\". > d
~ $ cat d
This sequence of characters is called a "string".
~ $ ls
a  b  c  d
~ $ grep is *
d:This sequence of characters is called a "string".
```

In that example the shell, not `grep`, turned `*` into `a b c d`. **Try it:** run the example in
your practice directory, then compare a wildcard with a regex `*` on two small inputs:

```bash
$ bash exercises/linux/workspace.sh start
$ cd "$(bash exercises/linux/workspace.sh path)"
$ mkdir grepdemo && cd grepdemo
$ touch a b c
$ echo This sequence of characters is called a \"string\". > d
$ grep is *
$ touch cat cart
$ ls ca*t
$ echo cart | grep -c 'ca*t'
$ echo caat | grep -c 'ca*t'
```

Check: `grep is *` prints only the line from `d`, with the file name in front. `ls ca*t` lists
`cart` and `cat`, because the wildcard `*` stands for any characters, including the `r`. The regex
`ca*t` does not match `cart` (the count is `0`), but matches `caat` (the count is `1`), because
the regex `*` repeats only the `a`. Variation: run `echo ca*t` and then `echo 'ca*t'` and see
what the quotes change. Then run `cd ..` to return to the practice directory.

## Expressing Yourself Regularly{.unnumbered}

So what are "regular expressions?" Simply, they are patterns for matching "strings," which are
sequences of "characters," e.g.:
\index{regular expressions}

\drcap{A string}
```bash
This sequence of characters is called a "string".
```

That is a string. So is, "That is a string." And "That" and "T" and so on. ***In general*** (with
many exceptions), the UNIX world view is that everything is composed of text (or "strings"), and
that creating, changing, finding and passing around text is the primary mode of operation.

In the `grep` example, we can see a regular expression can be as simple as "is". It can also be as
complicated as:

\drcap{Complex regular expression}
```bash
(?bhttp://[-A-Za-z0-9+&@#/%?=~_()|!:,.;]*[-A-Za-z0-9+&@f
```

That shows at least one attempt at being [a very complete parser of valid HTTP
URLs](http://blog.codinghorror.com/the-problem-with-urls/). Wow! What ***is*** all that? Now you
see why you have two problems. Even if you get that all figured out, or if you actually sit and
create something like that from scratch yourself (and it works!), imagine coming back six months
later and trying to decipher it again.

There are literally [whole web sites](http://www.regular-expressions.info/) and books just on
regular expressions. With variations they are used in all "UNIX" shells, Perl, Python, Javascript,
Java, C# and more. So obviously (a) they are really useful, and (b) we're not going to cover all of
regexes here.

There are so many things you can do, the only thing to remember is "regular expressions" when you
think "I need to find things based on a pattern" and then research what it will take to define the
pattern you want.

In the mean time, following are a few ***simple*** regex examples. Consider the file `invoices`:

\drcap{Invoices file}
```bash
~ $ cat invoices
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

**Try it:** The practice directory has an `Invoices` folder with three files, not one `invoices`
file. Join them into one sorted file, then look at it:

```bash
$ cd "$(bash exercises/linux/workspace.sh path)"
$ cat Invoices/* | sort > invoices
$ cat invoices
```

Check: `cat invoices` prints the 11 lines above. Variation: run `wc -l invoices`, which should
print `11 invoices`. Stay here for the next exercises.

Let's find all lines with "tractor":

\drcap{Trying to find tractors}
```bash
~ $ grep tractor invoices
```

Huh, nothing was found. But this is UNIX-land, so we know it is sensitive - about case anyway:

\drcap{Trying to find tractors, part two}
```bash
~ $ grep Tractor invoices
Tractor brakes  300
Tractor motor   1000
Tractor tires   2000
```

Or we could just tell `grep` we are insensitive (to case, anyway):

\drcap{Let's be insensitive}
```bash
~ $ grep -i tractor invoices
Tractor brakes  300
Tractor motor   1000
Tractor tires   2000
```

And just to remind you about long-style parameters:

\drcap{Spelling out our insensitivity}
```bash
~ $ grep --ignore-case tractor invoices
Tractor brakes  300
Tractor motor   1000
Tractor tires   2000
```

But what ***lines*** are those on?

\drcap{Print the line numbers of matches}
```bash
~ $ grep -i -n tractor invoices
4:Tractor brakes  300
5:Tractor motor   1000
6:Tractor tires   2000
```

**Try it:** Run the searches from this section on your `invoices` file:

```bash
$ grep tractor invoices
$ grep Tractor invoices
$ grep -i tractor invoices
$ grep --ignore-case tractor invoices
$ grep -i -n tractor invoices
```

Check: the first search prints nothing, and the others print the three `Tractor` lines. The
last one puts `4:`, `5:` and `6:` in front, because the tractor lines are lines 4 to 6 of the
sorted file. Variation: use `grep -i -c tractor invoices` to count the matches instead (`3`).

To get more complicated, we can pass the `-E` parameter (for *extended* regular expressions) and
start doing some really fun stuff. Let's look for lines with either "Tractor" or "Truck":

\drcap{Extended regular expressions}
```bash
~ $ grep -E "Tractor|Truck" invoices
Tractor brakes  300
Tractor motor   1000
Tractor tires   2000
Truck   brakes  200
Truck   tires   400
Truck   tires   400
Truck   tires   400
Truck   winch   100
```

For me, the following keep coming up when using regular expressions:

* **`one|other`** - find `one` pattern or the `other`.
\index{*@\texttt{"|} (match zero or more characters)}
\index{regular expressions!\texttt{"|} (or)}

* **`^`** - pattern for the beginning of a line.
\index{*@\texttt{\^{}} (beginning of line)}
\index{regular expressions!\texttt{\^{}} (beginning of line)}

* **`$`** - pattern for the end of a line.
\index{*@\texttt{\$} (end of line)}
\index{regular expressions!\texttt{\$} (end of line)}

* **`?`** - match zero or one of the item before it. (The wildcard `?` of the shell is different:
  it matches exactly one character. The regex `.` matches any one character.)
\index{*@\texttt{?} (match one character)}
\index{regular expressions!\texttt{?} (match one character)}

* **`*`** - match zero or more of the item before it.
\index{*@\texttt{*} (match zero or more characters)}
\index{regular expressions!\texttt{*} (match zero or more characters)}

* **`+`** - match one or more of the item before it.
\index{*@\texttt{+} (match one or more characters)}
\index{regular expressions!\texttt{+} (match one or more characters)}

* **`[A-Z]`** - match any character in a range (in this case any uppercase Latin alphabetic
character).
\index{*@\texttt{[A-Z]} (match a character in range)}
\index{regular expressions!\texttt{[A-Z]} (match a character in range)}

* **`[ny]`** - match one character or another (such as `n` or `y` here). Inside brackets the `|`
  is just a plain character, so write `[ny]`, not `[n|y]`.
\index{*@\texttt{[n"|y]} (match one character or other)}
\index{regular expressions!\texttt{[n"|y]} (match one character or other)}

For example, to find the lines that end in `400`:

\drcap{Find lines ending with 400}
```bash
~ $ grep -E "400$" invoices
Combine brakes  400
Truck   tires   400
Truck   tires   400
Truck   tires   400
```

**Try it:** Run the searches from this section on your `invoices` file:

```bash
$ grep -E "Tractor|Truck" invoices
$ grep -E "400$" invoices
$ grep -E "^Truck" invoices
$ grep -c -E "^Truck.*400$" invoices
```

Check: the first search prints the eight `Tractor` and `Truck` lines. The second prints the four
lines that end in `400`. The last counts `3`, the Truck lines that start with `Truck` and end
in `400`. Variation: change `400$` to `00$` and count the lines with `-c` (all `11` end in `00`). Then use `grep -E "[ny]" invoices`
and note that `[ny]` matches any line with an `n` or a `y`. (The first edition of this example used
`^*400$`; the `*` after `^` does nothing useful, so `400$` says what was meant.)

## Groveling With `grep`{.unnumbered}

To recursively find all files that contain the string "pdfinfo":

\drcap{Recursive \texttt{grep}}
```bash
~ $ grep -R -i pdfinfo *
./FileCheckers/otschecker:# pdfinfo, too. If pdfinfo thinks it's junk, ...
./FileCheckers/otschecker:        pdfinfo=`pdfinfo -opw foo "$1" 2>&1 1...
./FileCheckers/otschecker:        if [ $rc != 0 -a "$pdfinfo" != "Comma...
./FileCheckers/pdfchecker:        # pdfinfo, too. If pdfinfo thinks it'...
./FileCheckers/pdfchecker:                pdfinfo=`pdfinfo "$1" > /dev/...
./FileCheckers/pdfpwdchecker:# pdfinfo, too. If pdfinfo thinks it's jun...
./FileCheckers/pdfpwdchecker:        pdfinfo=`pdfinfo -opw foo "$1" 2>&...
./FileCheckers/pdfpwdchecker:        if [ $rc != 0 -a "$pdfinfo" = "Com...
./FileCheckers/README.md:* ***[pdfinfo(1)](http://linux.die.net/man/1/p...
```

**Try it:** Make a small tree with a few `pdfinfo` lines, then search it:

```bash
$ cd "$(bash exercises/linux/workspace.sh path)"
$ mkdir -p FileCheckers
$ echo '# pdfinfo, too. If pdfinfo thinks it is junk' > FileCheckers/otschecker
$ echo 'pdfinfo=`pdfinfo "$1"`' > FileCheckers/pdfchecker
$ echo 'nothing to see' > FileCheckers/README.md
$ grep -R -i pdfinfo *
```

Check: you see lines from `FileCheckers/otschecker` and `FileCheckers/pdfchecker`, each with its
file name in front, and none from `README.md`. With `*`, the names start with `FileCheckers/`;
the `./` prefix in the output above appears when you search `.` instead (`grep -R -i pdfinfo .`).
Variation: add `-l` to list only the names of the files.

The above is functionally equivalent but ***much*** quicker than:

\drcap{Recursive \texttt{grep} is faster than \texttt{find ... -exec grep}}
```bash
~ $ find . -type f -exec grep -H -i pdfinfo \{\} \; 
```

**Try it:** Run it in the tree you just made, and compare it with `grep -R`:

```bash
$ find FileCheckers -type f -exec grep -H -i pdfinfo \{\} \;
$ diff <(find FileCheckers -type f -exec grep -H -i pdfinfo \{\} \; | sort) \
    <(grep -R -i pdfinfo FileCheckers | sort)
```

Check: the first command prints the same `file:line` hits as `grep -R`, and `diff` prints nothing,
because both ways find the same lines. Variation: add `-l` to the `grep` in the `find` line to
list only file names.

**Note:** In general, if a command has its own "recursive" option (such as `-R` with `grep`), it is
quicker to use that rather than to invoke the command repeatedly using `find` instead.
\drfnd{find}{find files}

However, sometimes you can use `find` to filter down files to be checked before having `grep` read
through them, and have that result in much quicker results.

For example, if you only wanted to check files that contain "pdfinfo" that have been created or
modified since the last time you checked, it ***could be*** quicker to run something like:

\drcap{A better example of when to use \texttt{find ... -exec grep}}
```bash
~ $ find . ! -name pdfinfo.log -newer pdfinfo.log -type f -exec grep -H \
    -i pdfinfo \{\} \; >> pdfinfo.log
```

**Correction:** the shell creates (or empties) the file named after `>` ***before*** `find` starts.
With `>`, the log is always newer than every file, so `-newer pdfinfo.log` finds nothing and the
old results are lost. Appending with `>>` leaves the log's time alone until `grep` writes to it.
Also, `-newer` needs a log that already exists, so make the first log without `-newer`:

```bash
~ $ find . ! -name pdfinfo.log -type f -exec grep -H -i pdfinfo \{\} \; > pdfinfo.log
```

**Try it:** Use the `FileCheckers` tree again. Make the first log, change one file, then update
the log:

```bash
$ cd "$(bash exercises/linux/workspace.sh path)"
$ find . ! -name pdfinfo.log -type f -exec grep -H -i pdfinfo \{\} \; > pdfinfo.log
$ cat pdfinfo.log
$ sleep 1
$ echo 'one more pdfinfo line' > FileCheckers/newchecker
$ find . ! -name pdfinfo.log -newer pdfinfo.log -type f -exec grep -H \
    -i pdfinfo \{\} \; >> pdfinfo.log
$ cat pdfinfo.log
```

Check: the first `cat` shows the lines of `otschecker` and `pdfchecker`. After the update the log
has one more line, from `FileCheckers/newchecker`, and the older files were skipped, so their
lines are not repeated. Variation: change `>>` to `>` in the second `find` and run it again.
The log is now empty, which is the problem described above.

This says to ignore files named `pdfinfo.log` (`! -name pdfinfo.log`) and otherwise look for files
(`-type f`) containing "pdfinfo" (`-exec grep -H -i pdfinfo`) that haven't been checked since the
last time `pdfinfo.log` was modified (`-newer pdfinfo.log`). In my tests the first run (which
initially creates the `pdfinfo.log` file) ran in 30 seconds but subsequents runs took just a few
seconds. This was because the number of files to be searched through all directories was big enough
it paid to pre-filter the results with `find` before handing them to `grep`.

## Gawking at `awk`{.unnumbered}

I don't have much to say about [`awk`](http://linux.die.net/man/1/awk) other than:
\drscr{awk}

1. It is named after its three authors, [Aho, Weinberger and
Kernighan](https://en.wikipedia.org/wiki/AWK), all three of whom are computer science greats from
Bell Labs. The GNU version is called `gawk`, of course!

2. It is a "data driven scripting language." That's a fancy way of saying it was written
specifically with slicing and dicing text in mind.

3. It generally is broken out when the typical "UNIX" commands and shell features like pipes and
redirection aren't enough.

4. Usually, if I start thinking of `awk`, I start thinking of a way to program the answer in
another language such as Python, or reframe the question to get an answer not requiring `awk`.

That said, it is a powerful knife in the tool belt, and you should be aware it exists. If you are
searching the internet and find an answer using `awk` that you can ***quickly*** adapt to your
needs, use it.

To whet your taste, here is the type of "one-liner" for which `awk` is famous, in this case
[formatting and printing a report on user
ids](http://www.ibm.com/developerworks/library/l-awk1/) from `/etc/passwd`:

\drcap{awk example}
```bash
~ $ awk -F":" '{ print "username: " $1 "\t\tuid:" $3 }' /etc/passwd
username: root      uid:0
username: daemon    uid:1
username: bin       uid:2
username: sys       uid:3
username: sync      uid:4
username: games     uid:5
username: man       uid:6
username: lp        uid:7
username: mail      uid:8
username: news      uid:9
username: uucp      uid:10
...and so on...
```

**Try it:** To keep your real `/etc/passwd` out of the exercise, make a small passwd-style file
of your own. Then run the one-liner on it, and use `awk` to add up the `invoices` file:

```bash
$ cd "$(bash exercises/linux/workspace.sh path)"
$ printf 'root:x:0:0:root:/root:/bin/bash\ndaemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin\n' > passwd.txt
$ awk -F":" '{ print "username: " $1 "\t\tuid:" $3 }' passwd.txt
$ awk '{ total += $3 } END { print total }' invoices
$ awk '$1 == "Truck" { total += $3 } END { print total }' invoices
```

Check: the first `awk` prints `username: root` and `username: daemon`, each followed by its uid
(`0` and `1`). The second prints `9200`, the sum of the last column of all 11 lines (trucks 1500,
combines 4400, tractors 3300). The third prints `1500`, the Truck lines only. Variation: replace
`Truck` with `Tractor` and check that the total is `3300`. Run the first `awk` on `/etc/passwd`
to see the real thing.
