# Defects reproduced in Step03.md

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| Step03-b02, Slides03-b01 | "More complicated find example" | `find //myserver/myshare/logs/000[4-9] ... -exec /home/myuser/Sandbox/FileCheckers/logchecker \{\} \;` | The path is a CIFS share under Cygwin, and the checker is a private script. A reader cannot run it. The exercise builds a local `Lab/logs` tree and a `checker` script. | `exec.case` |
| Step03-b03, Slides03-b02 | "What's With the Backslashes" | `find logs -name *.dat` with a `.dat` file in the current directory | The shell expands the wildcard and `find` stops with `paths must precede expression`. The exercise shows this error beside the quoted forms. | `exec.case` |
| Step03-b04 | "Using find as a simple reporting tool" | `-printf "...%TT..."` | The printed time stamps and user name belong to the author. The check tests the format fields, not the values. | `actions.case` |

No defect: `find` as shorthand for `find . -true -print` works (`list.case`).
