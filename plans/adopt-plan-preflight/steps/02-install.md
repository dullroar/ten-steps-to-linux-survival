---
id: 02-install
status: done
depends_on: [01-audit]
touches:
  - scripts/plan_preflight.py
  - tests/test_plan_preflight.py
  - tests/fixtures/plan_preflight/**
  - plans/adopt-plan-preflight/steps/02-install.md
  - scripts/AGENTS.md
  - plans/AGENTS.md
lane: none
requirements: [R1]
agent: script
run: python3 plans/adopt-plan-preflight/tools/child.py install
gate: python3 plans/adopt-plan-preflight/tools/child.py check-install
claimed_by: script cli-default
claimed_at: "2026-12-09T14:29:20Z"
evidence: gate passed 2026-12-09 (driver-verified)
---

# Install the pinned checker

Copy the checker, its tests and fixtures byte for byte.

## Resume notes

(none)
