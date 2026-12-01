---
id: 06-files
status: done
depends_on: [03-verifier]
touches:
  - Step02.md
  - exercises/linux/cases/files/*
lane: none
gate: python3 exercises/linux/verify.py files
requirements: [R1, R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:45:04Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Work with files, links and archives

Exercise file operations and permissions inside Foo. Inspect archive members and distinguish symlinks from hard links by behavior. Confine deletion to disposable fixtures.

Read the inventory rows for Step02.md. Put the exercise beside the original explanation. Give the reader the starting state, exact action, one variation and a visible way to check the result. Preserve the original wording around each edit. Cover every assigned worked example and attach its inventory ID to the case. Correct any discrepancy reproduced from the example and record the before/after evidence. Keep generated files for the build step.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
