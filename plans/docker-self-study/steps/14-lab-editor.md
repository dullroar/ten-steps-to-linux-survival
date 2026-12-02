---
id: 14-lab-editor
status: in_progress
depends_on: [09-reader-image]
touches:
  - Step06.md
  - exercises/linux/labs/editor/*
  - exercises/linux/cases/vi/*
lane: none
gate: bash exercises/linux/env/docker.sh check editor
requirements: [R1, R2, R3]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Make the editor examples work at the reader’s prompt

Read the frozen `editor.tsv` catalog and `Step06.md`. Implement the missing fixtures, source-to-command mapping and assertions under `exercises/linux/labs/editor/` using the image contract. Reuse the existing vi cases when they prove the same printed command and result. Use a real PTY with the reader's editor, TERM and startup settings. Verify resulting bytes, cursor/search observations and undo where taught. A batch Ex case is useful additional evidence for a real interactive vi session.

Run each sequence from its printed starting state. Supply input and check the result at the point the reader would see it. Include intended errors, variations, reset and any state carried forward. Expose every fixture the replay uses to the learner through the same startup or documented preparation command. For a stale example, record the original text and the reproduced failure, apply R3 and keep the original catalog ID bound to the final printed action. Keep book edits local and minimal. Check affected legacy case groups after editing their sources. Record count, one exact command/result pair and any adaptation in evidence.

## Resume notes

Last verified 2026-12-01: `bash exercises/linux/env/docker.sh check editor` twice (4m14s, 3m04s): replay 126 rows run, 0 failed, 0 bound rows without a scenario; legacy vi group 10/10 ok; no containers left. The only failure is `check.py results`: C-Step06-033 (`action` is `$`, which check.py splits away, so no command can be related to it; the replay itself passes the row: `$` lands on 1,30). Blocked on an orchestrator decision: allow the catalog `action` of C-Step06-033 to be reworded (for example `$ (dollar sign)`), or fix `related()` in check.py. Next action once decided: rerun the gate twice, set status done, fill evidence.
