---
id: 10-course-checks
status: pending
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
evidence: ""
---

# Define the study guide and curriculum checks

Define `course/check.py guide GROUP`, `curriculum` and `all` for the source layout in plan.md. Check the group has a section for each assigned instructional source, including orientation and appendix practice. Require stable unit IDs, real book headings, coverage IDs, reader-visible invocation and self-checks. For the curriculum check ordered modules, prerequisites, estimated time, guide and lab references, progress log, capstone and rubric. Resolve references against the actual sources. Check source navigation across volumes without depending on built files.

Use miniature valid and broken fixtures. Prove failures for missing units, unknown cases, incorrect chapter targets, a curriculum module without a lab, a missing capstone rubric and unresolved links. Document the smallest valid unit and module, expected filenames, how to name stable anchors and how authors run their checks. Printed commands still need execution in the chapter lab or final walkthrough.

## Resume notes

Record the last verified result and the next action here if interrupted.
