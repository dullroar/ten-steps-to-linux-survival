---
id: 02-audit-start
status: done
depends_on: [01-coverage-contract]
touches:
  - exercises/linux/coverage/catalog/start.tsv
lane: none
gate: python3 exercises/linux/coverage/check.py audit start
requirements: [R1, R3]
claimed_by: ""
claimed_at: ""
evidence: "Gate: python3 exercises/linux/coverage/check.py audit start -> audit ok: start, 104 rows, 0 problems (2026-12-01). Counts: artwork 2, check 12, error 4, exercise 56, keys 11, narrative 1, platform-excluded 7, script 5, variation 6; blocked 0. Difficult row: C-Step01-013 (Step01.md:154 ./hello.sh with a missing interpreter): the book prints the old bad interpreter wording; bash 5.2.21 prints cannot execute: required file not found with status 127, so the row expects 127 and that wording."
---

# Inventory the reader actions in Step-1.md, Step00.md, Step01.md, Colophon.md

Read `Step-1.md`, `Step00.md`, `Step01.md`, `Colophon.md` at the planning baseline and the current sources. Apply the contract in `exercises/linux/coverage/README.md`. Read each section including tables and prose. Match the prompt conventions, ps tree, SSH login with/without a username, shebang and execute bit, PATH lookup, quoting, history and completion. Use a real interactive Bash PTY where behavior depends on readline. Check the Linux portion of mixed-platform comparisons and distinguish historical uname output from the command that produced it.

Write one catalog shard. For each runnable action record the printed sequence, reader-visible setup, tools/services, expected effect or error, and which existing case actually proves it. List gaps, dependencies and difficult cases explicitly. Record an explanation for each exclusion. Run the audit gate and include counts by disposition and one difficult row in evidence. This gate proves an inventory exists. Execution evidence belongs to the lab steps.

## Resume notes

Record the last verified result and the next action here if interrupted.
