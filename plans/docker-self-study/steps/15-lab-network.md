---
id: 15-lab-network
status: pending
depends_on: [09-reader-image]
touches:
  - Step07.md
  - exercises/linux/labs/network/*
  - exercises/linux/cases/network/*
lane: none
gate: bash exercises/linux/env/docker.sh check network
requirements: [R1, R2, R3]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Make the network examples work at the reader’s prompt

Read the frozen `network.tsv` catalog and `Step07.md`. Implement the missing fixtures, source-to-command mapping and assertions under `exercises/linux/labs/network/` using the image contract. Reuse the existing network cases when they prove the same printed command and result. Own local endpoints shared with the introduction. Exercise real clients against a loopback service or an internal peer. Check 200/404, message capture, remote login and transferred bytes, rsync dry-run and deletion. Use fresh ephemeral host keys, names and mailboxes, readiness probes and bounded teardown. Keep the book's remote-script demonstration harmless.

Run each sequence from its printed starting state. Supply input and check the result at the point the reader would see it. Include intended errors, variations, reset and any state carried forward. Expose every fixture the replay uses to the learner through the same startup or documented preparation command. For a stale example, record the original text and the reproduced failure, apply R3 and keep the original catalog ID bound to the final printed action. Keep book edits local and minimal. Check affected legacy case groups after editing their sources. Record count, one exact command/result pair and any adaptation in evidence.

## Resume notes

Record the last verified result and the next action here if interrupted.
