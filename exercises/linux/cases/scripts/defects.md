# Defects in the scripts examples

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| Step10-b17 | Step10.md, `kill -s 9` | The text says SIGKILL is the "tenth" signal in a "0-relative" list. The list starts at 1 and SIGKILL is the ninth signal | The book now says "ninth" and "1-relative". Before: the text gave the wrong count. After: the number 9 matches `kill -l 9`, which prints `KILL` | X-script-signal |
| Step10-b17 | Step10.md, `kill -s 9 14302` | The PID 14302 is made up and may belong to another process | The exercise starts its own `sleep` and kills `$!`. `wait` returns 137 | X-script-signal |
