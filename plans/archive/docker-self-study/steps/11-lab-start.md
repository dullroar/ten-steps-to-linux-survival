---
id: 11-lab-start
status: done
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
evidence: "2026-12-01 gate `bash exercises/linux/env/docker.sh check start` exit 0, run twice in a row (image tsl-reader:53e5db7e8827fc89): replay 0 rows failed; legacy intro and shell 2 of 2 groups passed; `results start: 104 rows ... 0 problem(s)`. Counts: 94 bound rows passed (56 exercise, 12 check, 11 keys, 6 variation, 5 script, 4 intended errors: Step-1-016 status 255, Step01-008 and 013 status 127, Step01-055 status 127), 15 scenarios, 10 rows with a disposition and no result. One pair: C-Step-1-016 `ssh myuser%mypassword@remotehost` on a real terminal -> asks `myuser%mypassword@remotehost's password:` three times, ends `Permission denied (publickey,password).`, observed status 255. Adaptations: container git clone from a fixture repository (Step-1.md prints it next to the GitHub URL); ssh user%password note in Step-1.md; Bash 5.2 shebang wording in Step01.md; ~/practice/myscript instead of the author's home path in the two samples; `ls elsewhere/Dis` + Tab (the file had moved); intro/ps case accepts status 1 of `ps -a` (passes with and without a terminal). Details: exercises/linux/labs/start/README.md."
---

# Make the start examples work at the reader’s prompt

Read the frozen `start.tsv` catalog and `Step-1.md`, `Step00.md`, `Step01.md`, `Colophon.md`. Implement the missing fixtures, source-to-command mapping and assertions under `exercises/linux/labs/start/` using the image contract. Reuse the existing intro and shell cases when they prove the same printed command and result. Reuse the SSH endpoint delivered by the network lane. Check a login and return to the original shell. Include first-time host setup separately from commands typed inside the lab.

Run each sequence from its printed starting state. Supply input and check the result at the point the reader would see it. Include intended errors, variations, reset and any state carried forward. Expose every fixture the replay uses to the learner through the same startup or documented preparation command. For a stale example, record the original text and the reproduced failure, apply R3 and keep the original catalog ID bound to the final printed action. Keep book edits local and minimal. Check affected legacy case groups after editing their sources. Record count, one exact command/result pair and any adaptation in evidence.

## Resume notes

Done 2026-12-01. Gate passed twice. Nothing left; see evidence.
