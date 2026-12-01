# Defects in the shell examples

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| Step01-b04 | Step01.md, "Shebang" error | `./hello.sh` on Linux prints `bad interpreter: No such file or directory`, not `Command not found` | The check accepts either wording; the book now says what Linux prints | X-shell-shebang-bad |
| Step01-b12 | Step01.md, `file` example | `header.tex` is not in the sample data | The exercise makes `header.tex` first, so the command runs | X-shell-subst |
