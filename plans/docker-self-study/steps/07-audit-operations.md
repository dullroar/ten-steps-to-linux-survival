---
id: 07-audit-operations
status: done
depends_on: [01-coverage-contract]
touches:
  - exercises/linux/coverage/catalog/operations.tsv
lane: none
gate: python3 exercises/linux/coverage/check.py audit operations
requirements: [R1, R3]
claimed_by: ""
claimed_at: ""
evidence: "Gate `python3 exercises/linux/coverage/check.py audit operations` on 2026-12-01: `audit operations: 94 rows (blocked 1, check 6, error 3, exercise 57, keys 8, narrative 4, output 4, variation 11), 0 problem(s)` then `audit ok: operations, 94 rows`. All 18 legacy IDs (Step08-b01 to b11, Step09-b01 to b07) are linked. One row is blocked: C-Step08-045 (`dmesg` fails in an unprivileged container, owner decision needed). Difficult row C-Step08-009 (the `ps -A | grep vi | kill` fence): the printed pipeline must fail on purpose; the row is an error with a vi-decoy process and checks that kill reports an error and the decoy survives. Two rows run as root (`ls -l /proc/1`, `cat /proc/1/io`, plus `mandb`)."
---

# Inventory the reader actions in Step08.md, Step09.md

Read `Step08.md`, `Step09.md` at the planning baseline and the current sources. Apply the contract in `exercises/linux/coverage/README.md`. Read each section including tables and prose. Audit process trees, jobs, signals, top, log following and rotation, temp files, man sections, info, apropos and pagers. Find instructions in tables and prose as well as sessions. Record variable fields such as PID and timestamp.

Write one catalog shard. For each runnable action record the printed sequence, reader-visible setup, tools/services, expected effect or error, and which existing case actually proves it. List gaps, dependencies and difficult cases explicitly. Record an explanation for each exclusion. Run the audit gate and include counts by disposition and one difficult row in evidence. This gate proves an inventory exists. Execution evidence belongs to the lab steps.

## Addendum 2026-12-01

Owner decision: C-Step08-045 (`dmesg`) is no longer blocked. It is now kind `error`, status 1, stderr `dmesg: read kernel buffer failed: Operation not permitted`, no CAP_SYSLOG. The operations lab step adds one explanatory sentence to Step08. Gate re-run: `audit operations` ok with no blocked row (counts now blocked 0, error 4); `test_check.py` passes.

## Resume notes

Record the last verified result and the next action here if interrupted.
