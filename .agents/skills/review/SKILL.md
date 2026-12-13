---
name: review
description: Review a specified change or completed plan with evidence and without edits.
---

# Review

Start with repository rules, the task and the evidence supplied by the operator. The review session has read-only repository access and no publication credentials. Do not edit files, requirements or PRs. Do not publish a review. Ask for missing inputs when they prevent a reliable review; report any remaining limits.

## Set the scope

Record the target, its requirements and the exact revisions or local paths reviewed. Use the applicable input:

- **Local changes:** Name the base revision and the exact diff scope. Include staged and unstaged changes and relevant untracked paths. Inspect untracked content directly because Git diffs omit it.
- **Commit:** Name the commit and its parent as base and head. For a merge, state which parent is the base.
- **Branch range:** Name the base and head revisions and review the changes between them. State the comparison used.
- **Completed plan:** Name the plan, acceptance criteria, evidence and revisions or local paths that contain the work. Check acceptance, evidence and relevant callers.
- **Existing PR:** Accept a read-only snapshot and its base and head refs from the operator. Review that snapshot; do not fetch or modify the PR. If host threads are in scope, report whether their collection is complete. Treat missing threads as a coverage limit.

Resolve names to exact revisions when available. If the inputs do not establish a base, head or local scope, state the gap and do not claim complete coverage.

## Examine the change

Trace callers, callees and data paths across the boundary of the change. Check the requirements and invariants against the implementation and relevant tests. Verify claims that code is dead or that a load is expected with evidence; do not assume either. Carry prior review decisions forward. Reopen a decided finding only when new evidence changes the conclusion.

## Report

For each material finding, give:

- Severity and the requirement or invariant at risk.
- File and line, plus a reproducible failure or concrete counterexample.
- Impact, the smallest fix and how to verify it.

Separate optional improvements from findings. State the conditions that would justify each improvement. Report the tested scope, checks run, skipped checks and their reasons, and residual risk. If there are no material findings, say so and state the coverage. Do not claim a check or behavior that the evidence does not establish.
