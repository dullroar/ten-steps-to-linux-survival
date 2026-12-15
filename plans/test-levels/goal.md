# Goal: declare the full level of a book or content repository

## Ralph loop prompt

Use this prompt for each loop iteration. It has no chat history, so keep it complete.

> You work on plan `test-levels` in this repository. Read `AGENTS.md`, then `plans/test-levels/goal.md` and `plan.md`.
> Open the step file you were given. Work only in the worktree you were given, on its branch.
> Do only that step. Change only the files in `touches`.
> Run the `gate` command. If it fails, find the cause and fix it. Do not weaken or delete the gate.
> When the gate passes, commit. The driver checks the gate and the scope again.
> If you cannot finish, write what remains under "Resume notes" in the step file, and commit.
> If you are blocked, write the reason under "Resume notes". Do not guess.
> Never push, publish, change a remote or change a GitHub setting. Never run `ralph-pusher`.
> Never change a control, the pin, `controls.toml`, a workflow or the gate of an existing plan.
> Never write secrets or personal data in any file. Write in Simplified Technical English.

## Goal

The gate of this repository is a build check or an exercise inventory, not a test suite. This plan declares the `full` level from the existing release checks, in `test-levels.toml`. There is no `regression` level and there are no test IDs. The driver then runs acceptance on the plan head and records evidence.

## Done when

- `test-levels.toml` has the `full` level only, with the existing release checks. The validator and the full check pass. The verdict is `fresh`.
- `plans/test-levels/records/declare.md` lists each command with its source (workflow, script or document) and its time.
- The step is `done` with evidence.

## Out of scope

- Any other repository. Pushing, publishing, changing a remote or a GitHub setting.
- A new check, a new CI job, a change to a workflow, a control, the pin or the gate of an existing plan.
