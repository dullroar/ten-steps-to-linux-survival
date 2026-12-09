---
id: 03-integrate
status: pending
depends_on: [02-install]
touches:
  - .github/workflows/plan-preflight.yml
  - docs/plan-preflight.md
  - plans/adopt-plan-preflight/steps/03-integrate.md
  - plans/AGENTS.md
lane: none
requirements: [R1]
agent: script
run: python3 plans/adopt-plan-preflight/tools/child.py integrate
gate: python3 plans/adopt-plan-preflight/tools/child.py check-integrate && python3 scripts/check_context.py
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Run the checker in CI

## Change

- In `.github/workflows/plan-preflight.yml`, run `python3 scripts/plan_preflight.py --all`. Keep all existing triggers, jobs and steps. Pin each new action to a full commit SHA. If you add a checkout step, set `persist-credentials: false` on it. If the file does not exist, create it with `permissions: contents: read`.
- Write `docs/plan-preflight.md`. Give the command `python3 scripts/plan_preflight.py plans/<plan>`. Link it from `docs/README.md` if that file exists.
- Refresh the generated indexes if `scripts/build_indexes.py` exists. If a refresh changes the line endings of a whole file (for example CRLF to LF), write that in the evidence of this step.

## Resume notes

(none)
