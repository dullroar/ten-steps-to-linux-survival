---
id: 08-grep
status: done
depends_on: [03-verifier]
touches:
  - Step04.md
  - exercises/linux/cases/grep/*
lane: none
gate: python3 exercises/linux/verify.py grep
requirements: [R1, R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:47:22Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Search and summarize invoice contents

Use the Invoices files for grep, regex and awk. Correct the opening file/find and wildcard explanations. Distinguish a shell glob from repetition in a regex by testing two small inputs. Assert matching lines and totals.

Read the inventory rows for Step04.md. Put the exercise beside the original explanation. Give the reader the starting state, exact action, one variation and a visible way to check the result. Preserve the original wording around each edit. Cover every assigned worked example and attach its inventory ID to the case. Correct any discrepancy reproduced from the example and record the before/after evidence. Keep generated files for the build step.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
