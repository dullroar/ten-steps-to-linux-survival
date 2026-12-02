---
id: 17-lab-admin
status: done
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
evidence: "2026-12-01: bash exercises/linux/env/docker.sh check admin exits 0, twice in a row (check admin: PASS; results admin: 121 rows, 0 problems; replay 117 pass in 15 container scenarios plus 2 host machine rows = 119 bound rows, 8 intended errors; legacy scripts and appendix groups pass; audit admin ok; check_inventory ok). Pair: sudo apt-get install traceroute with traceroute absent before -> status 0, Setting up traceroute, traceroute --version and a loopback trace run. Adaptations: installrdp built from a local bare repository with a trimmed package list and a tee fix for sudo echo >; find pattern quoting; command-not-found and quoted ls notes; reboot/shutdown in the finit lab machine (note in Step10.md). See labs/admin/README.md."
---

# Make the admin examples work at the reader’s prompt

Read the frozen `admin.tsv` catalog and `Step10.md`, `Appendices.md`. Implement the missing fixtures, source-to-command mapping and assertions under `exercises/linux/labs/admin/` using the image contract. Reuse the existing scripts and appendix cases when they prove the same printed command and result. Use real package tooling with a tiny local repository and a deliberately installed/absent package. For the source-build example, stage an actual local source tree or mirror and check the built program. Account explicitly for obsolete dependencies, privileged actions and reboot/shutdown semantics under R3. A tool that merely echoes success does not prove an installation.

Run each sequence from its printed starting state. Supply input and check the result at the point the reader would see it. Include intended errors, variations, reset and any state carried forward. Expose every fixture the replay uses to the learner through the same startup or documented preparation command. For a stale example, record the original text and the reproduced failure, apply R3 and keep the original catalog ID bound to the final printed action. Keep book edits local and minimal. Check affected legacy case groups after editing their sources. Record count, one exact command/result pair and any adaptation in evidence.

## Resume notes

Record the last verified result and the next action here if interrupted.

## Addendum 2026-12-02: reboot row no longer depends on PID values

Flaky assertion `cron1 != cron0` (C-Step10-055) removed: after a reboot the machine has a new PID namespace and finit starts services in the same order, so equal PIDs are legitimate. Replacement in `machines/box/replay_host.py`: `services_restarted()` takes the start time (field 22 of /proc/PID/stat) of PID 1 and of cron and labsvc before and after the reboot, and passes only if each service's new start is later than its old start and not earlier than the new init's start (and the new init started after the old one). All other assertions of the row are unchanged; the shutdown row only prints PIDs in messages and never compares them. Negative demonstration: unit test of the function: equal PIDs with new start times pass; unchanged service start times, a service older than the new init, a missing service (start 0) or garbage all fail. Proof: 30 sequential `docker.sh check admin` runs (the harness cannot run the machine replay alone), 14 more in a second loop running concurrently with the first; 44 of 44 PASS (logs under logs/17/, A-*.log and B-*.log).
