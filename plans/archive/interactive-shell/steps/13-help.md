---
id: 13-help
status: done
depends_on: [03-verifier]
touches:
  - Step09.md
  - exercises/linux/cases/help/*
lane: none
gate: python3 exercises/linux/verify.py help
requirements: [R1, R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:51:48Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Find command help and interpret it

Give readers a lookup task with a checkable answer. Declare man-page dependencies and handle localized or missing optional pages in the instructions. Keep the online references useful for readers who want them.

Read the inventory rows for Step09.md. Put the exercise beside the original explanation. Give the reader the starting state, exact action, one variation and a visible way to check the result. Preserve the original wording around each edit. Cover every assigned worked example and attach its inventory ID to the case. Correct any discrepancy reproduced from the example and record the before/after evidence. Keep generated files for the build step.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
