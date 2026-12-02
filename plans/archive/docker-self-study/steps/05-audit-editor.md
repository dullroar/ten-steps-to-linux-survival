---
id: 05-audit-editor
status: done
depends_on: [01-coverage-contract]
touches:
  - exercises/linux/coverage/catalog/editor.tsv
lane: none
gate: python3 exercises/linux/coverage/check.py audit editor
requirements: [R1, R3]
claimed_by: ""
claimed_at: ""
evidence: "Gate: python3 exercises/linux/coverage/check.py audit editor -> audit ok: editor, 151 rows, 0 problems (2026-12-01). By kind: keys 69, exercise 29, output 19, variation 15, check 12, narrative 4, glossary 2, error 1; no blocked, no platform-excluded. Step06.md is identical at b30be8b and now, so base_loc equals cur_loc. Difficult row: C-Step06-030 (Step06.md:162, arrow keys in insert mode): the book shows garbage A lines from Cygwin, modern vim moves the cursor, so the replay must record which outcome occurred and assert either one."
---

# Inventory the reader actions in Step06.md

Read `Step06.md` at the planning baseline and the current sources. Apply the contract in `exercises/linux/coverage/README.md`. Read each section including tables and prose. Catalogue keystrokes, prompts, normal/insert/Ex modes, terminator keys, file contents, line endings, cursor positions, search, marks, filters and the ed session. Separate the input keys from screen text.

Write one catalog shard. For each runnable action record the printed sequence, reader-visible setup, tools/services, expected effect or error, and which existing case actually proves it. List gaps, dependencies and difficult cases explicitly. Record an explanation for each exclusion. Run the audit gate and include counts by disposition and one difficult row in evidence. This gate proves an inventory exists. Execution evidence belongs to the lab steps.

## Resume notes

Record the last verified result and the next action here if interrupted.
