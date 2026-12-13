---
id: 04-verify
status: done
depends_on: [03-guidance]
touches:
  - "plans/test-ci-coverage/records/verification.md"
lane: none
gate: "test -s plans/test-ci-coverage/records/verification.md && python3 scripts/plan_preflight.py --all && git diff --check"
requirements: [R4]
evidence: "Three paired local gates, 127 matching test IDs and 23 subtests. Independent publishing checks and 12 edition self-tests passed. See records/verification.md. Exact hosted preflight required before archive."
---

# Prove coverage and pipeline parity

Run the baseline's complete command inventory and compare executions, coverage if measured, skips, outcomes, subtests, required check contexts and all mapped assertions. Check that every old assertion retains an owner, and prove critical regressions go red with independent scratch mutations. Compare three paired full-gate timings under the same configuration and report the median, spread and variance limits. Keep measurements as evidence for each platform measured. Avoid extrapolating local timing to a hosted runner.

Check the hosted PR candidate and latest attempts against the recorded base, head, checkout SHA, repository, workflow and named successful jobs. Verify equivalent branch push, tag, dispatch, schedule and release wiring where applicable. Keep action pins, permissions, job conditions, matrix, artifacts and deployment semantics. Treat approval and publication as operator actions. If the implementation requires a different CI or evidence contract, record the gap and resolve it with the owner before declaring the plan done. Archive the completed plan according to repository practice after the records and gates are verified.
