---
id: 12-lab-files
status: pending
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
evidence: ""
---

# Make the files examples work at the reader’s prompt

Read the frozen `files.tsv` catalog and `Step02.md`. Implement the missing fixtures, source-to-command mapping and assertions under `exercises/linux/labs/files/` using the image contract. Reuse the existing files cases when they prove the same printed command and result. Use real GNU tools, including the zip tools. Check archive members and extracted bytes, link counts and targets, and diff's meaningful nonzero status. Give the learner a real cross-device boundary when required. Keep any mount demonstration within container isolation.

Run each sequence from its printed starting state. Supply input and check the result at the point the reader would see it. Include intended errors, variations, reset and any state carried forward. Expose every fixture the replay uses to the learner through the same startup or documented preparation command. For a stale example, record the original text and the reproduced failure, apply R3 and keep the original catalog ID bound to the final printed action. Keep book edits local and minimal. Check affected legacy case groups after editing their sources. Record count, one exact command/result pair and any adaptation in evidence.

## Resume notes

Record the last verified result and the next action here if interrupted.
