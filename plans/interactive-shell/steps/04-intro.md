---
id: 04-intro
status: done
depends_on: [03-verifier]
touches:
  - Step-1.md
  - Step00.md
  - exercises/linux/cases/intro/*
lane: none
gate: python3 exercises/linux/verify.py intro
requirements: [R1, R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:41:26Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Introduce the practice shell

Use the original introduction and history to orient readers. Add one short start/check/reset walkthrough. Leave narrative and attribution intact.

Read the inventory rows for Step-1.md, Step00.md. Put the exercise beside the original explanation. Give the reader the starting state, exact action, one variation and a visible way to check the result. Preserve the original wording around each edit. Cover every assigned worked example and attach its inventory ID to the case. Correct any discrepancy reproduced from the example and record the before/after evidence. Keep generated files for the build step.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
