# Scope and acceptance

The work covers ten-steps-to-linux-survival. The [plan](plan.md) records its baseline and sequence. The [goal](goal.md) owns the acceptance conditions. Existing tests, job semantics and deployment controls are the comparison contract. A change to that contract requires a separate scope decision.

## Requirements

### R1. Capture the full baseline

Record the complete test and job inventory, inputs, current candidate and three repeat timings. The baseline record is the comparison contract.

### R2. Reuse setup and preserve assertion ownership

Use one validated metadata snapshot per run or isolated worker. Keep equivalent assertions in one owning test. Correctness requires a map from each removed assertion to the retained assertion and every affected requirement and gate.

### R3. Keep the maintenance and review rules discoverable

Record how contributors extend the tests, reuse metadata and review the exact candidate. Preserve the review decision and evidence when a repair is needed.

### R4. Verify the full candidate

Compare baseline and candidate coverage, control behavior, workflow and release semantics and measured timings. Record the exact checks and any outstanding evidence.
