---
id: 13-lab-search
status: done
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
evidence: "Gate: bash exercises/linux/env/docker.sh check search, run twice on 2026-12-01, both exit 0 (PASS). Counts: 190 catalog rows, 188 bound rows each with a pass result (12 check, 7 intended errors, 146 exercise, 1 keys on a real PTY, 2 script, 20 variation), 2 output rows not bound; 13 ordered scenarios; legacy groups find grep pipes 14 of 14 ok; check.py results search: 0 problems; audit search ok; check_inventory ok. One exact pair: row C-Step03-026 `find logs -name *.dat` (cwd Foo/Lab, here.dat and other.dat present) -> status 1, stderr ``find: paths must precede expression: `other.dat'`` then ``find: possible unquoted pattern after predicate `-name'?``, stdout empty. Adaptations: Step05 Try it counts 2 and 4 made true by an empty scratch directory (book edit, new row C-Step05-055); passwd.txt isolation by lesson chain; CIFS find asserted as an intended error (status 1, No such file or directory); row 026 observable corrected (no Usage line); 65 legacy: bindings replaced by search/ scenarios. See exercises/linux/labs/search/README.md."
---

# Make the search examples work at the reader’s prompt

Read the frozen `search.tsv` catalog and `Step03.md`, `Step04.md`, `Step05.md`. Implement the missing fixtures, source-to-command mapping and assertions under `exercises/linux/labs/search/` using the image contract. Reuse the existing find and grep and pipes cases when they prove the same printed command and result. Seed the exact tree under the starting directory in the book. Check filenames, matching rows, totals and the destination of each stream. Include one fresh run and one ordered sequence that consumes previous output.

Run each sequence from its printed starting state. Supply input and check the result at the point the reader would see it. Include intended errors, variations, reset and any state carried forward. Expose every fixture the replay uses to the learner through the same startup or documented preparation command. For a stale example, record the original text and the reproduced failure, apply R3 and keep the original catalog ID bound to the final printed action. Keep book edits local and minimal. Check affected legacy case groups after editing their sources. Record count, one exact command/result pair and any adaptation in evidence.

## Resume notes

Done. Last verified: gate passed twice (2026-12-01). Nothing left to do for this step.
