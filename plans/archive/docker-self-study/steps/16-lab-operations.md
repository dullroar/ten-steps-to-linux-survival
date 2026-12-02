---
id: 16-lab-operations
status: done
depends_on: [09-reader-image]
touches:
  - Step08.md
  - Step09.md
  - exercises/linux/labs/operations/*
  - exercises/linux/cases/process/*
  - exercises/linux/cases/help/*
lane: none
gate: bash exercises/linux/env/docker.sh check operations
requirements: [R1, R2, R3]
claimed_by: ""
claimed_at: ""
evidence: "Gate: bash exercises/linux/env/docker.sh check operations, 2026-12-01, PASS twice in a row (also check files PASS after the shared /var/log/dmesg line). Counts: 87 bound rows passed (58 exercise, 6 check, 11 variation, 8 keys, 4 intended errors: C-Step08-009, -017, C-Step09-037 and C-Step08-045 dmesg), 8 scenarios, 95 catalog rows (8 narrative/output without result), legacy process and help groups 10/10 ok, check_inventory ok, audit ok. One exact pair: C-Step08-016 on a real pty runs `kill $!` on the sleep 61 child of the interactive bash: status 0, no output, the child leaves /proc, and the shell prints `[1]+  Terminated              sleep 61` (SIGTERM). Adaptations (README of the lab): kill default SIGTERM, cut field 2 empty, grep vi does not match grep, kill %1 added (new row C-Step08-056), top delay 3 s and q not Q, head -20 hides status, info 7.1 header, info man error, dmesg intended error (CAP_SYSLOG never granted), groff and editorconfig packages, EXT4 line added to /var/log/dmesg."
---

# Make the operations examples work at the reader’s prompt

Read the frozen `operations.tsv` catalog and `Step08.md`, `Step09.md`. Implement the missing fixtures, source-to-command mapping and assertions under `exercises/linux/labs/operations/` using the image contract. Reuse the existing process and help cases when they prove the same printed command and result. Seed recognizable logs and man/info pages with a working index. Start a real disposable child, observe it, send the specified signal and check that child. Bound watchers and pagers. Confirm help search returns the intended page, not merely a successful exit.

Run each sequence from its printed starting state. Supply input and check the result at the point the reader would see it. Include intended errors, variations, reset and any state carried forward. Expose every fixture the replay uses to the learner through the same startup or documented preparation command. For a stale example, record the original text and the reproduced failure, apply R3 and keep the original catalog ID bound to the final printed action. Keep book edits local and minimal. Check affected legacy case groups after editing their sources. Record count, one exact command/result pair and any adaptation in evidence.

## Resume notes

Done 2026-12-01: gate passes twice, nothing left to do. Lab: exercises/linux/labs/operations/ (README.md explains lessons, fixtures, adaptations).
