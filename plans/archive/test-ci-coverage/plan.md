---
gist: "Read me when: you need to shorten the ten-steps-to-linux-survival test gate and preserve coverage."
---

# Course, publishing and exercise checks

Reduce repeated parsing, fixture construction and equivalent assertions where the measurements support it. Preserve the existing full test and release paths. The [goal](goal.md) specifies what must pass.

## Baseline at 20f590e6b8a2b6b0396d4e36674823d0212ddca4

Default branch `master`. These entries come from the tracked tree. Confirm branch protection, exact checks, timings and the complete local inventory in step 01.

- [.github/workflows/plan-preflight.yml](../../../.github/workflows/plan-preflight.yml) runs on pull_request, push with jobs preflight. Entry points include `python3 scripts/plan_preflight.py --all`.

Trace `course/check.py`, `course/publishing/check_editions.py`, `exercises/linux/check_inventory.py` and `exercises/linux/coverage/check.py` into curriculum and study-guide YAML, lab inventory and published targets. Count reads, reuse a per-command snapshot, and map lesson, exercise and lab IDs to each retained assertion.

Keep publishing edition differences, localized or platform-specific labs, coverage and workspace checks, and the plan-preflight workflow. Treat vendored reveal.js tests and its bundled CI config as a separate upstream surface.

## Steps

| Step | Evidence | Depends on |
| --- | --- | --- |
| [01-baseline](steps/01-baseline.md) | Test inventory, timing and candidate duplicate list | None |
| [02-reuse](steps/02-reuse.md) | Assertion map, parser counts and fixture isolation | 01-baseline |
| [03-guidance](steps/03-guidance.md) | Maintenance instructions and review decisions | 02-reuse |
| [04-verify](steps/04-verify.md) | Coverage, workflow parity and full gate results | 03-guidance |

## References

- [Ralph runner efficiency](https://github.com/dullroar/ralph-looper/pull/29) and [template efficiency](https://github.com/dullroar/repo-template/pull/13) show fixture reuse, full discovery and verification on the exact candidate.
- [LOS performance](https://github.com/dullroar/reg-driven-los-poc/pull/12) describes the baseline, assertion map and common gate. `compliance_poc` local commit `94da1e6b6530eb492391865dff952a411560dfc6` is the source prototype for counting parses, protecting mutations and refreshing changed input.
- [Ralph review workflow](https://github.com/dullroar/ralph-looper/pull/28) and [template guidance](https://github.com/dullroar/repo-template/pull/12) describe the implementation order, fresh review, decisions and shortcut log.
