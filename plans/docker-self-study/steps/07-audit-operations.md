---
id: 07-audit-operations
status: pending
depends_on: [01-coverage-contract]
touches:
  - exercises/linux/coverage/catalog/operations.tsv
lane: none
gate: python3 exercises/linux/coverage/check.py audit operations
requirements: [R1, R3]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Inventory the reader actions in Step08.md, Step09.md

Read `Step08.md`, `Step09.md` at the planning baseline and the current sources. Apply the contract in `exercises/linux/coverage/README.md`. Read each section including tables and prose. Audit process trees, jobs, signals, top, log following and rotation, temp files, man sections, info, apropos and pagers. Find instructions in tables and prose as well as sessions. Record variable fields such as PID and timestamp.

Write one catalog shard. For each runnable action record the printed sequence, reader-visible setup, tools/services, expected effect or error, and which existing case actually proves it. List gaps, dependencies and difficult cases explicitly. Record an explanation for each exclusion. Run the audit gate and include counts by disposition and one difficult row in evidence. This gate proves an inventory exists. Execution evidence belongs to the lab steps.

## Resume notes

Record the last verified result and the next action here if interrupted.
