---
id: 03-audit-files
status: pending
depends_on: [01-coverage-contract]
touches:
  - exercises/linux/coverage/catalog/files.tsv
lane: none
gate: python3 exercises/linux/coverage/check.py audit files
requirements: [R1, R3]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Inventory the reader actions in Step02.md

Read `Step02.md` at the planning baseline and the current sources. Apply the contract in `exercises/linux/coverage/README.md`. Read each section including tables and prose. Follow Foo and Invoices through the chapter in order. Audit glob expansion, filenames with spaces, working directory, permissions, symbolic and hard links, archives, mounted filesystems and diff. Capture file ownership, umask, absent paths, filesystem boundaries and the state consumed by the next command.

Write one catalog shard. For each runnable action record the printed sequence, reader-visible setup, tools/services, expected effect or error, and which existing case actually proves it. List gaps, dependencies and difficult cases explicitly. Record an explanation for each exclusion. Run the audit gate and include counts by disposition and one difficult row in evidence. This gate proves an inventory exists. Execution evidence belongs to the lab steps.

## Resume notes

Record the last verified result and the next action here if interrupted.
