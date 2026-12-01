# Defects in the grep examples

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| Step04-b01 | Step04.md, opening paragraphs | Text says `file` finds entries by attributes, and calls the shell wildcard `*` a regex | `find` is the command; `*` is a glob in the shell and "repeat the item before" in a regex (`ca*t` matches `caat`, not `cart`) | X-grep-first |
| Step04-b04 | Step04.md, "Invoices file" | `cat invoices` fails: setup makes the `Invoices` folder, not an `invoices` file | The exercise joins `Invoices/*` into a sorted `invoices` file of 11 lines | X-grep-invoices |
| Step04-b09 | Step04.md, `grep -i -n` | Book shows line numbers 1 to 3 and a wrong row order | Tractor lines are lines 4 to 6 of the sorted file | X-grep-invoices |
| Step04-b11 | Step04.md, list of regex symbols and "400" example | `?`, `*` and `+` described as matching characters; `[n\|y]` treats `\|` as alternation; `^*400$` has a pointless `*` | `?`, `*`, `+` apply to the item before; `[ny]`; `400$` | X-grep-invoices |
| Step04-b12 | Step04.md, recursive `grep` | `grep -R -i pdfinfo *` prints names without `./` | `./` appears only when the search starts at `.` | X-grep-recursive |
| Step04-b14 | Step04.md, `find ... -newer pdfinfo.log ... > pdfinfo.log` | `>` empties the log before `find` runs, so nothing is newer and old results are lost (the log ends with 0 lines) | First log without `-newer`, then update with `>>` (3 lines after one new file) | X-grep-recursive |
| Step04-b15 | Step04.md, `awk` example | Reads the real `/etc/passwd`, which differs on each machine | Reads a local passwd-style file; invoice totals 9200, 1500, 4400, 3300 | X-grep-awk |
| Step04-b03 | Step04.md, long URL regex | Pattern starts with a stray `(?b` and is rejected by `grep -E` | Kept as an exhibit; the case shows it is rejected and a clean URL pattern works | X-grep-exhibits |
