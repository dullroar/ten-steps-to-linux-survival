---
id: 11-lab-start
status: pending
depends_on: [09-reader-image, 15-lab-network]
touches:
  - Step-1.md
  - Step00.md
  - Step01.md
  - Colophon.md
  - exercises/linux/labs/start/*
  - exercises/linux/cases/intro/*
  - exercises/linux/cases/shell/*
lane: none
gate: bash exercises/linux/env/docker.sh check start
requirements: [R1, R2, R3]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Make the start examples work at the reader’s prompt

Read the frozen `start.tsv` catalog and `Step-1.md`, `Step00.md`, `Step01.md`, `Colophon.md`. Implement the missing fixtures, source-to-command mapping and assertions under `exercises/linux/labs/start/` using the image contract. Reuse the existing intro and shell cases when they prove the same printed command and result. Reuse the SSH endpoint delivered by the network lane. Check a login and return to the original shell. Include first-time host setup separately from commands typed inside the lab.

Run each sequence from its printed starting state. Supply input and check the result at the point the reader would see it. Include intended errors, variations, reset and any state carried forward. Expose every fixture the replay uses to the learner through the same startup or documented preparation command. For a stale example, record the original text and the reproduced failure, apply R3 and keep the original catalog ID bound to the final printed action. Keep book edits local and minimal. Check affected legacy case groups after editing their sources. Record count, one exact command/result pair and any adaptation in evidence.

## Resume notes

Record the last verified result and the next action here if interrupted.
