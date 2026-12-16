---
gist: "Read me when: you declare the full level of a book or content repository, or you read the shared facts of this child plan."
---

# Plan: declare the full level from the release checks

This file is the high-level plan. The detail is in `steps/`. Read this file for the shared facts.

## Approach

A book or content repository has no test suite. Its checks are a build, a link check, an exercise inventory or similar. The `full` level lists these checks as they exist. The gates stay as they are. This plan adds the file, a small parity test and one record. It adds no check.

## Facts

- The runner is in `RALPH_RUNNER`, or `$REPOS_ROOT/ralph-looper`. Check that `lib/levels.py`, `lib/checkpoint.py` and `lib/evidence.py` exist there. If one is missing, set the step `blocked`.
- Read `RALPH_RUNNER`, `REPOS_ROOT` and `RALPH_WORK` with `env`. Write the literal path in each later command. The agent allowlist can refuse a command that expands a variable, and `ls`, `mkdir` or `cd` outside this worktree. A refused command is not a refused Bash.
- Take each command from the existing release checks of this repository (workflow, script or `AGENTS.md`). Do not invent a check.
- Leave out `ids`: there are no test IDs. Leave out `[levels.regression]` and `[[escalate]]`.
- The driver runs each command with `bash -c`, one at a time. The runner does not skip a `ci_only` command, so a command that runs only in hosted CI goes in `ci_only`.
- Use `<scratch>` and `<runner>` in a record, not a personal path. If the repository has `scripts/build_indexes.py`, run it after you add the plan record.

## Steps

| Step | Goal | Depends on |
| --- | --- | --- |
| [f01-declare](./steps/f01-declare.md) | `test-levels.toml` with `full`, a parity test, the full check and the verdict `fresh`. | none |

## Parallelism

None. Run `python3 scripts/plan_preflight.py plans/test-levels` before the first run. It must pass.

## Risks

- **A release check needs a tool that the host does not have.** Set the step `blocked` and name the tool. Do not skip the check.
- **A release check is slow.** Record the time. Do not remove the check.
