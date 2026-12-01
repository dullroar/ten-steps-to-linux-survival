# Defects reproduced in Step02.md

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| Step02-b17, Step02-b18 | "Sort by the second key column" and "Sort by the third column" | `sort -k 2 *` and `sort -k 3 *` in the C locale (a plain container or `LC_ALL=C`) | The listing shows `brakes` lines together and `200` after `1500`. The C locale counts leading blanks as part of the key, so `Truck brakes` sorts apart. Add `-b` (ignore leading blanks) to get the printed order on every system. | `sort.case` (before: first lines `Truck brakes 200`, `Truck tires 400`; after with `-b`: `Truck brakes 200`, `Tractor brakes 300`) |
| Step02-b20, Slides02-b08 | "Top three most expensive items" | `sort -k 3 -n * \| tail -n 3` from the prompt `~ $` | The command needs the Invoices directory. The prompt now reads `~/Invoices $`, in the chapter and on the slide. | `sort.case` |
| Step02-b39 | "Change to the home directory of another user" | `cd ~myuser` from the prompt `~ #` | An ordinary user can run it. The prompt now reads `~ $`. | `cd.case` |
| Step02-b40 | "Relative paths exercise" | `ls` in `~/Foo` first | The example expects an empty `Foo`, but the practice `Foo` holds `a b c d`. The exercise uses a new `Lab` directory. | `relative.case` |
| Step02-b63 | "diff example" | `diff Step02.bak Step02.md` | The backup file does not exist for the reader. The exercise compares two small files. | `diff.case` |
| Step02-b66 | "Using diff on config files" | `printf` of the `new.conf` shown, then `diff orig.conf new.conf` | The printed `7d6` needs a trailing blank line in `new.conf`. Without it diff prints `6,7d5`. The exercise creates `new.conf` with that blank line. | `diff.case` |

No defect: Step02-b06 does not call `-r` recursive in the text; the exercise shows that `-r` reverses and `-R` recurses (`params.case`). Step02-b50 `unzip Foo` works because `unzip` adds `.zip` (`zip.case`).
Slides02-b20 is left as it is: the slide uses lower-case `foo` throughout (`zip -r foo foo`, `unzip foo`) and runs on its own, and the chapter example it resembles was not changed. Nothing to correct (`zip.case` covers the chapter form).
