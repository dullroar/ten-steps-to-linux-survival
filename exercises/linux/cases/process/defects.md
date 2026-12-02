# Defects in the process examples

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| Step08-b03 | Step08.md, `kill` pipeline | `ps -A \| grep vi \| kill ...` gives `kill` no PID (it reads no stdin; the `cut` in the backticks reads the pipe but its second field is empty, because `ps` right-aligns the PID), and `grep vi` matches `view` and any other name with `vi` (not `grep` itself under `ps -A`) | The book now starts a named child, finds it with `pgrep -x` and kills its PID. Before: the child keeps running. After: the child is gone | X-proc-kill |
| Step08-b07 | Step08.md, `/proc/1` | PID 1 belongs to root; most files are not readable | The exercise reads `/proc/$$`, the shell of the reader | X-proc-proc |
| Step08-b11 | Step08.md, `cat \| grep` | Useless use of `cat` (style, not an error: the pipeline works) | The book keeps the author's `cat file \| grep` form and notes that `grep` can read the file itself; the exercise uses the direct form. Not a factual defect | X-proc-log |
