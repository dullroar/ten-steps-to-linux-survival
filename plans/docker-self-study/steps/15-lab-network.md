---
id: 15-lab-network
status: done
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
evidence: "2026-12-01: `bash exercises/linux/env/docker.sh check network` exits 0, twice in a row (report on the host under the lab state directory). 107 bound rows pass (kinds exercise 74, check 9, variation 13, keys 7, error 3, script 1) in 23 scenarios; the 2 output rows need no result; the 9 legacy network cases pass; `check.py results network` reports 0 problems; `check.py audit network` and `check_inventory.py` pass (no chapter edit). Intended errors: C-Step07-020 (apt-get update as learner: status 100, 'E: Could not open lock file /var/lib/apt/lists/lock - open (13: Permission denied)'), C-Step07-024 and 027 (cat: Permission denied, status 1). One exact pair: C-Step07-054 runs the printed `email --blank-mail --subject ... --smtp-server smtp --attach badfiles.csv ...` with the printed recipient (upstream eMail 3.2.3-git built from checksum-pinned sources) and gets status 0; mailcheck.py then finds exactly one message in the SMTP sink with that Subject, the printed From name and address in the From header, the printed envelope recipient and an attachment badfiles.csv with the file's exact bytes. Adaptations: no book edits; names resolve to local endpoints; getent localhost provisioning; email built from source; local file: apt repository for the sudo row; see labs/network/README.md."
---

# Make the network examples work at the reader’s prompt

Read the frozen `network.tsv` catalog and `Step07.md`. Implement the missing fixtures, source-to-command mapping and assertions under `exercises/linux/labs/network/` using the image contract. Reuse the existing network cases when they prove the same printed command and result. Own local endpoints shared with the introduction. Exercise real clients against a loopback service or an internal peer. Check 200/404, message capture, remote login and transferred bytes, rsync dry-run and deletion. Use fresh ephemeral host keys, names and mailboxes, readiness probes and bounded teardown. Keep the book's remote-script demonstration harmless.

Run each sequence from its printed starting state. Supply input and check the result at the point the reader would see it. Include intended errors, variations, reset and any state carried forward. Expose every fixture the replay uses to the learner through the same startup or documented preparation command. For a stale example, record the original text and the reproduced failure, apply R3 and keep the original catalog ID bound to the final printed action. Keep book edits local and minimal. Check affected legacy case groups after editing their sources. Record count, one exact command/result pair and any adaptation in evidence.

## Resume notes

Done 2026-12-01. Gate passes twice. Nothing left to do for this step except the orchestrator review. Step 11 reuses the SSH peer with the four-file wrapper described in labs/network/README.md (the launcher cannot share a peer across groups).
