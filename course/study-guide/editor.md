# Editor: vi, nano and sed

This is part of *Ten Steps to Linux Survival Study Guide*. It goes with the chapter "vi" of *Ten Steps to Linux Survival* (the book). The route through all units is in *Ten Steps to Linux Survival Curriculum*: [curriculum](../curriculum.md).

## How to use this guide

Every unit has the same shape: **predict**, **run**, **observe**, **explain**. Write your prediction down before you run anything. Then run the steps, compare, and write one sentence that explains any difference.

*Host shell* blocks are typed on your own computer, in the book directory. *Container Bash* blocks are typed at the Bash prompt inside the practice container. Never type a `docker` command inside the container. Everything runs in a disposable container: it has no network, nothing from your computer is mounted, and `exit` throws it all away.

Start the container for this group from the host:

*Host shell:*

```sh
bash exercises/linux/env/docker.sh build
bash exercises/linux/env/docker.sh shell editor
```

The first line is needed only once. Inside, `lab prepare editor LESSON` writes the starting files of a unit into `~/practice`, and `lab reset` rebuilds `~/practice` from scratch.

### How key steps are printed

An editor does not show a command and an answer. It shows a screen that changes after each key. So a key trace is a table with one row for each step:

| Column | Meaning |
| --- | --- |
| Step | The number of the step. |
| You type | The key or keys of this step. They are written in `code`. `<Enter>` and `<Esc>` are the keys of those names; `<Up>` is the up arrow. Letters are case sensitive: `G` is Shift and g. |
| Mode | The mode you are in after the step. **Command mode** is where `vi` starts: keys are commands. **Insert mode** is where keys are typed into the text; the bottom line says `-- INSERT --`. |
| Screen after | What the screen shows. *Buffer* is the text of the file. *Bottom line* is the message line (the last line of the screen). *Cursor* is the pair line,column that `vi` prints at the right end of the bottom line. |

Text in quotes after the words Buffer, Bottom line or Cursor is screen text. Text in `code` in the "You type" column is what your fingers do. A step with several keys, such as `13|` (the keys `1`, `3` and `|`), is one command: nothing changes until its last key.

The traces were run on a real terminal 24 rows high and 80 columns wide, in the image you use, with the screen read after every step. The empty lines of the window below the text (they show `~`) are left out of the tables.

Things that may differ for you:

- `vi` here is Vim 9. It has no start-up file of its own. The messages quoted below (for example `E37`) are the ones of this image.
- `vi` remembers where you left a file, in `~/.viminfo`. If the cursor does not start on line 1 when you open a file again, type `rm -f ~/.viminfo` at the shell prompt and open the file again. The traces here were run that way.
- The cursor column after some keys depends on the text under it; the traces give the real numbers for the exact files of the unit. Times such as "0 seconds ago" in undo messages differ.
- If you type very fast right after a warning (the `W10` of the `view` unit), `vi` pauses about a second. Type slowly and watch the screen.

**Learning log.** For each unit, keep three lines in a text file: what you predicted, what the screen and the file showed, and one sentence that explains the difference (or "no difference"). The evidence line at the end of each unit says what to keep.

## Unit U-Step06: Save Your First File with vi {#u-step06}

