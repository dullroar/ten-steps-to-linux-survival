---
id: 04-audit-search
status: pending
depends_on: [01-coverage-contract]
touches:
  - exercises/linux/coverage/catalog/search.tsv
lane: none
gate: python3 exercises/linux/coverage/check.py audit search
requirements: [R1, R3]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Inventory the reader actions in Step03.md, Step04.md, Step05.md

Read `Step03.md`, `Step04.md`, `Step05.md` at the planning baseline and the current sources. Apply the contract in `exercises/linux/coverage/README.md`. Read each section including tables and prose. Trace every find expression, grep option and pipeline stage, including prose variations, stderr, redirects, tee and the supplier totals. Identify which named trees, invoice duplicates, log lines and no-match inputs each command needs.

Write one catalog shard. For each runnable action record the printed sequence, reader-visible setup, tools/services, expected effect or error, and which existing case actually proves it. List gaps, dependencies and difficult cases explicitly. Record an explanation for each exclusion. Run the audit gate and include counts by disposition and one difficult row in evidence. This gate proves an inventory exists. Execution evidence belongs to the lab steps.

## Resume notes

Record the last verified result and the next action here if interrupted.
