---
id: 08-audit-admin
status: pending
depends_on: [01-coverage-contract]
touches:
  - exercises/linux/coverage/catalog/admin.tsv
lane: none
gate: python3 exercises/linux/coverage/check.py audit admin
requirements: [R1, R3]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Inventory the reader actions in Step10.md, Appendices.md

Read `Step10.md`, `Appendices.md` at the planning baseline and the current sources. Apply the contract in `exercises/linux/coverage/README.md`. Read each section including tables and prose. Trace package and service administration, dpkg files, cron, locate, loops, signals, PATH, exit codes, appendix one-liners and the historical FreeRDP build. Check examples in cheat-sheet tables. Distinguish a glossary entry from an instruction with operands.

Write one catalog shard. For each runnable action record the printed sequence, reader-visible setup, tools/services, expected effect or error, and which existing case actually proves it. List gaps, dependencies and difficult cases explicitly. Record an explanation for each exclusion. Run the audit gate and include counts by disposition and one difficult row in evidence. This gate proves an inventory exists. Execution evidence belongs to the lab steps.

## Resume notes

Record the last verified result and the next action here if interrupted.
