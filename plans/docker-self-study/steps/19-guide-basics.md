---
id: 19-guide-basics
status: done
depends_on: [10-course-checks, 18-combined-replay]
touches:
  - course/study-guide/start.md
  - course/study-guide/files.md
lane: none
gate: python3 course/check.py guide start && bash exercises/linux/env/docker.sh check start && python3 course/check.py guide files && bash exercises/linux/env/docker.sh check files
requirements: [R4]
claimed_by: ""
claimed_at: ""
evidence: |
  Gate (literal, from the worktree root, 2026-12-02): python3 course/check.py guide start && bash exercises/linux/env/docker.sh check start && python3 course/check.py guide files && bash exercises/linux/env/docker.sh check files -> all four passed (guide start ok; check start PASS; guide files ok; check files PASS, 386 rows, 0 problems). Run with a temporary UNTRACKED stub course/curriculum.md (deleted before commit); the only failure in the committed tree is the unresolved ../curriculum.md navigation link, which the curriculum step creates. scripts/check_context.py passes.
  Units: start.md 14 (U-Step-1, U-Step-1-conventions, U-Step-1-ssh, U-Step00, U-Step01, U-Step01-shebang, -environment, -variables, -substitution, -histignore, -user, -path, -lazy, -hidden); files.md 20 (U-Step02 and -listing, -parameters, -viewing, -standins, -sorting, -sorting-numeric, -copying, -removing, -touching, -navigating, -permissions-root, -permissions, -zip, -tar, -links, -broken, -disk, -softpaths, -diff). Rows mapped: start 94 of 94 bound rows, files 379 of 379 bound rows (the checker enforces it).
  Real trace (2026-12-02, built image tsl-reader, docker.sh run start, lesson start/clean): cd ~; git clone /opt/lab/start/ten-steps-to-linux-survival.git && cd ten-steps-to-linux-survival -> "Cloning into 'ten-steps-to-linux-survival'..." / "done."; bash exercises/linux/workspace.sh start -> "Practice root ready: ~/practice"; python3 exercises/linux/verify.py intro -> "ok   intro/ps", "ok   intro/ssh", "1 of 1 groups passed". Every printed trace was run in the image (tmux terminal for terminal rows, root exercise environment for chown); raw transcripts are in the logs/19 directory.
  Learner evidence: one learning log line per unit (Prediction / Observed / Why), as the unit's Check field names it.
---

# Write the study guide units for start, files

Write `course/study-guide/start.md`, `course/study-guide/files.md` using the course contract. Use the matching catalog, current chapters, verified fixtures and actual lab results. Include orientation or appendix practice where assigned. Use beginner vocabulary. Keep commands copyable and distinguish the host shell from Bash inside the container.

For each unit give the book section, an observable objective, starting directory and prerequisites, a prediction, a worked trace, a variation, an expected result/error, a diagnostic and reset, and a self-check with an answer or evidence criterion. Link all assigned runnable IDs, grouping related examples in an index when a single lesson covers them. Cite a stable case or coverage ID beside each worked example. Check each printed guide action against the validated command/input sequence. Use verified lab variations. If an example needs new commands, use a different verified example or return the missing replay to the lab owner. Record a real trace and the evidence the learner should keep.

## Resume notes

Done: gate passed 2026-12-02. Nothing pending.
