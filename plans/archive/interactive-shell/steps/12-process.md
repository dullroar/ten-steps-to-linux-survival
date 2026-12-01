---
id: 12-process
status: done
depends_on: [03-verifier]
touches:
  - Step08.md
  - exercises/linux/cases/process/*
lane: none
gate: python3 exercises/linux/verify.py process
requirements: [R1, R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:48:22Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Observe a process and read its log

Start a throwaway process owned by the exercise, capture its PID, inspect its output and stop only that child. Check cleanup on error. Use sample logs for machine-specific examples.

Read the inventory rows for Step08.md. Put the exercise beside the original explanation. Give the reader the starting state, exact action, one variation and a visible way to check the result. Preserve the original wording around each edit. Cover every assigned worked example and attach its inventory ID to the case. Correct any discrepancy reproduced from the example and record the before/after evidence. Keep generated files for the build step.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
