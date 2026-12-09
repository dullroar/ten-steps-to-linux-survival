---
gist: "Read when: you run or change the plan preflight checker of this repository."
---

# Plan preflight

Run the checker before the first run of a plan and after each change of its steps.

```bash
python3 scripts/plan_preflight.py plans/<plan>
```

CI runs `python3 scripts/plan_preflight.py --all`. Exit 0 is a pass. Exit 1 is a conflict.
