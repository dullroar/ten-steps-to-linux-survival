---
id: 20-guide-tools
status: done
depends_on: [10-course-checks, 18-combined-replay]
touches:
  - course/study-guide/search.md
  - course/study-guide/editor.md
lane: none
gate: python3 course/check.py guide search && bash exercises/linux/env/docker.sh check search && python3 course/check.py guide editor && bash exercises/linux/env/docker.sh check editor
requirements: [R4]
claimed_by: ""
claimed_at: ""
evidence: "Gate: python3 course/check.py guide search && bash exercises/linux/env/docker.sh check search && python3 course/check.py guide editor && bash exercises/linux/env/docker.sh check editor. Result 2026-12-02: guide search ok; check search PASS (190 rows, 0 problems); guide editor ok; check editor PASS (151 rows, 0 problems); check_context.py ok. The guide check needs course/curriculum.md (step 22) for the required navigation link; it passed with an untracked local stub that is not committed. Units: search.md 12 (U-Step03, -exec, -quote, -actions; U-Step04, -regex, -recursive, -awk; U-Step05, -redirect, -append, -pipeline), editor.md 13 (U-Step06, -command, -quit, -move, -insert, -cut, -subst, -anchors, -marks, -filter, -unseen, -nano, -sed). Rows mapped: search 188 bound of 190, editor 126 bound of 151. Real trace run 2026-12-02 in the reader image on a PTY (24x80, login Bash, real vi): vi q.txt, x, :q gave 'E37: No write since last change (add ! to override)' and :q! left q.txt as abcd; view word.txt, x gave W10, :w gave \"E45: 'readonly' option is set (add ! to override)\". Search trace: find logs -name *.dat printed 'find: paths must precede expression: `other.dat'' and 'possible unquoted pattern after predicate `-name'?', status 1. Learning log entry to keep for each unit: the prediction, what the screen or output showed, one sentence explaining any difference."
---

# Write the study guide units for search, editor

Write `course/study-guide/search.md`, `course/study-guide/editor.md` using the course contract. Use the matching catalog, current chapters, verified fixtures and actual lab results. Include orientation or appendix practice where assigned. Use beginner vocabulary. Keep commands copyable and distinguish the host shell from Bash inside the container.

For each unit give the book section, an observable objective, starting directory and prerequisites, a prediction, a worked trace, a variation, an expected result/error, a diagnostic and reset, and a self-check with an answer or evidence criterion. Link all assigned runnable IDs, grouping related examples in an index when a single lesson covers them. Cite a stable case or coverage ID beside each worked example. Check each printed guide action against the validated command/input sequence. Use verified lab variations. If an example needs new commands, use a different verified example or return the missing replay to the lab owner. Record a real trace and the evidence the learner should keep.

## Resume notes

Done 2026-12-02. Both guide files written, gate passed. Next: step 22 adds course/curriculum.md, which the guide navigation link needs.
