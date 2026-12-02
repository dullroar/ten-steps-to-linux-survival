---
id: 24-clean-release
status: blocked
depends_on: [23-reader-editions]
touches:
  - exercises/linux/container-verification.md
lane: none
gate: python3 scripts/check_context.py && python3 exercises/linux/check_inventory.py && python3 exercises/linux/coverage/check.py audit all && bash exercises/linux/env/docker.sh smoke && bash exercises/linux/env/docker.sh test && bash exercises/linux/env/docker.sh check all && python3 course/check.py all && python3 course/publishing/check_editions.py && python3 exercises/linux/check_book.py
requirements: [R1, R2, R3, R4, R5, R6]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Verify the finished course from a clean checkout

Clone the merged step input locally to scratch with full history and an empty learner home. Run the gate there as well as the driver gate. Follow only the directions available to a PDF/EPUB reader. Start, select a lesson, cause and diagnose an intended error, complete a PTY lesson, access a local network peer and repeat the capstone after reset. Confirm the core replay works with external networking disabled after the images are built. Verify the six tracked downloads and their cross-references. Check the scratch tree for unexpected changes. Remove only this run's resources.

Record the input revision, exact commands, image ID(s), versions, stable counts and exclusions, expected and observed failures, capstone output, six artifact paths and navigation observations. Write a brief result per requirement. Keep verbose logs outside the checkout. A missing prerequisite, unexecuted row or unavailable format is incomplete. If an integration defect needs product edits, return it to the responsible step and retry this gate on the repaired merge.

## Resume notes

Record the last verified result and the next action here if interrupted.

Last result 2026-12-02: BLOCKED by one integration defect; everything else is done and recorded in `exercises/linux/container-verification.md` ("Clean release verification").

- Input revision `5b2659007ffc0f9cfc6e9066e3b9ab6b708ad1de`. Literal gate there: scratch clone with an empty learner home exit 0 (793 s), driver gate exit 0 (793 s, both at the same time).
- Record commit `0acd443cb03d4ff1b9d17249518d839c6d593736` (image `tsl-reader:614e0406fdfa7a08`): driver gate exit 0 (814 s); scratch gate run at the same time exit 1 (773 s); scratch gate alone exit 0 (769 s).
- Defect: `check all` failed once, on the admin row C-Step10-055 only: `replay-host: FAIL C-Step10-055 cron and labsvc run again under new PIDs (cron 27 -> 27)`. File: `exercises/linux/labs/admin/machines/box/replay_host.py`, `reboot_row`, the assertion `cron1 != cron0`. A reboot starts a new PID namespace and finit starts services in the same order, so an equal PID is legitimate; the assertion passes only by timing jitter. Reproducer: `bash exercises/linux/env/docker.sh check admin` in a loop, best from two checkouts at once; 1 failure in 27 machine replays (11 solo and 12 concurrent runs passed afterwards). Responsible step: `17-lab-admin`. Suggested repair: compare start times (field 22 of `/proc/PID/stat`) or labsvc log lines, not PIDs.
- Reader walkthrough complete, no failure: build, start, lesson select, intended errors, vi PTY lesson, ssh to the peer, reset, capstone 20 of 20, one PDF and one EPUB unit, reboot and shutdown, no-egress proof, six artifacts and cross references. Two cosmetic findings (getcwd lines from `lab reset` typed in `~/practice`; a unit ID broken at a hyphen in the curriculum PDF) are in the record.
- Next action: after step 17 is repaired and merged, rerun the literal gate in a fresh scratch clone and in the plan worktree, update the counts and tags in the record, set `status: done` and fill `evidence`.
