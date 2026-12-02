---
id: 10-course-checks
status: done
depends_on: [01-coverage-contract]
touches:
  - course/check.py
  - course/test_check.py
  - course/README.md
lane: none
gate: python3 course/test_check.py
requirements: [R4, R5]
claimed_by: ""
claimed_at: ""
evidence: "2026-12-01: `python3 course/test_check.py` from the worktree root: Ran 50 tests, OK. `python3 scripts/check_context.py`: all ok. `check.py guide start` on the real tree fails as intended (no guide file yet, exit 1); `check.py all` exits 2 until the other shards exist. Printed commands are not run by this checker."
---

# Define the study guide and curriculum checks

Define `course/check.py guide GROUP`, `curriculum` and `all` for the source layout in plan.md. Check the group has a section for each assigned instructional source, including orientation and appendix practice. Require stable unit IDs, real book headings, coverage IDs, reader-visible invocation and self-checks. For the curriculum check ordered modules, prerequisites, estimated time, guide and lab references, progress log, capstone and rubric. Resolve references against the actual sources. Check source navigation across volumes without depending on built files.

Use miniature valid and broken fixtures. Prove failures for missing units, unknown cases, incorrect chapter targets, a curriculum module without a lab, a missing capstone rubric and unresolved links. Document the smallest valid unit and module, expected filenames, how to name stable anchors and how authors run their checks. Printed commands still need execution in the chapter lab or final walkthrough.

Addendum 2026-12-02: repaired a plan-order defect. `check.py guide GROUP` and `guide all` now print a NOTE and pass when the only unresolved link is the required `../curriculum.md` and `course/curriculum.md` does not exist yet. `curriculum` and `all` still fail without it and resolve every guide-to-curriculum link. Gate `python3 course/test_check.py`: 54 tests, OK.

## Resume notes

Done. Nothing to resume.
