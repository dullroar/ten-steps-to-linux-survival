# Defects in the vi examples

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| Step06-b11 | Step06.md, `:0,$s/this/that/` and the same range in later examples | Line 0 is not a line. Vim treats `0,$` as `1,$`, but strict `vi` programs reject it | The book now writes `:1,$` (and says `%` is the same). Before: `0,$`. After: `1,$`. Same result in the buffer | X-vi-substitute-zero, X-vi-substitute |
| Step06-b26 | Step06.md, marks note, `:0,2s/This/That/` | The note says this range covers the first three lines. Vim reads it as lines 1 to 2, so only two lines change | The book now writes `:1,3s/This/That/`. Before: 2 lines change. After: 3 lines change | X-vi-marks |
| Step06-b31 | Step06.md, `sed 's/www.mysite.com/...'` | The unescaped `.` matches any character, so `wwwXmysiteYcom` also changes | The exercise shows the effect and the escaped form. The book command stays as written | X-vi-sed |
