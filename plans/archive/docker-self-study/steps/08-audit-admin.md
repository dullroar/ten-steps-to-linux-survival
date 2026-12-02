---
id: 08-audit-admin
status: done
depends_on: [01-coverage-contract]
touches:
  - exercises/linux/coverage/catalog/admin.tsv
lane: none
gate: python3 exercises/linux/coverage/check.py audit admin
requirements: [R1, R3]
claimed_by: ""
claimed_at: ""
evidence: "Gate: python3 exercises/linux/coverage/check.py audit admin -> audit ok: admin, 120 rows, 0 problems (2026-12-01). By kind: exercise 89, error 8, variation 8, check 8, keys 2, output 2, blocked 2, script 1 (Step10.md 102 rows, Appendices.md 18). Step10.md and Appendices.md are identical at b30be8b and now, so base_loc equals cur_loc. Blocked: C-Step10-055 (sudo reboot) and C-Step10-056 (sudo shutdown -h now). Difficult row: C-Appendices-017 (Appendices.md:523, the installrdp script): dated packages and a dead git:// URL, plus sudo echo redirections that fail for a non-root user; the lab needs a root environment, a local apt repository, a local git repository and a real CMake source tree. Addendum 2026-12-01: the owner decided the two blocked rows. C-Step10-055 and C-Step10-056 are now bound exercise rows (status 0, the command's own status) that run in a disposable lab machine container with a real init as PID 1; session end, machine halt or restart, boot marker and persistent file are the observables. Gate re-run: audit ok: admin, 120 rows, no blocked NOTE; by kind: exercise 91, error 8, variation 8, check 8, keys 2, output 2, script 1."
---

# Inventory the reader actions in Step10.md, Appendices.md

Read `Step10.md`, `Appendices.md` at the planning baseline and the current sources. Apply the contract in `exercises/linux/coverage/README.md`. Read each section including tables and prose. Trace package and service administration, dpkg files, cron, locate, loops, signals, PATH, exit codes, appendix one-liners and the historical FreeRDP build. Check examples in cheat-sheet tables. Distinguish a glossary entry from an instruction with operands.

Write one catalog shard. For each runnable action record the printed sequence, reader-visible setup, tools/services, expected effect or error, and which existing case actually proves it. List gaps, dependencies and difficult cases explicitly. Record an explanation for each exclusion. Run the audit gate and include counts by disposition and one difficult row in evidence. This gate proves an inventory exists. Execution evidence belongs to the lab steps.

## Resume notes

Record the last verified result and the next action here if interrupted.
