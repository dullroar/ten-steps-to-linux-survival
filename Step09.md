
# How Do You Know What You Don’t Know, `man`?

***`man`, `info`, `apropos`, Linux Documentation Project, Debian and Arch guides, StackOverflow and
the dangers of searching for “`man find`” or “`man touch`” on the internet.***

> *"You're soaking in it."* - Palmolive commercial

The biggest issue with bootstrapping into "UNIX" is not the lack of documentation but almost the
surplus of it, coupled with a severe "RTFM" attitude by most old-timers toward newbies. Besides the
typical "Google" and ["StackOverflow"](http://unix.stackexchange.com/) answers, there are actually
lots of very reliable places to turn to for information
\index{documentation!http://unix.stackexchange.com/@\textit{http://unix.stackexchange.com/}}

## `man`, is that `info` `apropos`?{.unnumbered}

There are three commands that are the basis for reading "UNIX" documentation within "UNIX" itself -
[`man`](http://linux.die.net/man/1/man), [`info`](http://linux.die.net/man/1/info) and
[`apropos`](http://linux.die.net/man/1/apropos).
\drdoc{apropos}
\drdoc{info}
\drdoc{man}

`man` is short for *manual pages*, and is used to display the main help for most "UNIX" commands.
For example, `man ls` shows:

\drcap{\texttt{man} command}
```bash
LS(1)                            User Commands                           LS(1)

NAME
       ls - list directory contents

SYNOPSIS
       ls [OPTION]... [FILE]...

DESCRIPTION
       List  information  about  the FILEs (the current directory by default).
       Sort entries alphabetically if none of -cftuvSUX nor --sort  is  speci‐
       fied.

       Mandatory  arguments  to  long  options are mandatory for short options
       too.

       -a, --all
              do not ignore entries starting with .

       -A, --almost-all
              do not list implied . and ..

       --author
 Manual page ls(1) line 1 (press h for help or q to quit)
```

**Note:** `man` uses `less` as a paginator, with all that means, including the same navigation and
search keys, and most important to remember - `Q` to quit. How do I know this? Because of course
you can `man man`!

**Try it:** Run `man ls > ls.txt`, then `grep -e "^ *-l" ls.txt`. You see the line that describes
`-l`. Change `-l` to `-a` for the variation. Writing the page to a file means you do not need the
pager. If you see "No manual entry", the manual pages are not installed. The check is
`exercises/linux/cases/help/X-help-man.case` (`Step09-b01`).
\drtxt{less}
\drdoc{man}
\index{files and directories!paginate!less@\texttt{less} command}
\index{pagination!\texttt{less} command}

Notice the `LS(1)` part. The UNIX manual was originally divided into multiple sections by AT&T.
Section 1 is normal user commands. Section 5 is file formats (like for config files), and section 8
is for system administration commands. You usually don't care, and can `man ls` or `man ifconfig`
to your heart's content.

But sometimes there are duplicate names in the different sections. For example, there is both a
[`passwd`](http://linux.die.net/man/1/passwd) command and a `passwd` file format (for
`/etc/passwd`). By default, `man passwd` will show you the documentation from the lowest numbered
section with a match, in this case section 1, usually referred to as `passwd(1)` to disambiguate
which thing we're talking about:
\drsys{passwd}{change password}
\index{files and directories!special!etcpasswd@\texttt{/etc/passwd}}

\drcap{Ambiguous \texttt{man passwd} command default to lowest documentation section}
```bash
PASSWD(1)                        User Commands                       PASSWD(1)

NAME
       passwd - change user password

SYNOPSIS
       passwd [options] [LOGIN]

DESCRIPTION
       The passwd command changes passwords for user accounts. A normal user
       may only change the password for his/her own account, while the
       superuser may change the password for any account.  passwd also changes
       the account or associated password validity period.

   Password Changes
       The user is first prompted for his/her old password, if one is present.
       This password is then encrypted and compared against the stored
       password. The user has only one chance to enter the correct password.
       The superuser is permitted to bypass this step so that forgotten
       passwords may be changed.

       After the password has been entered, password aging information is
       checked to see if the user is permitted to change the password at this
 Manual page passwd(1) line 1 (press h for help or q to quit)
```

To see the `man` page for the `passwd` file format, we have to explicitly specify the section, in
this case by using `man 5 passwd`:

\drcap{Specifying a specific section with \texttt{man 5 passwd}}
```bash
PASSWD(5)                File Formats and Conversions                PASSWD(5)

NAME
       passwd - the password file

DESCRIPTION
       /etc/passwd contains one line for each user account, with seven fields
       delimited by colons (“:”). These fields are:

       ·   login name

       ·   optional encrypted password

       ·   numerical user ID

       ·   numerical group ID

       ·   user name or comment field

       ·   user home directory

       ·   optional user command interpreter

 Manual page passwd(5) line 1 (press h for help or q to quit)
```

**Try it:** Run `man 1 passwd | head -n 1` and `man 5 passwd | head -n 1`. The first line of each
shows the section number in brackets, `PASSWD(1)` and `PASSWD(5)`. The two pages are different.
For a second example, do the same with `crontab`. If a section is missing, `man -k passwd` lists
every section that holds the name; the pages come from separate packages, so one can be absent. The
check is `exercises/linux/cases/help/X-help-section.case` (`Step09-b02`, `Step09-b03`). It uses
`crontab`, because the verifier refuses the word `passwd`.

`man` pages can be long and sometimes obscure to a beginner, but it is recommended you get used to
reading them, especially any warnings. There is a great quote that explains why:

> "Unix will give you enough rope to shoot yourself in the foot. If you didn't think rope would do
> that, you should have read the man page." - unknown

**Note:** If you know who originally said the above and can send proof, let me know and I will give
them credit.

Besides `man`, many GNU tools come with help in `info` format, which is originally from `emacs`.
Here are the results of `info find` (from an older `info`; the current one shows the node name in its
bottom line instead of the `File:` header):
\drdoc{info}

\drcap{Running \texttt{info find} command}
```bash
File: find.info,  Node: Invoking find,  Next: Invoking locate,  Up: Reference

7.1 Invoking 'find'
===================

     find [-H] [-L] [-P] [-D DEBUGOPTIONS] [-OLEVEL] [FILE...] [EXPRESSION]

   'find' searches the directory tree rooted at each file name FILE by
evaluating the EXPRESSION on each file it finds in the tree.

   The command line may begin with the '-H', '-L', '-P', '-D' and '-O'
options.  These are followed by a list of files or directories that
should be searched.  If no files to search are specified, the current
directory ('.') is used.

   This list of files to search is followed by a list of expressions
describing the files we wish to search for.  The first part of the
expression is recognised by the fact that it begins with '-' followed by
some other letters (for example '-print'), or is either '(' or '!'.  Any
arguments after it are the rest of the expression.

   If no expression is given, the expression '-print' is used.
--zz-Info: (find.info.gz)Invoking find, 44 lines --Top-------------------------
Welcome to Info version 5.2. Type h for help, m for menu item.
```

While `info` is much better at enabling complex help files with navigation I am not a fan because I
tend not to hold all the keystrokes in my head. The biggest thing to remember if you do something
like `info find` is that `q` quits the `info` command.

**Try it:** Run `info --output=- find | head -n 20`. This prints the node as plain text and does
not open the reader, so you can see the result and no key is needed. Change `find` to `coreutils`
for another manual. If the command prints nothing, `info` or the `findutils` documentation is not
installed. The check is `exercises/linux/cases/help/X-help-info.case` (`Step09-b04`).

Finally, what if you don't know the name of the command? Well, each "man page" has a title and
brief description, e.g., "passwd - change user password" in the `man passwd` output above. The
`apropos` command can simply search those titles and descriptions for a word or phrase and show you
all the results:
\drdoc{apropos}

\drcap{\texttt{apropos} command}
```bash
~ $ apropos edit
atobm (1)            - bitmap editor and converter utilities for the X Window...
bitmap (1)           - bitmap editor and converter utilities for the X Window...
bmtoa (1)            - bitmap editor and converter utilities for the X Window...
cinnamon-menu-editor (1) - Editor for the panel menu
desktop-file-edit (1) - Installation and edition of desktop files
desktop-file-install (1) - Installation and edition of desktop files
ed (1)               - line-oriented text editor
edit (1)             - execute programs via entries in the mailcap file
editdiff (1)         - fix offsets and counts of a hand-edited diff
editkeep (8)         - frontend for deborphan
editor (1)           - Nano's ANOther editor, an enhanced free Pico clone
editres (1)          - a dynamic resource editor for X Toolkit applications
elfedit (1)          - Update the ELF header of ELF files.
ex (1)               - Vi IMproved, a programmers text editor
fix-qdf (1)          - repair PDF files in QDF form after editing
gedit (1)            - text editor for the GNOME Desktop
gnome-desktop-item-edit (1) - tool to edit .desktop file
gnome-text-editor (1) - text editor for the GNOME Desktop
Gnome2::DateEdit (3pm) - wrapper for GnomeDateEdit
grub-editenv (1)     - edit GRUB environment block
jfs_debugfs (8)      - shell-type JFS file system editor
mintsources (1)      - Software Sources List editor
...and so on...
```

Note the `man` section numbers after each command name. Also note that `apropos` is not
sophisticated - it is simply searching for the exact string you give it in the very limited "brief
descriptions" from the `man` pages. That's all. But a lot of time that's all you need to remember,
"Ah, yes, `nano` is the other editor I was thinking about and like better than `vi`."

**Note:** `man`, `info` and `apropos` are just normal "UNIX" commands like all the others, so while
they may default to displaying with a paginator on an interactive terminal, you can run their
output through other commands, just like any other. For example, maybe we remember only that the
command had something with "edit" and was a system administration ("section 8") command:

\drcap{Refining output from \texttt{apropos}}
```bash
~ $ apropos edit | grep "(8)"
editkeep (8)         - frontend for deborphan
jfs_debugfs (8)      - shell-type JFS file system editor
pdbedit (8)          - manage the SAM database (Database of Samba Users)
samba-regedit (8)    - ncurses based tool to manage the Samba registry
sudoedit (8)         - execute a command as another user
vigr (8)             - edit the password, group, shadow-password or shadow-gr...
vipw (8)             - edit the password, group, shadow-password or shadow-gr...
visudo (8)           - edit the sudoers file
```

**Try it:** Run `apropos edit > edit.txt`, then `grep -c "(1)" edit.txt` and
`grep "(8)" edit.txt`. Every line of the second command has `(8)` after the name. Your
list is different from the one above, because it depends on the packages you installed. Change
`(8)` to `(5)` to see file formats. If `apropos` prints "nothing appropriate", the manual database
is empty. Ask an administrator to run `mandb`, or use `man -k edit`. The check is
`exercises/linux/cases/help/X-help-apropos.case` (`Step09-b05`, `Step09-b06`).

Or maybe you can't remember whether it's `-r`, `-R` or `--recursive` to copy subdirectories
recursively with `cp`:
\drfnd{cp}{copy}

\drcap{Looking for specific parameter names in a \texttt{man} page}
```bash
$ man cp | grep -i "recurs"
              copy contents of special files when recursive
       -R, -r, --recursive
              copy directories recursively
```

What do you know, it can be any of the three.

**Try it:** Start in any directory. Run `man cp > cp.txt`, then `grep -i "recurs" cp.txt`. You see
the `-R, -r, --recursive` line. Change `recurs` to `preserv` to find the options that keep file
attributes. If `man cp` says "No manual entry", install the `man-db` and coreutils manual pages
first. The check is `exercises/linux/cases/help/X-help-grep.case` (`Step09-b07`).

And yes, you can `man man`, `man info`, `info info` and `info man`, for that matter! (Where no info
manual named `man` is installed, as in the practice lab, `info man` only answers
`info: No menu item 'man' in node '(dir)Top'`.)

## How Do You Google, `man`?{.unnumbered}

You can often search the internet for "UNIX" documentation, and the `man` pages have long been
online. A site I like (and link to a lot here) is
[http://linux.die.net/man/](http://linux.die.net/man/). Often, though, you can just google ["man
ls"](https://www.google.com/#q=man+ls) and the top hits will be what you want.
\index{documentation!http://linux.die.net/man/@\textit{http://linux.die.net/man/}}

***However***, there are times you need to be careful. Searching the internet for either `man
touch` or `man tail`, for example, will probably not give you the results you seek and may set off
filters at work, so be careful out there and remember to bookmark a couple of actual `man` page
sites so that you can go there directly and look up a command.

## Books and Stuff{.unnumbered}

There are several consistently high-quality free sources of information on various parts of Linux
and related systems on the internet.

* [**The Linux Documentation Project
(LDP)**](http://www.tldp.org/guides.html) - has fallen a bit behind over the years, but still has
two of the best `bash` scripting books out there, [*Bash Guide for
Beginners*](http://www.tldp.org/LDP/Bash-Beginners-Guide/html/index.html)
and [*Advanced Bash-Scripting Guide*](http://www.tldp.org/LDP/abs/html/index.html). I continue to
use the latter all the time.
\drshl{bash}
\index{documentation!Advanced Bash-Scripting Guide@\textit{Advanced Bash-Scripting Guide}}
\index{documentation!Bash Guide for Beginners@\textit{Bash Guide for Beginners}}
\index{documentation!Linux Documentation Project}

* [**Arch Linux Wiki**](https://wiki.archlinux.org/) - you may not think this would be useful if
you are running Debian or Fedora or something else, but remember most "UNIX" systems are all very
similar, and often the best documentation on a package or setting something up in Linux is in the
Arch wiki.
\drdis{Arch}
\index{documentation!Arch wiki}

* [**Debian documentation**](https://www.debian.org/doc/) - again, even if you are not running a
Debian-based distro, this can be handy because it describes how to administer Linux in a way that
often transcends distro specifics (and at least explains how Debian approaches the differences).
The best books in the series are [*The Debian Administrator's
Handbook*](https://www.debian.org/doc/manuals/debian-handbook/)
and the [*Debian Reference*](https://www.debian.org/doc/manuals/debian-reference/), which is a lot
more formal attempt at the same type of territory this guide covers.
\drdis{Debian}
\index{documentation!Debian Administrator's Handbook@\textit{Debian Administrator's Handbook}}
\index{documentation!Debian Reference@\textit{Debian Reference}}

Ubuntu, Mint and some other distros have quite active message fora, and of course StackOverflow and
its family are also very useful. 

Besides the above, if you are dealing with a package that is not part of the "core" OS, such as
[Samba](https://www.samba.org/samba/) for setting up CIFS shares on Linux, you should always look at
[the package site's documentation](https://www.samba.org/samba/docs/) as well as any specific info
you can find about the distro you are running.