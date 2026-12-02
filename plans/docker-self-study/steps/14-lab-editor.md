---
id: 14-lab-editor
status: done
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
evidence: "2026-12-01: `bash exercises/linux/env/docker.sh check editor` passed three times in a row (3m04s each; no container of this run left over). Tail: `results editor: 151 rows (check 12, error 1, exercise 29, glossary 2, keys 69, narrative 4, output 19, variation 15), 0 problem(s)`; `check editor: PASS`. Counts: 126 bound rows passed (69 keys, 29 exercise, 12 check, 15 variation, 1 intended error), 9 scenarios, 17 lessons; legacy vi group 10/10 ok; audit editor ok; check_inventory ok. One pair: row C-Step06-024 types `vi q.txt`, `x`, `:q` on a real PTY (xterm-256color, 24x80, vim.basic 9.1 as vi) and the screen shows `E37: No write since last change (add ! to override)` with the buffer still open; `:q!` then exits 0 and q.txt keeps its bytes `abcd` plus newline. Adaptations (Step06.md, one sentence each, line count unchanged): `:q` no longer said to quit without saving (E37); `view` still allows typing, refuses the write with E45; arrow keys in insert mode move the cursor today (the stray A lines were an old terminal); Ctrl-G shows file name and position, line and column are the ruler; `[dos]` wording; `grep -c` prints 0 and exits 1; reopened files start where they were left (~/.viminfo); nano 7.2 versus the 2.2.6 picture. Catalog (d) corrections: rows 006, 016, 029, 030, 045, 072, 129, 131 (listed in the lab README and the report)."
---

# Make the editor examples work at the reader’s prompt

Read the frozen `editor.tsv` catalog and `Step06.md`. Implement the missing fixtures, source-to-command mapping and assertions under `exercises/linux/labs/editor/` using the image contract. Reuse the existing vi cases when they prove the same printed command and result. Use a real PTY with the reader's editor, TERM and startup settings. Verify resulting bytes, cursor/search observations and undo where taught. A batch Ex case is useful additional evidence for a real interactive vi session.

Run each sequence from its printed starting state. Supply input and check the result at the point the reader would see it. Include intended errors, variations, reset and any state carried forward. Expose every fixture the replay uses to the learner through the same startup or documented preparation command. For a stale example, record the original text and the reproduced failure, apply R3 and keep the original catalog ID bound to the final printed action. Keep book edits local and minimal. Check affected legacy case groups after editing their sources. Record count, one exact command/result pair and any adaptation in evidence.

## Resume notes

Done. Last verified 2026-12-01: the gate passes (three runs, 3m04s each) after the checker fix for key-only actions (row C-Step06-033) merged from the plan branch. No open work.
