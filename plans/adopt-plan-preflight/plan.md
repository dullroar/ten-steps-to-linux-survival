---
gist: "Read me when: you adopt the plan preflight checker in this repository."
---

# Plan: adopt the plan preflight

The pinned revision and the file digests are in `reference/target.json`. The files in `reference/` are exact copies from the template.

| Step | Deliverable |
| --- | --- |
| `01-audit` | The facts of the base: checker, workflows and project checks |
| `02-install` | Exact copies of the checker, its tests and fixtures |
| `03-integrate` | CI runs the checker on all plans. A document gives the per-plan command. |
| `04-verify` | Clean and negative probes, and driver probes |

Keep all existing jobs, checks and branch protections. If an existing plan has a real conflict, keep the failure and write it in "Resume notes".
