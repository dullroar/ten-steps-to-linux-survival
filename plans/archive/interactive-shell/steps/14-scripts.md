---
id: 14-scripts
status: done
depends_on: [03-verifier]
touches:
  - Step10.md
  - exercises/linux/cases/scripts/*
lane: none
gate: python3 exercises/linux/verify.py scripts
requirements: [R1, R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:51:55Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Try loops, signals and exit codes

Use a small script with predictable input and return codes. Demonstrate system administration topics with disposable inputs or read-only inspection. Check signal handling on a child process and keep package changes outside the core path.

Read the inventory rows for Step10.md. Put the exercise beside the original explanation. Give the reader the starting state, exact action, one variation and a visible way to check the result. Preserve the original wording around each edit. Cover every assigned worked example and attach its inventory ID to the case. Correct any discrepancy reproduced from the example and record the before/after evidence. Keep generated files for the build step.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
