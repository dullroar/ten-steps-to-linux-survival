---
id: 21-guide-systems
status: done
depends_on: [10-course-checks, 18-combined-replay]
touches:
  - course/study-guide/network.md
  - course/study-guide/operations.md
  - course/study-guide/admin.md
lane: none
gate: python3 course/check.py guide network && bash exercises/linux/env/docker.sh check network && python3 course/check.py guide operations && bash exercises/linux/env/docker.sh check operations && python3 course/check.py guide admin && bash exercises/linux/env/docker.sh check admin
requirements: [R4]
claimed_by: ""
claimed_at: ""
evidence: "Gate: python3 course/check.py guide network && bash exercises/linux/env/docker.sh check network && python3 course/check.py guide operations && bash exercises/linux/env/docker.sh check operations && python3 course/check.py guide admin && bash exercises/linux/env/docker.sh check admin. Result 2026-12-02: all PASS (exit 0) with a temporary untracked stub course/curriculum.md (deleted before commit); in the committed tree the only guide-check failure is the unresolved ../curriculum.md link (step 22 writes it). Units: network.md 16 (107 bound rows mapped), operations.md 10 (87), admin.md 17 (119). Real trace (2026-12-02, network image, docker.sh run network): ping -c 2 127.0.0.1 -> two 'bytes from 127.0.0.1' lines and '2 packets transmitted, 2 received, 0% packet loss' (C-Step07-003); also the machine trace: sudo reboot -> boots 2, ~/keep.txt kept, /tmp/gone.txt gone; sudo shutdown -h now -> state exited exit-code 130 (C-Step10-055/056). Learner evidence: one learning-log line per unit (unit ID, prediction, observed output, one-sentence explanation) plus saved output of the trace."
---

# Write the study guide units for network, operations, admin

Write `course/study-guide/network.md`, `course/study-guide/operations.md`, `course/study-guide/admin.md` using the course contract. Use the matching catalog, current chapters, verified fixtures and actual lab results. Include orientation or appendix practice where assigned. Use beginner vocabulary. Keep commands copyable and distinguish the host shell from Bash inside the container.

For each unit give the book section, an observable objective, starting directory and prerequisites, a prediction, a worked trace, a variation, an expected result/error, a diagnostic and reset, and a self-check with an answer or evidence criterion. Link all assigned runnable IDs, grouping related examples in an index when a single lesson covers them. Cite a stable case or coverage ID beside each worked example. Check each printed guide action against the validated command/input sequence. Use verified lab variations. If an example needs new commands, use a different verified example or return the missing replay to the lab owner. Record a real trace and the evidence the learner should keep.

## Resume notes

Record the last verified result and the next action here if interrupted.
