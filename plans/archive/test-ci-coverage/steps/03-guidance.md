---
id: 03-guidance
status: done
depends_on: [02-reuse]
touches:
  - "AGENTS.md"
  - "docs/README.md"
  - ".agents/skills/review/SKILL.md"
  - ".claude/skills/review/SKILL.md"
  - "plans/test-ci-coverage/records/review.md"
  - "memory/test-ci-coverage.md"
  - "memory/AGENTS.md"
lane: none
gate: "test -s plans/test-ci-coverage/records/review.md && cmp .agents/skills/review/SKILL.md .claude/skills/review/SKILL.md && python3 scripts/plan_preflight.py --all"
requirements: [R3]
evidence: "Added template rule and matching review skills, contributor Ponytail credit and check guidance. Fixed snapshot review found no material issues. See records/review.md."
---

# Write maintenance rules and review the candidate

Add or link the marked shared implementation rule from repo-template, keep matching Codex and Claude read-only review skills where the repository uses both, and credit [Ponytail](https://github.com/DietrichGebert/ponytail) in the contributor README at `docs/README.md`. Use the template’s existing wording and link. The root README is a generated reader edition that the book check compares byte for byte. Reuse installed guidance if it already matches. Put standing instructions in the nearest existing contributor or agent guide. They cover load-once setup, test-local mutable state, checking an existing assertion owner before adding a test, and updating links from every covered requirement or gate when retiring an assertion. Document how to rerun the full gate, identify its exact candidate and interpret skip evidence. Regenerate any affected indexes.

Record intentional shortcuts only when there is a real limit and observable revisit condition, using the template's marker convention. Keep its scanner opt-in and reuse it where available. Keep a short review decision record with exact base/head, scope, verified findings, repairs, unresolved items and checks skipped. Request a fresh read-only reviewer on a fixed snapshot using the existing operator workflow. Provide the rules, plan, patch and evidence, with no publication credentials. Each material finding states the invariant, file and line, reproducible evidence, consequence, smallest repair and verification. Close accepted material findings with a narrow repair and rerun their checks. Record the bounded review rounds and preserve decisions across runs. Comparative model benchmarking requires separate authorization and is optional.
