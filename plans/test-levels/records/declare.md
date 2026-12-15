---
gist: "Read me when: you check how the full test level of this repository was declared, which release checks it runs and which checks it leaves out."
---

# Declaration of the full level

base-commit: 6dd2881337b03b6b34669af012dfe7f19beb47c8
runner-commit: 866c80f162ca8697a345dbeb5933a33c8434e8ce
validator: ok
full-level: passed
verdict: fresh

## Commands of the full level

Times are from one run on the host of this plan (2026-12-15). The level is `exclusive` because the lab commands use Docker. `timeout_minutes` is 21: three times the longest command (7 min 1 s).

| Command | Source | Time |
| --- | --- | --- |
| `python3 scripts/check_context.py` | `AGENTS.md` (Validation), `exercises/linux/container-verification.md` | under 1 s |
| `python3 exercises/linux/check_inventory.py` | `exercises/linux/container-verification.md` | under 1 s |
| `python3 exercises/linux/coverage/check.py audit all` | `exercises/linux/container-verification.md` | 0.2 s |
| `bash exercises/linux/env/docker.sh smoke` | `exercises/linux/container-verification.md` | 40 s |
| `bash exercises/linux/env/docker.sh test` | `exercises/linux/container-verification.md` | 7 min 1 s |
| `bash exercises/linux/env/docker.sh check all` | `exercises/linux/container-verification.md` | 5 min 40 s |
| `python3 course/check.py all` | `course/README.md`, `exercises/linux/container-verification.md` | under 1 s |
| `python3 scripts/plan_preflight.py --all` | workflow `.github/workflows/plan-preflight.yml`, `AGENTS.md` (Local and hosted verification) | under 1 s |

`ci_only` is empty: the one hosted command (`plan_preflight.py --all`) also runs on a machine. `tests/test_levels_parity.py` compares the workflow commands with the level.

## Checks left out of the full level

not-in-full: `python3 course/publishing/check_editions.py` (needs `xelatex`, which is part of TeX Live; run by the publishing gate on a machine that has it. Result on this host: `CANNOT RUN: required tool not on PATH: xelatex`, exit 2).
not-in-full: `python3 exercises/linux/check_book.py` (needs `xelatex` and `makeindex`; run by the publishing gate on a machine that has TeX Live. `container-verification.md` records it as "not run" on a machine without TeX).

Risk: a change that breaks the book build or a shipped edition is not caught by the full level on a host without TeX. Next verification: run both commands on a machine with TeX Live before a release.
Other release checks that are not in the full level: `python3 course/test_check.py`, `python3 course/publishing/check_editions.py --self-test` and `python3 exercises/linux/coverage/test_check.py` (tests of the checkers; `container-verification.md` lists them as companion tests, not as the gate).
