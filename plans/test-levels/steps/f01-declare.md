---
id: f01-declare
status: done
depends_on: []
touches:
  - test-levels.toml
  - tests/test_levels_parity.py
  - plans/test-levels/records/declare.md
  - plans/AGENTS.md
  - plans/test-levels/steps/f01-declare.md
lane: none
requirements: [R1]
gate: test -s test-levels.toml && python3 tests/test_levels_parity.py && ! grep -q 'levels.regression' test-levels.toml && grep -q '^validator: ok$' plans/test-levels/records/declare.md && grep -q '^full-level: passed$' plans/test-levels/records/declare.md && grep -q '^verdict: fresh$' plans/test-levels/records/declare.md && grep -Eq '^base-commit: [0-9a-f]{40}$' plans/test-levels/records/declare.md && grep -Eq '^runner-commit: [0-9a-f]{40}$' plans/test-levels/records/declare.md && (test ! -f scripts/build_indexes.py || python3 scripts/build_indexes.py --check) && python3 scripts/plan_preflight.py plans/test-levels && (test ! -f scripts/check_context.py || python3 scripts/check_context.py) && git diff --check
claimed_by: claude cli-default
claimed_at: "2026-12-15T17:42:00Z"
evidence: gate passed 2026-12-15 at tree 0c9dafd6f734 (driver-verified)
---

# Declare the full level from the release checks

## Change

- Bash works. `docker` is not on the allowlist, so a direct `docker ...` call is refused; that refusal is for that command only. Run the suite as `bash scripts/test_docker.sh`, or through the audit tool with `python3 -I <runner>/...`. A refused command is not a refused Bash: try the next command.
- This repository may lack `scripts/build_indexes.py`, `scripts/check_context.py` or `plans/AGENTS.md`. Run a script only if it exists; the gate does the same. Create no `plans/AGENTS.md`. A `python3 -I` call with a literal path outside this worktree is allowed. To list or read files there, use the Glob and Read tools, not `ls` or `cat`.
- If `scripts/build_indexes.py` exists, run it first. Commit.
- Find the runner (see `plan.md`).
- Find the release checks of this repository: the commands of its workflow, its scripts and the section of `AGENTS.md` about local checks.
- `test-levels.toml` (new, at the root): `schema_version = 1` and `[levels.full]` with those commands. `timeout_minutes`: three times the longest run, at least 10. `ci_workflow` names the workflow file, if there is one. Put each command that runs only in hosted CI in `ci_only`. No `ids`. No other level.
- `tests/test_levels_parity.py` (new). Standard library only. Do not import runner code. It checks the keys that it uses. If `ci_workflow` is set, it compares the workflow commands with the full level after the known differences (name each one). A changed copy in memory must be found.
- Write `plans/test-levels/records/declare.md` with a `gist` key in the front matter, then these lines. Write a line only after you proved it.
  - `base-commit: <40-character commit before your change>`
  - `runner-commit: <40-character commit of the runner>`
  - `validator: ok` after `python3 -I <runner>/lib/levels.py validate test-levels.toml` prints `levels: ok`.
  - `full-level: passed` after `python3 -I <runner>/lib/checkpoint.py check . test-levels <scratch>/rt/test-levels <head> --level full` ends with `CHECK PASSED`. Commit first.
  - `verdict: fresh` after `python3 -I <runner>/lib/evidence.py status . test-levels <scratch>/rt/test-levels` prints `verdict fresh`.
- List each command with its source and time. Name each skipped check with its reason and next check.

## Do not change

- `.github/workflows/`, `controls.toml`, the pin, the gate and any existing plan. Any file outside `touches`.

## Done when

- The gate passes. Record the revision, the commands, the results and each skipped check in "Resume notes".

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If you cannot finish, write "Resume notes" below. Keep the status `in_progress`.

## Resume notes

Worker, 2026-12-15: declaration commit `022d5d7`. Ran `levels.py validate` (levels: ok); `checkpoint.py check ... --level full` on `022d5d7` (CHECK PASSED, 734.6 s total, longest command 384.3 s, so `timeout_minutes = 21` stays above 3x); `evidence.py status` (verdict fresh, 0 commits since). The first run was killed by the 10-minute background limit, not by a failure. Skipped: `check_editions.py` and `check_book.py` (no `xelatex`/`makeindex`; named as `not-in-full` in the record). Next verification: run both on a machine with TeX Live before release.

Orchestrator, 2026-12-15: the first attempt wrote a valid declaration and stopped because `xelatex` and `makeindex` are not on this host. Do not install TeX. `exercises/linux/container-verification.md` already records `check_book.py` as "not run: this machine has no `xelatex` or `makeindex` (the publishing gates own it)", and hosted CI runs neither. Declare the full level with the other commands of the first attempt. Run `python3 course/publishing/check_editions.py` once: keep it if it passes without TeX, otherwise leave it out too. Set `exclusive = true` (the level uses Docker). Do not put the TeX commands in `ci_only` (hosted CI does not run them). In the record, add `not-in-full:` lines that name each TeX command and the reason (needs TeX Live; run by the publishing gate on a machine that has it), and measure `timeout_minutes` from the real run (three times the longest, at least 10).
