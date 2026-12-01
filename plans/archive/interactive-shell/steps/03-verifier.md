---
id: 03-verifier
status: done
depends_on: [02-workspace]
touches:
  - exercises/linux/verify.py
  - exercises/linux/test_verify.py
  - exercises/linux/README.md
lane: none
gate: python3 exercises/linux/test_verify.py
requirements: [R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:40:40Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Check commands and results in an isolated shell

Implement `python3 exercises/linux/verify.py GROUP...` and `--all`. Define a simple convention for chapter cases and matching inventory IDs. Read the actual learner commands from the chapter or from the same example file it references. Give each case a fresh working directory, temporary HOME, fixed locale and bounded runtime. Compare file contents, selected records or exit status according to the lesson. Cover intentional nonzero exits explicitly. A missing group, zero executed cases, output mismatch or unexpected command failure must fail.

Test the verifier with a known passing example and three broken ones (stale output, missing fixture and unexpected exit). For terminal-only lessons check an observable saved artifact and include the reader's keystrokes. Avoid running a captured prompt, a command from unrelated prose or a privileged host operation.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
