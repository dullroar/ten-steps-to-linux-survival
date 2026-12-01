---
id: 13-lab-search
status: pending
depends_on: [09-reader-image]
touches:
  - Step03.md
  - Step04.md
  - Step05.md
  - exercises/linux/labs/search/*
  - exercises/linux/cases/find/*
  - exercises/linux/cases/grep/*
  - exercises/linux/cases/pipes/*
lane: none
gate: bash exercises/linux/env/docker.sh check search
requirements: [R1, R2, R3]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Make the search examples work at the reader’s prompt

Read the frozen `search.tsv` catalog and `Step03.md`, `Step04.md`, `Step05.md`. Implement the missing fixtures, source-to-command mapping and assertions under `exercises/linux/labs/search/` using the image contract. Reuse the existing find and grep and pipes cases when they prove the same printed command and result. Seed the exact tree under the starting directory in the book. Check filenames, matching rows, totals and the destination of each stream. Include one fresh run and one ordered sequence that consumes previous output.

Run each sequence from its printed starting state. Supply input and check the result at the point the reader would see it. Include intended errors, variations, reset and any state carried forward. Expose every fixture the replay uses to the learner through the same startup or documented preparation command. For a stale example, record the original text and the reproduced failure, apply R3 and keep the original catalog ID bound to the final printed action. Keep book edits local and minimal. Check affected legacy case groups after editing their sources. Record count, one exact command/result pair and any adaptation in evidence.

## Resume notes

Record the last verified result and the next action here if interrupted.
