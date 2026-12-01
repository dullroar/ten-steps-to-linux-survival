---
id: 03-audit-files
status: done
depends_on: [01-coverage-contract]
touches:
  - exercises/linux/coverage/catalog/files.tsv
lane: none
gate: python3 exercises/linux/coverage/check.py audit files
requirements: [R1, R3]
claimed_by: ""
claimed_at: ""
evidence: "Gate `python3 exercises/linux/coverage/check.py audit files` on 2026-12-01: `audit files: 386 rows (check 23, error 14, exercise 316, keys 5, narrative 6, platform-excluded 1, script 5, variation 16), 0 problem(s)` then `audit ok: files, 386 rows`. test_check.py OK; check_inventory.py ok (283 entries). All 66 legacy Step02-b IDs are linked. No row is blocked. Difficult row C-Step02-223 (`cd scratch` at line 1173): the Try it trail is in ~/practice/Lab/Baz at that point, so the printed command fails with No such file or directory; recorded as an exercise with an adapted: reason and a request for a book text correction. Checker gap: root-prompt lines `# ./foo` (lines 1156, 1162) are not enumerated; they are rows C-Step02-216 and a later one with tag prose."
---

# Inventory the reader actions in Step02.md

Read `Step02.md` at the planning baseline and the current sources. Apply the contract in `exercises/linux/coverage/README.md`. Read each section including tables and prose. Follow Foo and Invoices through the chapter in order. Audit glob expansion, filenames with spaces, working directory, permissions, symbolic and hard links, archives, mounted filesystems and diff. Capture file ownership, umask, absent paths, filesystem boundaries and the state consumed by the next command.

Write one catalog shard. For each runnable action record the printed sequence, reader-visible setup, tools/services, expected effect or error, and which existing case actually proves it. List gaps, dependencies and difficult cases explicitly. Record an explanation for each exclusion. Run the audit gate and include counts by disposition and one difficult row in evidence. This gate proves an inventory exists. Execution evidence belongs to the lab steps.

## Resume notes

Record the last verified result and the next action here if interrupted.
