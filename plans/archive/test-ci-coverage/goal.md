# Faster verification for ten-steps-to-linux-survival

> Read the repository guidance, this goal, the plan and the assigned step. Use a clean target checkout. Stay within the step paths and run its gate. Record evidence in the named record and keep raw logs and timings outside Git. Amend the plan if the baseline points to a new path or a changed contract.

## Done when

- The full gate covers the same behavior, failure paths, assertion strength and supported environments. Every retired test or assertion maps to a retained assertion and to each requirement, check or caller it satisfies.
- Expensive shared YAML and other metadata are read, parsed and validated once per relevant snapshot or isolated worker. Tests prove reuse, change detection and isolation. Parser validation tests may load multiple inputs by design.
- The existing workflow events, job names and required checks, permissions, dependencies, matrix, artifact and deployment behavior still apply. Local and hosted gates execute the full applicable suite. Release and deployment retain their existing prerequisites.
- The exact current candidate has explicit successful check evidence for each required job. Report missing, stale, skipped, neutral or failed evidence distinctly and stop before merge when required evidence is absent.
- Record same-environment before/after measurements, a coverage map and a fresh review. If profiling finds no worthwhile savings, record a measured no-change decision and keep the maintenance guidance.
