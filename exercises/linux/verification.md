# Verification record

Final replay of the interactive-shell plan. Date: 2026-12-01. Baseline for prose review: commit `8fa3620`.

## Tool versions

- GNU bash 5.2.21, Python 3.12.3, GNU Make 4.3
- Pandoc 3.1.3, XeTeX 3.141592653-2.6-0.999998 (TeX Live 2026)
- Vim 9.1 (the `vi` and `vim` commands), tmux 3.4 (used to drive the editor)

## Gate results

| Command | Result |
|---|---|
| `python3 exercises/linux/check_inventory.py` | inventory ok: 283 entries |
| `bash exercises/linux/test_workspace.sh` | ALL PASS |
| `python3 exercises/linux/test_verify.py` | 15 tests, OK |
| `python3 exercises/linux/verify.py --all` | 12 of 12 groups passed, 91 cases ok |
| `python3 exercises/linux/check_book.py` | book build check passed |
| `python3 scripts/check_context.py` | all checks ok |

## Build formats

`check_book.py` builds each format with `make -B` and compares it with the tracked copy. Sizes after the final rebuild:

- Markdown 282141 bytes (README.md is the same text)
- HTML 351024 bytes
- EPUB 420913 bytes
- PDF 814896 bytes
- Beamer slides PDF 657541 bytes

The sources hold 14 chapter headings, 87 "Try it" exercises and 63 "Check" lines. All 8 exercise or sample paths resolve.

## Manual observations

### Clean-checkout replay (ordinary user, new `HOME`)

- Cloned HEAD to a temporary directory and set `HOME` to an empty temporary directory. `workspace.sh start` made `~/practice` with `Foo` (a, b, c, d) and `Invoices` (3 files). `restore` kept a user file and rewrote the fixtures. `reset` rebuilt the root. Nothing else appeared in `HOME`.
- Ran the "Try it" blocks by hand as printed: Introduction (`ps -AH > tree.txt`, header and `bash` line found), Step02 (`ls / | grep`, the four `ls` forms in `Foo`), Step04 (`cat Invoices/* | sort > invoices` gives 11 lines, `grep -R -i pdfinfo *`, the `find -exec` versus `grep -R` diff is empty), Step07 (HTTP request over `/dev/tcp` gives `HTTP/1.0 200 OK` and the `404` variation). Each matched its "Check" text.
- Found two reader problems and fixed them in the chapter text:
  1. Later "Try it" blocks ran `bash exercises/linux/workspace.sh path` while the reader stood in the practice directory. That path does not exist there, so the command printed an error. The blocks in Steps 2, 4, 6 and 7 now say `cd ~/practice`, and the `reset` and `restore` notes say to run them from the book directory.
  2. A reader with only the PDF or EPUB was told to work "from the book directory" but not where to get it. The Introduction now says the exercise files live in the GitHub repository and gives the `git clone` command.
- Still true for a printed-only reader: the exercises need a Linux shell, Python 3 and a clone of the repository. They cannot be done from the printed page alone. The book now says so.

### vi walkthrough in a real terminal

Drove `vi` (Vim 9.1, default settings, new `HOME`) inside tmux with the keystrokes the Step06 exercises print, then ran `cat` on the saved file. Seven exercises, all matching their "Check" text:

| Exercise | Keys sent | Saved file |
|---|---|---|
| word | `13\|`, `dw`, `:wq` | `This is a woand so is this.` |
| move | `$ 0 3w b G`, `:0`, `/foo`, `n`, `?foo`, `:q` | file unchanged (3 lines) |
| lines | `2G`, `dd`, `P`, `:wq` | the two lines swapped |
| this | `:1,$s/this/that/`, `u`, `:1,$s/this/that/i`, `u`, `:1,$s/this/that/gi`, `:wq` | every "this" is "that", "thus" untouched |
| anchors | `:1,$s/^t/T/`, `:1,$s/that$/that./`, `:1,$s/\([^.]$\)/\1,/`, `:wq` | the "Nicely punctuated" text |
| marks | `mm`, `3G`, `mn`, `:'m,'ns/This/That/`, `:wq` | first three lines start with "That" |
| fruit | `:1,$!sort`, `:wq` | six fruits in alphabetical order |

Not checked by eye: the line and column that `Ctrl-G` prints in the move exercise (the scripted case `X-vi-move` checks the positions).

## Prose review against `8fa3620`

The diff of `Step-1.md`, `Step00.md` to `Step10.md` and `Appendices.md` removes 41 lines. Most of them only lose the end-of-file newline. `Colophon.md` is unchanged.

| Class | Count | Where |
|---|---|---|
| (a) factual correction tied to a recorded defect | 26 edits | Step02 (b20, b39); Step04 (b01 x2, b09, b11 x5, b14); Step05 (b12); Step06 (b11 x10, b26); Step07 (b16 x2); Step10 (b17) |
| (b) exercise instruction or transition | all added text (Try it and Check paragraphs, Notes, one Correction) | every chapter |
| (c) not justified | 1, restored | Step08, "Sawing Logs" |

The (c) case: the plan had rewritten `cat /var/log/dmesg | grep -i error` as `grep -i error /var/log/dmesg` (inventory Step08-b11). The original command works, so this was a style change to the author's text. The original line is back, and the added sentence now says that `grep` can also read the file itself.

## Defects

41 distinct inventory IDs carry a recorded defect, from the inventory `defect` column and the `defects.md` files under `exercises/linux/cases/`.

| Status | Count | IDs |
|---|---|---|
| Fixed in the chapter text, with a passing case | 17 | Step01-b04, Step02-b17, b18, b20, b39, b66, Step04-b01, b09, b11, b12, b14, Step05-b12, Step06-b11, b26, Step07-b16, Step08-b03, Step10-b17 |
| Original text kept, the exercise supplies a fixture, with a passing case | 13 | Step01-b12, Step02-b40, b63, Step03-b02, b03, b04, Step04-b04, b15, Step05-b11, Step06-b31, Step08-b07, Appendices-b04, b05 |
| Not an error, covered by a passing case | 5 | Step00-b04 (`%` is the csh prompt), Step02-b06, Step02-b50, Step04-b03 (kept as an exhibit), Step08-b11 (style only, original kept) |
| Slide copies | 6 | Slides02-b08 and Slides05-b10 corrected like the book; Slides03-b01, Slides03-b02 and Slides07-b01 follow fixture-only or reference examples; Slides02-b20 left as is (self-consistent, book counterpart unchanged) |
| Open | 0 | |

## Slides

Two slide examples shared a corrected book example and got the same minimal change, commands only: `Slides02.md` (prompt `~/Invoices $` for `sort | tail`) and `Slides05.md` (`tee errorlogs.txt`). No other slide changed.

## Remaining blockers

None.
