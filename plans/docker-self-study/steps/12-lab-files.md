---
id: 12-lab-files
status: done
depends_on: [09-reader-image]
touches:
  - Step02.md
  - exercises/linux/labs/files/*
  - exercises/linux/cases/files/*
lane: none
gate: bash exercises/linux/env/docker.sh check files
requirements: [R1, R2, R3]
claimed_by: ""
claimed_at: ""
evidence: |
  2026-12-01. Gate: `bash exercises/linux/env/docker.sh check files`, run twice in a row, both exit 0
  ("replay: 379 pass, 0 fail, 0 bound rows without a scenario row"; legacy verifier group files "1 of 1 groups
  passed"; "results ok: files, 386 rows", "check files: PASS"). Counts: 379 bound rows passed (316 exercise,
  23 check, 16 variation, 14 error, 5 script, 5 keys), 14 intended errors with their own status and diagnostic,
  16 scenarios, 1428 assertions; 7 rows are narrative or platform text (034, 084, 200, 209, 249, 336, 358).
  `check.py audit files` ok after the chapter and shard edits; `check_inventory.py` ok (283 entries).
  Pair: C-Step02-216, `./foo` at the root prompt of the root exercise environment, expected 126, observed 126,
  diagnostic `bash: line 80: ./foo: Permission denied` (mode 644, even root cannot run it); C-Step02-237 is the
  same failure as the learner (no capabilities). Adaptations (details in exercises/linux/labs/files/README.md):
  book `cd scratch` -> `cd ~/practice/scratch` (C-Step02-223, original fails from Lab/Baz with status 1);
  less Note now names `/ ? n N G g` (bare `p` and `0` are not the vi keys; C-Step02-036); locale Note says
  `sort -k 3 *` ends with Combine brakes in the image (C-Step02-064); `diff Step02.bak Step02.md` runs as
  printed on lesson fixtures (C-Step02-371); account myuser/mygroup, git user and group, /var/log/dmesg and
  syslog provisioned. runtime.conf: tmpfs /mnt/files-disk 8m only (a real device boundary for df and ln).
---

# Make the files examples work at the reader’s prompt

Read the frozen `files.tsv` catalog and `Step02.md`. Implement the missing fixtures, source-to-command mapping and assertions under `exercises/linux/labs/files/` using the image contract. Reuse the existing files cases when they prove the same printed command and result. Use real GNU tools, including the zip tools. Check archive members and extracted bytes, link counts and targets, and diff's meaningful nonzero status. Give the learner a real cross-device boundary when required. Keep any mount demonstration within container isolation.

Run each sequence from its printed starting state. Supply input and check the result at the point the reader would see it. Include intended errors, variations, reset and any state carried forward. Expose every fixture the replay uses to the learner through the same startup or documented preparation command. For a stale example, record the original text and the reproduced failure, apply R3 and keep the original catalog ID bound to the final printed action. Keep book edits local and minimal. Check affected legacy case groups after editing their sources. Record count, one exact command/result pair and any adaptation in evidence.

## Resume notes

Done. Last verified result: `docker.sh check files` passes twice (2026-12-01). Nothing is left to do.
Rerun one scenario while editing with the command in exercises/linux/labs/files/README.md.
