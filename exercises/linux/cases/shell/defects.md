# Defects in the shell examples

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| Step01-b04 | Step01.md, "Shebang" error | `./hello.sh` on Linux prints `bad interpreter: No such file or directory` (older Bash) or `cannot execute: required file not found` (Bash 5.2), not `Command not found` | The check accepts any of these wordings; the book names Bash 5.2's wording and the older one | X-shell-shebang-bad |
| Step01-b12 | Step01.md, `file` example | `header.tex` is not in the sample data | The exercise makes `header.tex` first, so the command runs | X-shell-subst |
