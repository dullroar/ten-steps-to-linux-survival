---
id: 17-lab-admin
status: pending
depends_on: [09-reader-image]
touches:
  - Step10.md
  - Appendices.md
  - exercises/linux/labs/admin/*
  - exercises/linux/cases/scripts/*
  - exercises/linux/cases/appendix/*
lane: none
gate: bash exercises/linux/env/docker.sh check admin
requirements: [R1, R2, R3]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Make the admin examples work at the reader’s prompt

Read the frozen `admin.tsv` catalog and `Step10.md`, `Appendices.md`. Implement the missing fixtures, source-to-command mapping and assertions under `exercises/linux/labs/admin/` using the image contract. Reuse the existing scripts and appendix cases when they prove the same printed command and result. Use real package tooling with a tiny local repository and a deliberately installed/absent package. For the source-build example, stage an actual local source tree or mirror and check the built program. Account explicitly for obsolete dependencies, privileged actions and reboot/shutdown semantics under R3. A tool that merely echoes success does not prove an installation.

Run each sequence from its printed starting state. Supply input and check the result at the point the reader would see it. Include intended errors, variations, reset and any state carried forward. Expose every fixture the replay uses to the learner through the same startup or documented preparation command. For a stale example, record the original text and the reproduced failure, apply R3 and keep the original catalog ID bound to the final printed action. Keep book edits local and minimal. Check affected legacy case groups after editing their sources. Record count, one exact command/result pair and any adaptation in evidence.

## Resume notes

Record the last verified result and the next action here if interrupted.
