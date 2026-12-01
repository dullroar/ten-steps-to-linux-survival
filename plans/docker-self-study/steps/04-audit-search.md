---
id: 04-audit-search
status: blocked
depends_on: [01-coverage-contract]
touches:
  - exercises/linux/coverage/catalog/search.tsv
lane: none
gate: python3 exercises/linux/coverage/check.py audit search
requirements: [R1, R3]
claimed_by: ""
claimed_at: ""
evidence: "2026-12-01 gate python3 exercises/linux/coverage/check.py audit search (from worktree root): 192 rows (exercise 145, variation 20, check 12, error 7, script 2, keys 1, output 5), 3 problems left. All three are checker false positives: Step04.md lines 273, 276 and 278 are output lines of the recursive grep example (for example ./FileCheckers/otschecker:# pdfinfo, too.) that DECORATED_PROMPT reads as prompted commands, so an output row is refused (FAIL excludes the command at line 273). Difficult row C-Step04-014: echo cart | grep -c ca*t, kind error, status 1, stdout 0 (a no-match count exits 1). Not done: the gate does not pass."
---

# Inventory the reader actions in Step03.md, Step04.md, Step05.md

Read `Step03.md`, `Step04.md`, `Step05.md` at the planning baseline and the current sources. Apply the contract in `exercises/linux/coverage/README.md`. Read each section including tables and prose. Trace every find expression, grep option and pipeline stage, including prose variations, stderr, redirects, tee and the supplier totals. Identify which named trees, invoice duplicates, log lines and no-match inputs each command needs.

Write one catalog shard. For each runnable action record the printed sequence, reader-visible setup, tools/services, expected effect or error, and which existing case actually proves it. List gaps, dependencies and difficult cases explicitly. Record an explanation for each exclusion. Run the audit gate and include counts by disposition and one difficult row in evidence. This gate proves an inventory exists. Execution evidence belongs to the lab steps.

## Resume notes

Last verified result (2026-12-01): catalog/search.tsv has 192 rows and every other audit check passes. Three FAIL lines remain: C-Step04-053, C-Step04-054 and C-Step04-055 (Step04.md lines 273, 276, 278). They are output lines that the checker reads as commands (regex DECORATED_PROMPT matches a path with a colon and a hash, such as ./FileCheckers/pdfchecker: # pdfinfo). The rows are kept as kind output on purpose. Next action: the orchestrator fixes the checker (or rules on the three rows), then re-run the gate and set status done.