**Book:** *Ten Steps to Linux Survival*, [vi](../../Step06.md#vi)

**Objective:** Open a new file in `vi`, type text, leave insert mode and save the file. Tell command mode from insert mode by looking at the bottom line.

**Lab:** Directory: `~/practice`. The file `insert.txt` does not exist yet.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell editor
```

*Container Bash:*

```sh
cd ~/practice
cat insert.txt
```

*Output:*

```text
cat: insert.txt: No such file or directory
```

**Predict:** `vi` starts in command mode. Write down: if you press `h` right at the start, will an `h` appear in the text? Then write down which key brings the cursor out of insert mode.

**Trace:** C-Step06-001. Type the first line at the shell prompt, then the steps of the table.

*Container Bash:*

```sh
vi insert.txt
```

| Step | You type | Mode | Screen after |
| --- | --- | --- | --- |
| 0 | `vi insert.txt` and `<Enter>` | command | Buffer: one empty line. Bottom line: `"insert.txt" [New]`. Cursor: `0,0-1`. |
| 1 | `i` | insert | Bottom line: `-- INSERT --`. Buffer: still empty. Cursor: `0,1`. |
| 2 | `hello` (five keys) | insert | Buffer: `hello`. Bottom line: `-- INSERT --`. Cursor: `1,6`. |
| 3 | `<Esc>` | command | Buffer: `hello`. Bottom line: empty (no `-- INSERT --`). Cursor: `1,5`, one step back, on the `o`. |
| 4 | `:wq` and `<Enter>` | shell | The editor screen is gone; the shell prompt is back. |

Now look at the file and the status of `vi`:

*Container Bash:*

```sh
cat insert.txt
echo rc=$?
```

*Output:*

```text
hello
rc=0
```

The `:` at step 4 opens the command line at the bottom of the screen. `w` writes the file and `q` quits. Because the file was new, `[New]` told you that nothing was on disk before.

**Vary:** Leave `vi` without changes. Make a file with a known content and open it (C-Step06-024, first half):

*Container Bash:*

```sh
lab prepare editor quit
vi q.txt
```

Then type `:q` and `<Enter>`.

**Expect:** The bottom line first shows `"q.txt" 1L, 5B` (one line, five bytes, which includes the line end), the buffer is `abcd`, and the cursor is `1,1`. After `:q<Enter>` you are at the shell prompt with no message, because nothing was changed. `echo rc=$?` prints `rc=0`.

**Diagnose:** If you press `h` or `hello` and nothing appears or the text jumps around, you are in command mode: press `i` first. If the screen is full of `~` signs and keys beep, press `<Esc>` once or twice and look at the bottom line. If `:wq` shows an error, read the bottom line; the next units explain the common ones. To leave any time without saving, type `<Esc>`, `:q!` and `<Enter>`.

**Reset:** `rm -f ~/practice/insert.txt`.

**Check:** After `hello`, which key did you press to get back to command mode, and how do you see that you are in it? Answer: `<Esc>`; the `-- INSERT --` on the bottom line is gone. Evidence: your log, with the cursor numbers you saw in steps 2 and 3.

**Covers:** C-Step06-001

## Unit U-Step06-command: Moving and Changing with Commands {#u-step06-command}

**Book:** *Ten Steps to Linux Survival*, [Command Me](../../Step06.md#command-me)

**Objective:** Use the commands `0`, `13|`, `dw`, `3dw`, `3rx`, `rw` and `cw` and say what each one does to the text and where the cursor ends up.

**Lab:** Directory: `~/practice`. The sentence file `word.txt` holds `This is a word and so is this.` The column of the `r` in "word" is 13.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell editor
```

*Container Bash:*

```sh
cd ~/practice
echo 'This is a word and so is this.' > word.txt
cat word.txt
```

**Predict:** `dw` means "delete word". If the cursor is on the `r` of "word" (column 13), write down what is left of the word. Then guess what `3dw` does next, and what `3rx` does to three characters.

**Trace:** C-Step06-008..C-Step06-016.

*Container Bash:*

```sh
vi word.txt
```

| Step | You type | Mode | Screen after |
| --- | --- | --- | --- |
| 0 | `vi word.txt` and `<Enter>` | command | Buffer: `This is a word and so is this.` Bottom line: `"word.txt" 1L, 31B`. Cursor: `1,1`. |
| 1 | `13|` (keys `1`, `3` and the pipe key `|`) | command | Cursor: `1,13`, on the `r` of "word". Buffer unchanged. |
| 2 | `dw` | command | Buffer: `This is a woand so is this.` Cursor stays `1,13`. |
| 3 | `3dw` | command | Buffer: `This is a wothis.` Cursor: `1,13`. |
| 4 | `3rx` | command | Buffer: `This is a woxxxs.` Cursor: `1,15`, on the last `x`. |
| 5 | `:wq` and `<Enter>` | shell | Back at the shell prompt. |

The cursor never moved to insert mode: all of these are commands.

*Container Bash:*

```sh
cat word.txt
```

*Output:*

```text
This is a woxxxs.
```

The Try it of the book stops after step 2 (the file then holds `This is a woand so is this.`, C-Step06-013 and C-Step06-014). The longer sequence is the variation in the book (C-Step06-015 and C-Step06-016).

**Vary:** Two more commands on fresh copies of the sentence (C-Step06-019..C-Step06-021). Prepare the files, then open each one:

*Container Bash:*

```sh
lab prepare editor words
vi rw.txt
```

| Step | You type | Mode | Screen after |
| --- | --- | --- | --- |
| 1 | `13|` | command | Cursor: `1,13`. |
| 2 | `rw` | command | Buffer: `This is a wowd and so is this.` One character was replaced, not the word. |
| 3 | `:wq` and `<Enter>` | shell | Back at the prompt. |

Then `vi cw.txt`, with `11|` (cursor `1,11`, the `w` of "word"), `cw` (insert mode; the buffer shows `This is a  and so is this.`, cursor `1,11`), `text` (buffer `This is a text and so is this.`, cursor `1,15`), `<Esc>` (command mode, cursor `1,14`) and `:wq<Enter>`. And `vi rx.txt` (the file holds `This is a wothis.`), with `13|` and `3rx`, which gives `This is a woxxxs.` with the cursor on `1,15`. The lab also runs the same two commands without a screen, in batch mode (C-Step06-017):

*Container Bash:*

```sh
echo 'This is a word and so is this.' > word.txt
printf '%s\n' 'normal! 13|dw' 'wq' | vim -u NONE -N -es word.txt
echo rc=$?
cat word.txt
```

**Expect:** After `rw` the file has `wowd`. The `cw` file holds `This is a text and so is this.`. The `rx.txt` file holds `This is a woxxxs.`. The batch run prints `rc=0` and `This is a woand so is this.`, the same as `13|` and `dw` on the screen.

**Diagnose:** If `13|` does nothing visible, the line is shorter than 13 columns or you are in insert mode (look for `-- INSERT --`; press `<Esc>`). If `dw` deletes the wrong word, the cursor was not on column 13: type `0` to go to the start and `13|` again. Look at the cursor numbers in the bottom right corner after every step.

**Reset:** `lab prepare editor words` and `echo 'This is a word and so is this.' > word.txt`.

**Check:** Why does `3dw` give `This is a wothis.` and not `This is a wo`? Answer: after `dw` the cursor sits on the `a` of `and`. `3dw` deletes three words from there: `and`, `so` and `is`. What is left is `This is a wo` and `this.`. Evidence: the three buffer lines of steps 2, 3 and 4 in your log.

**Covers:** C-Step06-002..C-Step06-021

## Unit U-Step06-quit: Quit, Save and Undo {#u-step06-quit}

**Book:** *Ten Steps to Linux Survival*, [Undo Me](../../Step06.md#undo-me)

**Objective:** Tell `:q`, `:q!`, `:w` and `:wq` apart. Read the refusal `E37`, undo changes with `u` and `3u`, and see how `view` protects a file.

**Lab:** Directory: `~/practice`. The lesson makes `q.txt` (`abcd`), `undo.txt` (`one`, `two`, `three`, `four`) and `arrow.txt`.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell editor
```

*Container Bash:*

```sh
cd ~/practice
lab prepare editor quit
echo 'This is a word and so is this.' > word.txt
```

**Predict:** You change the first letter of `q.txt` (key `x` deletes the letter under the cursor) and then type `:q`. Write down whether `vi` quits. Then write down what the file will hold after `:q!`.

**Trace:** C-Step06-024 and C-Step06-028. This is a failure that the lab proves: `:q` is refused when you changed something.

*Container Bash:*

```sh
vi q.txt
```

| Step | You type | Mode | Screen after |
| --- | --- | --- | --- |
| 0 | `vi q.txt` and `<Enter>` | command | Buffer: `abcd`. Bottom line: `"q.txt" 1L, 5B`. Cursor `1,1`. |
| 1 | `x` | command | Buffer: `bcd`. The bottom line keeps its old text. |
| 2 | `:q` and `<Enter>` | command | Bottom line: `E37: No write since last change (add ! to override)`. Buffer still `bcd`. `vi` did **not** quit. |
| 3 | `:q!` and `<Enter>` | shell | Back at the prompt; the change is thrown away. |

*Container Bash:*

```sh
cat q.txt
```

*Output:*

```text
abcd
```

**Vary:** Save with `:w` and stay (C-Step06-025, C-Step06-026), then undo (C-Step06-027), then the protection of `view` (C-Step06-029).

First `vi q.txt`, then `x`, `:w` and `<Enter>`, and `:q` and `<Enter>`. After `:w` the bottom line says `"q.txt" 1L, 4B written` and the buffer is `bcd`; `vi` stays open. After `:q<Enter>` it quits without a complaint, because the buffer is saved. `cat q.txt` prints `bcd`.

Now undo, in `undo.txt` (four lines, `one` to `four`):

| Step | You type | Mode | Screen after |
| --- | --- | --- | --- |
| 0 | `vi undo.txt` and `<Enter>` | command | Buffer: `one`, `two`, `three`, `four`. |
| 1 | `x` | command | Buffer: `ne`, `two`, `three`, `four`. |
| 2 | `jx` (move down, delete a letter) | command | Buffer: `ne`, `wo`, `three`, `four`. Cursor `2,1`. |
| 3 | `jx` | command | Buffer: `ne`, `wo`, `hree`, `four`. Cursor `3,1`. |
| 4 | `u` | command | Buffer: `ne`, `wo`, `three`, `four`. Bottom line: `1 change; before #3`, then a time. Only the last change is undone. |
| 5 | `x` | command | Buffer: `ne`, `wo`, `hree`, `four`. The third change is made again. |
| 6 | `3u` | command | Buffer: `one`, `two`, `three`, `four`. Bottom line: `3 changes; before #1`, then a time. |
| 7 | `:q!` and `<Enter>` | shell | Back at the prompt. |

Last, the protected file. Type `view word.txt`:

*Container Bash:*

```sh
view word.txt
```

| Step | You type | Mode | Screen after |
| --- | --- | --- | --- |
| 0 | `view word.txt` and `<Enter>` | command | Bottom line: `"word.txt" [readonly] 1L, 31B`. Buffer: `This is a word and so is this.` |
| 1 | `x` | command | Bottom line: `W10: Warning: Changing a readonly file`. Buffer: `his is a word and so is this.` (it changed; wait a second before the next key). |
| 2 | `:w` and `<Enter>` | command | Bottom line: `E45: 'readonly' option is set (add ! to override)`. The write was refused. |
| 3 | `:q!` and `<Enter>` | shell | Back at the prompt. |

*Container Bash:*

```sh
cat word.txt
```

*Output:*

```text
This is a word and so is this.
```

Last, a file that you already saved (C-Step06-018). With `word.txt` still holding the sentence, type `vi word.txt`, then `13|`, `dw` and `:wq` and `<Enter>`. Open it again with `vi word.txt`: the bottom line says `"word.txt" 1L, 28B` and the buffer is `This is a woand so is this.` Now `:q` and `<Enter>` works at once: you are at the prompt, because nothing changed since the write.

**Expect:** The three results to look for: `E37` (a `:q` that is refused), `3 changes; before #1` (the undo of three changes with `3u`), and `E45` (a write that `view` refuses). In each case the file on disk is unchanged until you save.

**Diagnose:** If `:q!` seems to do nothing, check that you typed the colon and the exclamation mark and pressed `<Enter>`. If `u` does not undo anything, you are in insert mode: press `<Esc>` first. If `:w` in `view` gives `E45`, that is the protection working: leave with `:q!`.

**Reset:** `lab prepare editor quit` and `echo 'This is a word and so is this.' > word.txt`.

**Check:** What does the `!` in `:q!` mean? Answer: "do it even though the buffer has unsaved changes"; the changes are lost. Evidence: the exact text of the `E37` line in your log.

**Covers:** C-Step06-018, C-Step06-022..C-Step06-029

## Unit U-Step06-move: Move Around a File {#u-step06-move}

**Book:** *Ten Steps to Linux Survival*, [Circumnavigating vi](../../Step06.md#circumnavigating-vi)

**Objective:** Move with `$`, `0`, `w`, `3w`, `b`, `G`, `:0`, `/foo`, `n`, `?foo` and `Ctrl-G`, and read the cursor position from the bottom line.

**Lab:** Directory: `~/practice`. The file `move.txt` has three lines. Line 3 has the word `foo` twice.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell editor
```

*Container Bash:*

```sh
cd ~/practice
printf '%s\n' 'This is a word and so is this.' 'This is a new line.' 'A last line, with foo and foo.' > move.txt
vi move.txt
```

**Predict:** Line 1 has 30 characters. Write down the cursor (line,column) after `$`, after `0`, and after `3w` from column 1. A word starts after each space or punctuation.

**Trace:** C-Step06-041..C-Step06-046. Open the file (if you are not in it already), type the keys of the table, then look at the file from the shell:

*Container Bash:*

```sh
vi move.txt
cat move.txt
```


| Step | You type | Mode | Screen after (cursor, bottom line) |
| --- | --- | --- | --- |
| 0 | `vi move.txt` and `<Enter>` | command | Cursor `1,1`. Bottom line: `"move.txt" 3L, 82B`. |
| 1 | `$` | command | Cursor `1,30`, on the final period. |
| 2 | `0` (the digit zero) | command | Cursor `1,1`. |
| 3 | `3w` | command | Cursor `1,11`, on the `w` of "word". |
| 4 | `b` | command | Cursor `1,9`, on the `a`. |
| 5 | `G` | command | Cursor `3,1`, the last line. |
| 6 | `:0` and `<Enter>` | command | Cursor `1,1`. Bottom line: `:0`. |
| 7 | `/foo` and `<Enter>` | command | Cursor `3,19`, on the first `foo`. Bottom line: `/foo`. |
| 8 | `n` | command | Cursor `3,27`, on the second `foo`. |
| 9 | `?foo` and `<Enter>` | command | Cursor `3,19`: the search runs backward. Bottom line: `?foo`. |
| 10 | `Ctrl-G` (hold Control, press g) | command | Bottom line: `"move.txt" 3 lines --100%--`. |
| 11 | `:q` and `<Enter>` | shell | Back at the prompt. |

The buffer never changed in any step. `cat move.txt` prints the three lines as before (C-Step06-048). The column is in the second number: `3w` reached column 11 because "This", "is" and "a" are the first three words.

**Vary:** `2w` and `$` (C-Step06-047), and the arrow keys in insert mode (C-Step06-030).

Open `move.txt` again and type `2w`: the cursor goes to `1,9`. Then `$`: the cursor goes to `1,30`, the same place as from column 1. Quit with `:q<Enter>`.

Now the arrow keys. Prepare and open `arrow.txt` (it holds the sentence `This is a word and so is this.`):

*Container Bash:*

```sh
lab prepare editor quit
vi arrow.txt
```

| Step | You type | Mode | Screen after |
| --- | --- | --- | --- |
| 1 | `o` | insert | A new empty line 2 opens. Cursor `2,1`. |
| 2 | `This is a new line` | insert | Buffer: line 1 as before, line 2 `This is a new line`. Cursor `2,19`. |
| 3 | `<Up>` five times | insert | Cursor `1,19`. It stays on line 1 after the first press. No letter `A` is added to the text. |
| 4 | `<Esc>` | command | Cursor `1,18`. |
| 5 | `u` | command | Buffer: only line 1. Bottom line: `1 line less; before #1`, then a time. |
| 6 | `:q!` and `<Enter>` | shell | Back at the prompt. |

**Expect:** The positions in the table. The arrows simply move the cursor in today's `vi`; the book's older picture of stray `A` letters does not appear.

**Diagnose:** If `3w` ends somewhere else, you may have started from another column; go back with `0` first. If `G` or `/foo` seem to type text, you are in insert mode: press `<Esc>`. If a search finds nothing, the bottom line says `E486: Pattern not found`; check the spelling.

**Reset:** `rm -f ~/.viminfo`, and recreate the file with the `printf` line above.

**Check:** After `G`, then `:0`, then `/foo`, then `n`, where is the cursor, and why? Answer: on `3,27`, the second `foo`: `:0` went to line 1, `/foo` found the first `foo` on line 3, and `n` repeated the search forward to the next one. Evidence: the cursor numbers of steps 5 to 9 in your log.

**Covers:** C-Step06-030..C-Step06-048

## Unit U-Step06-insert: Five Ways into Insert Mode {#u-step06-insert}

**Book:** *Ten Steps to Linux Survival*, [Insert Tab A Into Slot B](../../Step06.md#insert-tab-a-into-slot-b)

**Objective:** Use `i`, `I`, `A`, `o` and `O` to start typing at five different places, and use `<Esc>` to come back.

**Lab:** Directory: `~/practice`. The file `ins.txt` has the lines `alpha beta` and `gamma delta`. Each exercise below starts from a fresh copy: type `lab prepare editor insert` first.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell editor
```

*Container Bash:*

```sh
cd ~/practice
lab prepare editor insert
vi ins.txt
```

**Predict:** The cursor is on the `b` of `beta` (type `6l`: six steps right, to column 7). For each of `i`, `I`, `A`, `o` and `O` followed by `X`, write down the new content of the two-line file.

**Trace:** C-Step06-049 (what `<Esc>` does) and C-Step06-050. The step `6l` is the same each time. The shell side:

*Container Bash:*

```sh
lab prepare editor insert
vi ins.txt
```

The keys:

| Step | You type | Mode | Screen after |
| --- | --- | --- | --- |
| 0 | `vi ins.txt` and `<Enter>` | command | Buffer: `alpha beta` and `gamma delta`. Bottom line: `"ins.txt" 2L, 23B`. Cursor `1,1`. |
| 1 | `6l` | command | Cursor `1,7`, on the `b`. |
| 2 | `i` | insert | `-- INSERT --`. Cursor `1,7`. |
| 3 | `ZZ` | insert | Buffer: `alpha ZZbeta`. Cursor `1,9`. |
| 4 | `<Esc>` | command | Cursor `1,8`: the cursor steps one column left. |
| 5 | `x` | command | Buffer: `alpha Zbeta`. The key is a command again, so it deletes a letter instead of typing one. |
| 6 | `:q!` and `<Enter>` | shell | Back at the prompt; nothing saved. |

**Vary:** The four other keys (C-Step06-051..C-Step06-054). For each, run the shell lines below, then in `vi` type `6l`, the key, `X`, `<Esc>`, `:wq<Enter>`, and look at the file:

*Container Bash:*

```sh
lab prepare editor insert
vi ins.txt
cat ins.txt
```

| You type after `6l` | Mode after the key | Screen after `X` | `cat ins.txt` shows |
| --- | --- | --- | --- |
| `i`, `X` | insert | `alpha Xbeta`, cursor `1,8` | `alpha Xbeta` / `gamma delta` |
| `I`, `X` | insert | `Xalpha beta`, cursor `1,2` | `Xalpha beta` / `gamma delta` |
| `A`, `X` | insert | `alpha betaX`, cursor `1,12` | `alpha betaX` / `gamma delta` |
| `o`, `X` | insert | a new line 2 with `X`, cursor `2,2` | `alpha beta` / `X` / `gamma delta` |
| `O`, `X` | insert | a new line 1 with `X`, cursor `1,2` | `X` / `alpha beta` / `gamma delta` |

For `O` the new line opens above the cursor line. The cursor was on line 1, so the `X` goes on a new first line and the old lines move down.

**Expect:** The right-hand column. After each `<Esc>` the mode indicator is gone and the cursor moves one column left (except when it sits at column 1).

**Diagnose:** If the `X` appears in the wrong place, check where the cursor was before the key: look at the numbers in the bottom right corner. If you see `-- INSERT --` after `<Esc>`, the `<Esc>` was not received; press it again. If `ZZ` or `X` were typed as commands, you forgot the insert key.

**Reset:** `lab prepare editor insert`.

**Check:** Which two keys open a new line, and which of the two puts it above? Answer: `o` opens a line below the cursor line and `O` (capital) above it. Evidence: your five predictions next to the five real results.

**Covers:** C-Step06-049..C-Step06-054

## Unit U-Step06-cut: Cut, Copy and Paste Lines {#u-step06-cut}

**Book:** *Ten Steps to Linux Survival*, [Ctrl-X, Ctrl-C, Ctrl-V](../../Step06.md#ctrl-x-ctrl-c-ctrl-v)

**Objective:** Cut a line with `dd`, copy with `yy` and `5yw`, and paste with `p` (after) and `P` (before).

**Lab:** Directory: `~/practice`. The lessons make `lines.txt` (two lines), `dd.txt`, `p.txt`, `d3.txt` and `y5.txt`.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell editor
```

*Container Bash:*

```sh
cd ~/practice
printf '%s\n' 'This is a word and so is this.' 'This is a new line.' > lines.txt
lab prepare editor registers
vi lines.txt
```

**Predict:** `lines.txt` holds two lines. You go to line 2 with `2G`, cut it with `dd` and paste it with `P` (capital). Write down the order of the two lines in the file afterwards.

**Trace:** C-Step06-063..C-Step06-068.

| Step | You type | Mode | Screen after |
| --- | --- | --- | --- |
| 0 | `vi lines.txt` and `<Enter>` | command | Buffer: `This is a word and so is this.` / `This is a new line.` Bottom line: `"lines.txt" 2L, 51B`. Cursor `1,1`. |
| 1 | `2G` | command | Cursor `2,1`, on line 2. |
| 2 | `dd` | command | Buffer: only `This is a word and so is this.` Cursor `1,1`. |
| 3 | `P` | command | Buffer: `This is a new line.` / `This is a word and so is this.` The cut line came back above the cursor line. |
| 4 | `:wq` and `<Enter>` | shell | Back at the prompt. |

*Container Bash:*

```sh
cat lines.txt
```

*Output:*

```text
This is a new line.
This is a word and so is this.
```

**Vary:** Three more cut, copy and paste moves (C-Step06-055..C-Step06-062, C-Step06-069), each in its own file from `lab prepare editor registers`:

| File | You type | Screen after |
| --- | --- | --- |
| `dd.txt` | `2G`, `dd`, `P` | `dd`: only line 1 is left. `P`: the two lines are in swapped order. Quit with `:q!`. |
| `p.txt` | `yy`, `p` | `yy` changes nothing on screen. `p`: Buffer `line one` / `line one` / `line two`. Cursor `2,1`. `:wq`. |
| `d3.txt` | `3dd`, `p` | `3dd`: Bottom line `3 fewer lines`, buffer `d` / `e`. `p`: Bottom line `3 more lines`, buffer `d` / `a` / `b` / `c` / `e`. `:wq`. |
| `y5.txt` | `5yw`, `P` | `5yw` changes nothing on screen. `P`: Buffer `one two three four five one two three four five six seven`. Cursor `1,24`. `:wq`. |

For each file, the shell side is `lab prepare editor registers`, `vi FILE` and, after `:wq`, `cat FILE`:

*Container Bash:*

```sh
lab prepare editor registers
vi p.txt
cat p.txt
```

For `lines.txt`, the copy form (C-Step06-069): open the file (it holds the two lines in the order from the trace), type `yy`, then `p`, then `:wq<Enter>`. `cat lines.txt` then shows `This is a new line.` twice and `This is a word and so is this.` once.

**Expect:** The screens in the table. `p` always puts text after the cursor (or below, for whole lines) and `P` puts it before (above).

**Diagnose:** If nothing is pasted, the cut or copy did not happen: look for the `fewer lines` message after `dd` with a count, or retype the key. If the pasted line lands in the wrong place, you used `p` where `P` was meant. If `yy` and `p` seem to do nothing, check you are in command mode.

**Reset:** `lab prepare editor registers`, and recreate `lines.txt` with the `printf` line above.

**Check:** What is the difference between `dd` and `yy`? Answer: `dd` removes the line and keeps it for pasting; `yy` only copies it and the line stays. Evidence: the file content before and after, in your log.

**Covers:** C-Step06-055..C-Step06-069

## Unit U-Step06-subst: Search and Replace with :s {#u-step06-subst}

**Book:** *Ten Steps to Linux Survival*, [Change Machine](../../Step06.md#change-machine)

**Objective:** Run `:1,$s/this/that/` with the flags `i` and `g`, undo it with `u`, and read the substitution report on the bottom line.

**Lab:** Directory: `~/practice`. The file `this.txt` has five lines.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell editor
```

*Container Bash:*

```sh
cd ~/practice
printf '%s\n' 'This is a new line' 'This is a word' 'and so is this' 'This and thus' 'This and this and this' > this.txt
vi this.txt
```

**Predict:** `:1,$s/this/that/` changes the first `this` on each line, and it is case sensitive. Write down which lines change. Then write down how many changes you expect when you add the flags `g` (all on the line) and `i` (ignore case).

**Trace:** C-Step06-081..C-Step06-086.

| Step | You type | Mode | Screen after |
| --- | --- | --- | --- |
| 0 | `vi this.txt` and `<Enter>` | command | Buffer: the five lines. Bottom line: `"this.txt" 5L, 86B`. |
| 1 | `:1,$s/this/that/` and `<Enter>` | command | Line 3 is `and so is that`, line 5 is `This and that and this`; the others are unchanged. Bottom line: `:1,$s/this/that/` (two changes are below the report limit, so no count). |
| 2 | `u` | command | The five original lines are back. Bottom line: `2 changes; before #1`, then a time. |
| 3 | `:1,$s/this/that/i` and `<Enter>` | command | Line 1 `that is a new line`, line 2 `that is a word`, line 3 `and so is that`, line 4 `that and thus`, line 5 `that and this and this`. Bottom line: `5 substitutions on 5 lines`. |
| 4 | `u` | command | The five original lines are back. |
| 5 | `:1,$s/this/that/gi` and `<Enter>` | command | All five lines have `that` for every `this`; line 5 is `that and that and that`. Bottom line: `7 substitutions on 5 lines`. |
| 6 | `:wq` and `<Enter>` | shell | Back at the prompt. |

*Container Bash:*

```sh
cat this.txt
```

*Output:*

```text
that is a new line
that is a word
and so is that
that and thus
that and that and that
```

The pieces of the command: `1,$` is the range (line 1 to the last line), `s` is substitute, then pattern and replacement between slashes, then flags.

**Vary:** The same with other ranges and with a template (C-Step06-080, C-Step06-087..C-Step06-090). Each in a fresh file:

*Container Bash:*

```sh
lab prepare editor this
lab prepare editor template
vi gen.txt
```

| File | You type | Screen after |
| --- | --- | --- |
| `gen.txt` | `:1,$s/from/to/gi` | Buffer: `to here` / `to there` / `to to`. Bottom line: `4 substitutions on 3 lines`. Quit with `:q!`. |
| `this.txt` | `:%s/this/that/gi` | Same as `1,$` with the flags: `7 substitutions on 5 lines`. Quit with `:q!`. |
| `this.txt` | `:0,$s/this/that/gi` | Vim reads line 0 as line 1: the same result and `7 substitutions on 5 lines`; no error. Quit with `:q!`. |
| `this.txt` | `:%s/this/that/` | Same as the first form (no flags): lines 3 and 5 change. Quit with `:q!`. |

**Expect:** After the `:q!` runs the file on disk is unchanged. `cat this.txt` prints the five original lines.

**Diagnose:** If the substitution reports `E486: Pattern not found`, the text you typed is not in the range: check the case (add `i`) and the range. If the whole line changes in a way you did not want, undo with `u` and try again. If `u` seems to do nothing, press `<Esc>` first.

**Reset:** `lab prepare editor this`.

**Check:** Why does the flag `g` change `7` places and not `5`? Answer: without `g` only the first match on each line is changed; with `g` every match counts, and two lines have more than one `this` (line 5 has three). Evidence: your predictions and the three counts you saw (`5` lines, `7` changes).

**Covers:** C-Step06-070..C-Step06-090

## Unit U-Step06-anchors: Line Starts, Line Ends and Groups {#u-step06-anchors}

**Book:** *Ten Steps to Linux Survival*, [Change Machine](../../Step06.md#change-machine)

**Objective:** Use `^` (start of line), `$` (end of line) and a group `\(...\)` with `\1` in a substitution, and predict the result line by line.

**Lab:** Directory: `~/practice`. The file `anchors.txt` has five lines.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell editor
```

*Container Bash:*

```sh
cd ~/practice
printf '%s\n' 'that is a new line' 'that is a word' 'and so is that' 'that and thus' 'that and that and that' > anchors.txt
vi anchors.txt
```

**Predict:** `:1,$s/^t/T/` changes a `t` only at the start of a line. Write down which lines change. Then `:1,$s/that$/that./` changes `that` only at the end of a line. Which lines? Finally, the group form adds a comma after every line that does not end in a period. Which lines get one?

**Trace:** C-Step06-099..C-Step06-104.

| Step | You type | Mode | Screen after |
| --- | --- | --- | --- |
| 0 | `vi anchors.txt` and `<Enter>` | command | The five lines. Bottom line: `"anchors.txt" 5L, 86B`. |
| 1 | `:1,$s/^t/T/` and `<Enter>` | command | Lines 1, 2, 4 and 5 start with `That`; line 3 is unchanged. Bottom line: `4 substitutions on 4 lines`. |
| 2 | `:1,$s/that$/that./` and `<Enter>` | command | Line 3 is `and so is that.` and line 5 is `That and that and that.` |
| 3 | `:1,$s/\([^.]$\)/\1,/` and `<Enter>` | command | Lines 1, 2 and 4 get a comma at the end: `That is a new line,`, `That is a word,`, `That and thus,`. Bottom line: `3 substitutions on 3 lines`. |
| 4 | `:wq` and `<Enter>` | shell | Back at the prompt. |

*Container Bash:*

```sh
cat anchors.txt
```

*Output:*

```text
That is a new line,
That is a word,
and so is that.
That and thus,
That and that and that.
```

In step 3, `[^.]$` means "one character that is not a period, at the end of the line". The parentheses remember it as `\1`, and `\1,` writes it back followed by a comma. Type the backslashes exactly.

**Vary:** Run step 3 a second time (C-Step06-105). Open the saved file again, type `:1,$s/\([^.]$\)/\1,/` and `<Enter>`, then `:wq<Enter>`:

*Container Bash:*

```sh
vi anchors.txt
cat anchors.txt
```

**Expect:** Lines that end in a comma gain a second one (`That is a new line,,`, `That is a word,,`, `That and thus,,`); the lines that end in a period do not change. The bottom line says `3 substitutions on 3 lines`.

*Output:*

```text
That is a new line,,
That is a word,,
and so is that.
That and thus,,
That and that and that.
```

**Diagnose:** If step 3 reports `E486: Pattern not found`, check the backslashes before the parentheses and the `\1`. If every line changes, the `^` or `$` was mistyped. Undo with `u` and try again.

**Reset:** `lab prepare editor anchors`, which rewrites the file with the five starting lines; or the `printf` line above.

**Check:** Why did the second run add commas to the lines that already had one? Answer: a comma is "not a period", so the pattern `[^.]$` still matches. Evidence: your predictions and both final files in your log.

**Covers:** C-Step06-091..C-Step06-105

## Unit U-Step06-marks: Marks and Line Ranges {#u-step06-marks}

**Book:** *Ten Steps to Linux Survival*, ["X" Marks the Spot](../../Step06.md#x-marks-the-spot)

**Objective:** Set two marks with `mm` and `mn`, jump back to them with `'m` and `'n`, and use them as a range in `:'m,'ns/This/That/`.

**Lab:** Directory: `~/practice`. The file `marks.txt` has five lines. The lines 1 to 3 begin with `This` and so do 4 and 5.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell editor
```

*Container Bash:*

```sh
cd ~/practice
printf '%s\n' 'This is a line' 'This is also a line' 'This, too' 'This is next' 'This is last' > marks.txt
vi marks.txt
```

**Predict:** You will mark line 1 as `m` and line 3 as `n`. Which lines will `:'m,'ns/This/That/` change?

**Trace:** C-Step06-111..C-Step06-116 and the mark moves of C-Step06-107, C-Step06-108.

| Step | You type | Mode | Screen after |
| --- | --- | --- | --- |
| 0 | `vi marks.txt` and `<Enter>` | command | The five lines. Cursor `1,1`. |
| 1 | `mm` | command | Nothing changes on screen: the mark `m` is set on line 1. |
| 2 | `G` | command | Cursor `5,1`. |
| 3 | `'m` (apostrophe, m) | command | Cursor `1,1`: back at the mark. |
| 4 | `3G` | command | Cursor `3,1`. |
| 5 | `mn` | command | Nothing changes: the mark `n` is set on line 3. |
| 6 | `G` | command | Cursor `5,1`. |
| 7 | `'n` | command | Cursor `3,1`. |
| 8 | `:'m,'ns/This/That/` and `<Enter>` | command | Lines 1 to 3 start with `That`: `That is a line`, `That is also a line`, `That, too`. Lines 4 and 5 still say `This`. Bottom line: `3 substitutions on 3 lines`. |
| 9 | `:wq` and `<Enter>` | shell | Back at the prompt. |

*Container Bash:*

```sh
cat marks.txt
```

*Output:*

```text
That is a line
That is also a line
That, too
This is next
This is last
```

**Vary:** The same result with plain line numbers (C-Step06-110, C-Step06-117). Recreate the file, open it and type `:1,3s/This/That/` and `<Enter>`, then `:wq<Enter>`:

*Container Bash:*

```sh
printf '%s\n' 'This is a line' 'This is also a line' 'This, too' 'This is next' 'This is last' > marks.txt
vi marks.txt
cat marks.txt
```

**Expect:** The bottom line again says `3 substitutions on 3 lines`, and `cat marks.txt` prints the same five lines as above. A mark is only a name for a line; a number does the same job.

**Diagnose:** If `'m` says `E20: Mark not set`, you did not press `mm` first or you set it in another file. If the range is wrong, check which line each mark sits on by jumping to it. Remember that a mark follows its line when lines are added or removed above it.

**Reset:** Recreate `marks.txt` with the `printf` line above.

**Check:** Which keys set a mark on the current line, and which keys return to it? Answer: `m` then a letter sets it (`mm`, `mn`); the apostrophe then the letter jumps to it (`'m`, `'n`). Evidence: the cursor numbers for steps 3 and 7 in your log.

**Covers:** C-Step06-106..C-Step06-117

## Unit U-Step06-filter: Send Lines through an External Command {#u-step06-filter}

**Book:** *Ten Steps to Linux Survival*, [Executing External Commands](../../Step06.md#executing-external-commands)

**Objective:** Sort the whole buffer, or a marked range of it, with `:1,$!sort`, and read the message `6 lines filtered`.

**Lab:** Directory: `~/practice`. The file `fruit.txt` has six lines: pear, cherry, banana, apple, zebra, melon.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell editor
```

*Container Bash:*

```sh
cd ~/practice
printf '%s\n' pear cherry banana apple zebra melon > fruit.txt
vi fruit.txt
```

**Predict:** `:1,$!sort` sends all lines through the shell command `sort` and replaces them with the result. Write down the new order of the six lines.

**Trace:** C-Step06-122..C-Step06-127.

| Step | You type | Mode | Screen after |
| --- | --- | --- | --- |
| 0 | `vi fruit.txt` and `<Enter>` | command | Buffer: `pear`, `cherry`, `banana`, `apple`, `zebra`, `melon`. Bottom line: `"fruit.txt" 6L, 37B`. |
| 1 | `:1,$!sort` and `<Enter>` | command | Buffer: `apple`, `banana`, `cherry`, `melon`, `pear`, `zebra`. Bottom line: `6 lines filtered`. |
| 2 | `:wq` and `<Enter>` | shell | Back at the prompt. |

*Container Bash:*

```sh
cat fruit.txt
```

*Output:*

```text
apple
banana
cherry
melon
pear
zebra
```

**Vary:** Sort only a range (C-Step06-119, C-Step06-120, C-Step06-128). Recreate `fruit.txt` and open it:

*Container Bash:*

```sh
printf '%s\n' pear cherry banana apple zebra melon > fruit.txt
vi fruit.txt
cat fruit.txt
```

The keys:

| Step | You type | Mode | Screen after |
| --- | --- | --- | --- |
| 1 | `2G` | command | Cursor `2,1`. |
| 2 | `mm` | command | Mark `m` on line 2 (cherry). |
| 3 | `5G` | command | Cursor `5,1`. |
| 4 | `mn` | command | Mark `n` on line 5 (zebra). |
| 5 | `:'m,'n!sort` and `<Enter>` | command | Buffer: `pear`, `apple`, `banana`, `cherry`, `zebra`, `melon`. Bottom line: `4 lines filtered`. Cursor `2,1`. |
| 6 | `:wq` and `<Enter>` | shell | Back at the prompt. |

**Expect:** `pear` and `melon` stay where they were; only lines 2 to 5 are sorted. `cat fruit.txt` prints `pear`, `apple`, `banana`, `cherry`, `zebra`, `melon`.

**Diagnose:** If the message line shows `E492: Not an editor command`, the `!` was mistyped (it must come right after the range). If lines vanish, undo with `u`. If the range is off, check your marks before you filter.

**Reset:** Recreate `fruit.txt` with the `printf` line above.

**Check:** Why is `pear` first in the second experiment? Answer: it is line 1, outside the marked range 2 to 5, so `sort` never saw it. Evidence: both file results in your log.

**Covers:** C-Step06-118..C-Step06-128

## Unit U-Step06-unseen: Line Ends and Tabs You Cannot See {#u-step06-unseen}

**Book:** *Ten Steps to Linux Survival*, [The Unseen World](../../Step06.md#the-unseen-world)

**Objective:** See that a Windows file (CRLF line ends) is detected by `vi`, convert it with `:set ff=unix`, and replace tabs with spaces. Count tabs with `grep -c`, and read its status 1 when the count is 0.

**Lab:** Directory: `~/practice`. `Agenda.md` is a two-line file with CR LF line ends. `tabs.txt` holds a tab in two of its three lines.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell editor
```

*Container Bash:*

```sh
cd ~/practice
lab prepare editor crlf
lab prepare editor tabs
vi Agenda.md
```

**Predict:** The file has two lines, `a` and `b`, each followed by an invisible carriage return. Will `vi` show a `^M` at the end of each line when you open the file? Write your guess and then look.

**Trace:** C-Step06-129 and C-Step06-130.

| Step | You type | Mode | Screen after |
| --- | --- | --- | --- |
| 0 | `vi Agenda.md` and `<Enter>` | command | Buffer: `a` / `b`. Bottom line: `"Agenda.md" [dos] 2L, 6B`. No `^M` is visible, because `vi` noticed the format. |
| 1 | `:e! ++ff=unix` and `<Enter>` | command | Reads the file again as a unix file: Buffer `a^M` / `b^M`. Bottom line: `"Agenda.md" 2L, 6B`. The two characters `^M` are the carriage return. |
| 2 | `:q!` and `<Enter>` | shell | Back at the prompt. |

Now convert the file. Open it again:

| Step | You type | Mode | Screen after |
| --- | --- | --- | --- |
| 0 | `vi Agenda.md` and `<Enter>` | command | `[dos]` on the bottom line. |
| 1 | `:set ff=unix` and `<Enter>` | command | Buffer: `a` / `b`. Bottom line: `:set ff=unix`. |
| 2 | `:set ff?` and `<Enter>` | command | Bottom line: `fileformat=unix`. |
| 3 | `:wq` and `<Enter>` | shell | Back at the prompt. |

*Container Bash:*

```sh
od -c Agenda.md | head -3
```

*Output:*

```text
0000000   a  \n   b  \n
0000004
```

The file is now four bytes: only line feeds. (`od -c` is a plain Linux command; it is used here only to show the bytes.) The `[dos]` word is how today's `vi` reports a CRLF file; the old book picture says `[dos format]`.

**Vary:** Tabs (C-Step06-131..C-Step06-139). Count them, replace them in `vi`, and count again:

*Container Bash:*

```sh
printf 'name\tvalue\n\tindented\nplain\n' > tabs.txt
grep -c "$(printf '\t')" tabs.txt
cat -A tabs.txt
vi tabs.txt
```

In `vi`, the first line shows as `name    value` and the second as eight blanks and `indented`. Type `:1,$s/\t/    /g` and `<Enter>`; the second line becomes four blanks and `indented`. Then `:wq<Enter>`. Back at the prompt:

*Container Bash:*

```sh
grep -c "$(printf '\t')" tabs.txt
echo status=$?
cat -A tabs.txt
```

**Expect:** The first `grep -c` prints `2`; `cat -A` shows `name^Ivalue$`, `^Iindented$`, `plain$` (`^I` is a tab, `$` the line end). After the edit `grep -c` prints `0`, and the status is `1`: no line matched, and that is what `grep` reports with status 1. `cat -A` now shows `name    value$`, `    indented$` and `plain$`.

*Output:*

```text
0
status=1
name    value$
    indented$
plain$
```

**Diagnose:** If `^M` shows in the text and you did not ask for it, the file has mixed line ends; run `:set ff=unix` and save. If `grep -c` prints `0` before the edit, the file was already changed; recreate it with the `printf` line.

**Reset:** `lab prepare editor crlf` and `lab prepare editor tabs`.

**Check:** After the tab replacement, `grep -c` prints `0` and `echo $?` prints `1`. Is that an error? Answer: no. `grep` exits with status 1 when no line matches; here that proves the tabs are gone. Evidence: the two numbers in your log.

**Covers:** C-Step06-129..C-Step06-139

## Unit U-Step06-nano: A Small Editor, nano {#u-step06-nano}

**Book:** *Ten Steps to Linux Survival*, [Let's Get Small](../../Step06.md#lets-get-small)

**Objective:** Type text in `nano` without a mode, save it with Ctrl-O and leave with Ctrl-X, and see what `nano` asks when you leave with unsaved text.

**Lab:** Directory: `~/practice`. The file `nano.txt` does not exist. `notes.txt` has one line.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell editor
```

*Container Bash:*

```sh
cd ~/practice
lab prepare editor notes
nano nano.txt
```

**Predict:** `nano` has no command mode. If you type `hello` right away, will it appear in the text? How will the keys for saving and quitting be shown on screen?

**Trace:** C-Step06-142 and C-Step06-143. `nano` here is version 7.2, which differs slightly from the picture in the book.

| Step | You type | Screen after |
| --- | --- | --- |
| 0 | `nano nano.txt` and `<Enter>` | Top line: `GNU nano 7.2` and `nano.txt`. The line `[ New File ]` near the bottom. Two help lines at the bottom: `^G Help`, `^O Write Out`, `^X Exit` and more. |
| 1 | `hello` | Buffer line 1: `hello`. The title bar now says `nano.txt *`: the star means unsaved changes. |
| 2 | `Ctrl-O` (Control and o) | The bottom shows `File Name to Write: nano.txt`. |
| 3 | `<Enter>` (accept the name) | The bottom shows `[ Wrote 1 line ]`. The star is gone from the title bar. |
| 4 | `Ctrl-X` | `nano` ends at once; the shell prompt is back. |

*Container Bash:*

```sh
cat nano.txt
```

*Output:*

```text
hello
```

In the help bar, `^` means the Control key: `^X` is Ctrl-X.

**Vary:** Leave without saving, and open an existing file (C-Step06-142, C-Step06-144):

*Container Bash:*

```sh
nano nano2.txt
```

Type `hello`, then `Ctrl-X`. The bottom shows `Save modified buffer?` with the choices ` Y Yes`, ` N No` and `^C Cancel`. Press `n`. The editor ends and `ls nano2.txt` says the file does not exist. Then open the file with one line:

*Container Bash:*

```sh
nano notes.txt
```

**Expect:** The text `line one` is on the first line and the bottom shows `[ Read 1 line ]`. `Ctrl-X` quits with no question, because nothing changed. `cat notes.txt` prints `line one`.

**Diagnose:** If `nano: command not found` appears, you are not in the lab container. If the screen looks different (other key names), you may have another `nano` version; the keys `^O` and `^X` are the same. If Ctrl-X asks a question, answer `y`, `n` or `^C` (cancel and keep editing).

**Reset:** `lab prepare editor notes` (it also removes `nano.txt`).

**Check:** How do you know that `nano` has unsaved changes? Answer: a star after the file name in the title bar, and `Save modified buffer?` when you leave. Evidence: your log, with the two bottom-line messages (`[ Wrote 1 line ]` and `Save modified buffer?`).

**Covers:** C-Step06-140..C-Step06-144

## Unit U-Step06-sed: Edit a Stream with sed {#u-step06-sed}

**Book:** *Ten Steps to Linux Survival*, [Editing on the Command Line](../../Step06.md#editing-on-the-command-line)

**Objective:** Replace text in a file with `sed 's/old/new/g'`, write the result to another file, and see that a dot in the pattern matches any character.

**Lab:** Directory: `~/practice`. The lesson `sql` makes `mysqlbak.sql` with two lines.

*Host shell:*

```sh
bash exercises/linux/env/docker.sh shell editor
```

*Container Bash:*

```sh
cd ~/practice
lab prepare editor sql
cat mysqlbak.sql
```

*Output:*

```text
INSERT INTO options VALUES ('siteurl','http://www.mysite.com');
-- odd name wwwXmysiteYcom
```

**Predict:** `sed 's/www.mysite.com/dev.mysite.com/g'` replaces the text between the first two slashes with the text between the last two. The dots stand for "any character". Write down which of the two lines will change.

**Trace:** C-Step06-145..C-Step06-150.

*Container Bash:*

```sh
cat mysqlbak.sql | sed 's/www.mysite.com/dev.mysite.com/g' > devbak.sql
cat devbak.sql
```

*Output:*

```text
INSERT INTO options VALUES ('siteurl','http://dev.mysite.com');
-- odd name dev.mysite.com
```

Both lines changed, even the second one, where the "dots" matched the letters `X` and `Y`. The original file is not touched: `cat mysqlbak.sql` still shows `www`.

**Vary:** Escape the dots with a backslash so that they mean a dot only (C-Step06-151):

*Container Bash:*

```sh
sed 's/www\.mysite\.com/dev.mysite.com/g' mysqlbak.sql
```

**Expect:** Only the first line changes:

*Output:*

```text
INSERT INTO options VALUES ('siteurl','http://dev.mysite.com');
-- odd name wwwXmysiteYcom
```

**Diagnose:** If `devbak.sql` is empty, the `sed` command had an error (see its message) or you wrote the output to the same file you read. If the second line also changes in the escaped version, you left out a backslash.

**Reset:** `rm -f ~/practice/devbak.sql`, then `lab prepare editor sql`.

**Check:** Why did the first version change the odd line? Answer: an unescaped `.` matches any one character, including `X` and `Y`. Evidence: the two outputs side by side in your log.

**Covers:** C-Step06-145..C-Step06-151
