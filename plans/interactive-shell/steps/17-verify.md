---
id: 17-verify
status: done
depends_on: [16-book-build]
touches:
  - exercises/linux/verification.md
lane: none
gate: python3 exercises/linux/check_inventory.py && bash exercises/linux/test_workspace.sh && python3 exercises/linux/test_verify.py && python3 exercises/linux/verify.py --all && python3 exercises/linux/check_book.py && python3 scripts/check_context.py
requirements: [R1, R2, R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T22:04:09Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Replay the complete book from a clean checkout

Follow the reader setup from a clean checkout as an ordinary user. Replay all groups, including the interactive vi walkthrough in a terminal. Confirm the verifier covers every inventory ID assigned an exercise and refuses incomplete coverage. Review changed prose against the recorded baseline and reconcile every reported defect with a passing case. Record tool versions, case counts, build formats, manual observations and any remaining blocker. Return a failed case to its owner before sign-off.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
