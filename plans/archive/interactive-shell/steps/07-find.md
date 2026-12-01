---
id: 07-find
status: done
depends_on: [03-verifier]
touches:
  - Step03.md
  - exercises/linux/cases/find/*
lane: none
gate: python3 exercises/linux/verify.py find
requirements: [R1, R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:46:14Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Find files by their attributes

Use Foo to compare searches by name and type. Show how quoting changes what the shell passes to find. Assert matched paths independent of traversal order.

Read the inventory rows for Step03.md. Put the exercise beside the original explanation. Give the reader the starting state, exact action, one variation and a visible way to check the result. Preserve the original wording around each edit. Cover every assigned worked example and attach its inventory ID to the case. Correct any discrepancy reproduced from the example and record the before/after evidence. Keep generated files for the build step.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
