# Defects in the pipes examples

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| Step05-b11 | Step05.md, `tr` pipeline | `./mycmd` does not exist, so the pipeline fails | The exercise makes a stub `mycmd` first, so each stage runs | X-pipes-chain |
| Step05-b12, Slides05-b10 | Step05.md, `tee` example | `tee > errorlogs.txt` gives `tee` no file name; the screen stays empty and the file holds the output | The book and the slide now show `tee errorlogs.txt`. Before: 0 lines on screen. After: 3 lines on screen and in the file | X-pipes-tee |
