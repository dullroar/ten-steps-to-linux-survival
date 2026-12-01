---
id: 18-combined-replay
status: pending
depends_on: [11-lab-start, 12-lab-files, 13-lab-search, 14-lab-editor, 15-lab-network, 16-lab-operations, 17-lab-admin]
touches:
  - exercises/linux/env/*
  - exercises/linux/labs/*
  - exercises/linux/README.md
  - exercises/linux/container-verification.md
  - exercises/linux/coverage/catalog/*
  - Step*.md
  - Appendices.md
  - Colophon.md
  - exercises/linux/cases/*
lane: none
gate: python3 exercises/linux/coverage/check.py audit all && bash exercises/linux/env/docker.sh smoke && bash exercises/linux/env/docker.sh test && bash exercises/linux/env/docker.sh check all
requirements: [R1, R2, R3]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Replay every Linux example from the integrated image

Rebuild from the merged sources. Run at least two independent reader sessions, in different orders, and verify cleanup and stable results. Run all chapter actions and the legacy case suite in the built image. Check for competing service names, shared ports, wrong cwd, stale image selection and lessons that rely on a prior chapter without saying so. Exercise a live interactive shell from the documented entry point. Repair integration defects in shared image setup or lab code.

Review the final book sections against the baseline catalog independently of the group authors. Catch any lost command, invented exclusion or printed snippet that has drifted. Add new current-source obligations to group bindings without deleting baseline obligations. If the catalog missed an original action, add the missing obligation with a source citation, implement its replay, and keep the original catalog rows intact. Repair corresponding chapter or case defects here and rerun the affected suites. Record baseline/current totals and dispositions, successful replay count, intended-error count, tool/image IDs, and unresolved items in the verification record. An unresolved item fails this step.

## Resume notes

Record the last verified result and the next action here if interrupted.
