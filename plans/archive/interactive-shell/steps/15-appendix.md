---
id: 15-appendix
status: done
depends_on: [03-verifier]
touches:
  - Appendices.md
  - Colophon.md
  - exercises/linux/cases/appendix/*
lane: none
gate: python3 exercises/linux/verify.py appendix
requirements: [R1, R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:51:24Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Run the appendix examples

Exercise the appendix pipelines and scripts, cross-reference the cheat sheet, and reconcile duplicates with their chapter cases. Preserve colophon prose and credits.

Read the inventory rows for Appendices.md, Colophon.md. Put the exercise beside the original explanation. Give the reader the starting state, exact action, one variation and a visible way to check the result. Preserve the original wording around each edit. Cover every assigned worked example and attach its inventory ID to the case. Correct any discrepancy reproduced from the example and record the before/after evidence. Keep generated files for the build step.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
