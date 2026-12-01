---
id: 16-lab-operations
status: pending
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
evidence: ""
---

# Make the operations examples work at the reader’s prompt

Read the frozen `operations.tsv` catalog and `Step08.md`, `Step09.md`. Implement the missing fixtures, source-to-command mapping and assertions under `exercises/linux/labs/operations/` using the image contract. Reuse the existing process and help cases when they prove the same printed command and result. Seed recognizable logs and man/info pages with a working index. Start a real disposable child, observe it, send the specified signal and check that child. Bound watchers and pagers. Confirm help search returns the intended page, not merely a successful exit.

Run each sequence from its printed starting state. Supply input and check the result at the point the reader would see it. Include intended errors, variations, reset and any state carried forward. Expose every fixture the replay uses to the learner through the same startup or documented preparation command. For a stale example, record the original text and the reproduced failure, apply R3 and keep the original catalog ID bound to the final printed action. Keep book edits local and minimal. Check affected legacy case groups after editing their sources. Record count, one exact command/result pair and any adaptation in evidence.

## Resume notes

Record the last verified result and the next action here if interrupted.
