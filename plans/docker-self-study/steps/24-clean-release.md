---
id: 24-clean-release
status: pending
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
