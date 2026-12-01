---
id: 04-audit-search
status: done
depends_on: [01-coverage-contract]
touches:
  - exercises/linux/coverage/catalog/search.tsv
lane: none
gate: python3 exercises/linux/coverage/check.py audit search
requirements: [R1, R3]
claimed_by: ""
claimed_at: ""
evidence: "2026-12-01 gate python3 exercises/linux/coverage/check.py audit search: audit ok: search, 189 rows (exercise 145, variation 20, check 12, error 7, script 2, keys 1, output 2). IDs C-Step04-053 to -055 are a gap (removed, never reused). Difficult row C-Step04-014: echo cart | grep -c ca*t, kind error, status 1, stdout 0 (a no-match count exits 1). Execution evidence belongs to the lab steps."
---

# Inventory the reader actions in Step03.md, Step04.md, Step05.md

Read `Step03.md`, `Step04.md`, `Step05.md` at the planning baseline and the current sources. Apply the contract in `exercises/linux/coverage/README.md`. Read each section including tables and prose. Trace every find expression, grep option and pipeline stage, including prose variations, stderr, redirects, tee and the supplier totals. Identify which named trees, invoice duplicates, log lines and no-match inputs each command needs.

Write one catalog shard. For each runnable action record the printed sequence, reader-visible setup, tools/services, expected effect or error, and which existing case actually proves it. List gaps, dependencies and difficult cases explicitly. Record an explanation for each exclusion. Run the audit gate and include counts by disposition and one difficult row in evidence. This gate proves an inventory exists. Execution evidence belongs to the lab steps.

## Resume notes

Step complete. The audit gate passes. Lab step 13 fills bindings and fixtures.
