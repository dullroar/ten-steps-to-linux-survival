---
id: 11-network
status: done
depends_on: [03-verifier]
touches:
  - Step07.md
  - exercises/linux/cases/network/*
lane: none
gate: python3 exercises/linux/verify.py network
requirements: [R1, R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:50:43Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Practice the networking examples locally

Use loopback or saved request, mail and configuration fixtures for observations that usually need a remote service. Identify any optional live equivalent. Verify the core lesson with external networking disabled and ordinary user rights.

Read the inventory rows for Step07.md. Put the exercise beside the original explanation. Give the reader the starting state, exact action, one variation and a visible way to check the result. Preserve the original wording around each edit. Cover every assigned worked example and attach its inventory ID to the case. Correct any discrepancy reproduced from the example and record the before/after evidence. Keep generated files for the build step.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
