# Agent contract

An authored Linux/Bash learning book built with Pandoc into Markdown, HTML, EPUB, PDF and Beamer. README.md is generated; chapter files and the Makefile are the source.

## Load context in this order

1. Read this file.
2. Read `plans/AGENTS.md`, `memory/AGENTS.md`, `scripts/AGENTS.md` and `docs/README.md`.
3. Match the task against each index's **Read when** entries and open only matching documents.
4. For a large file, search its headings and read only the relevant ranges.
5. Stop loading when the decision, intended files, constraints and validation method are known.

User instructions take precedence over repository guidance. When sources conflict, prefer: user
instruction, this file, `docs/design/`, the named plan, domain documentation and references,
`memory/`, implementation and tests, historical notes.

<!-- BEGIN SHARED IMPLEMENTATION RULE -->
## Implementation rule

Before planning or changing code, confirm the need and trace the callers and data. Choose a solution in this order: existing repository code, standard library or platform features, installed dependencies, then a small complete implementation. Justify each new dependency, abstraction or option with a current requirement. Remove obsolete code when the contract permits it. Preserve security, accessibility, validation, error handling, correctness and effective tests.
<!-- END SHARED IMPLEMENTATION RULE -->

## Context ownership

- Universal rules belong here.
- Architectural reasons belong in `docs/design/` (one premise per file).
- Non-obvious findings that cost time to discover belong in `memory/` (one topic per file; edit the existing topic, do not append a rival).
- Execution state belongs in `plans/`; deterministic automation in `scripts/`.
- Give each plan overview and memory a `gist`, and each script a `Run me when:` line. Regenerate the agent indexes with `python3 scripts/build_indexes.py`. The human documentation indexes use `python3 scripts/build_context_indexes.py`.

Do not duplicate a fact across layers. Correct its canonical source.

## Planned work (spec-driven)

- Work only on a named plan in `plans/<plan>/` (`goal.md`, `plan.md`, `spec.md` and `steps/`) or an explicitly identified off-plan task. Copy `plans/for-each-plan/` to start one.
- Use a topic branch for planning. Run the external Ralph driver in its own plan and step worktrees. Keep runtime state outside the checkout. The goal contains the restart prompt. Record the gate result and resume notes in the assigned step.
- Once its spec is approved, proceed through the steps without asking permission for routine work. Failed tests and dead ends inside scope: diagnose, repair, continue. Return to the user only for a new decision: contradictory requirements, scope expansion, or an action outside the spec's delegated authority.
- Acceptance checks named in the spec are protected. Never weaken, skip or delete one to get green; if one cannot pass as written, escalate.
- Parallel steps must have no dependency between them and no overlapping `touches`; if independence is uncertain, serialize. After parallel steps merge, run the spec's combined validation.
- A step is done only with recorded evidence. Report unavailable verification honestly.
- Retiring a rule, correcting documentation, and tolerating a known violation are different outcomes; record which one (see `plans/for-each-plan/spec.md`).

## Validation

Run the smallest check that proves the change, then `python scripts/check_context.py` for any change to context files.

### Test setup and ownership

- Load and validate shared immutable inputs once per run or isolated worker. Give each test its own mutable files, state and environment.
- Check the existing assertion owner before adding a test. Preserve each distinct input, failure and execution boundary.
- Before retiring an assertion, map it to a retained owner and update links from every requirement and gate it covers.

### Local and hosted verification

Record `git rev-parse HEAD` and the working-tree status with each result. Run the hosted `preflight` job's command on that exact checkout: `python3 scripts/plan_preflight.py --all`. The workflow checks out the candidate and runs this command on pull requests and pushes. A local result does not establish a hosted result; identify the hosted run and its checkout separately.

Use the complete local gate in [container verification](exercises/linux/container-verification.md) when applicable. For course and edition changes, also use the commands in [course guidance](course/README.md) and [publishing guidance](course/publishing/README.md). Report each command, result, skipped check and reason. A withheld Docker, machine or lab replay is unverified, not a pass. Edition builds need their documented tools and scratch space; never edit the generated reader README as contributor guidance.

## Safety

Do not commit credentials, personal data, personal filesystem paths or sensitive record-level examples. Use placeholders and aggregate evidence. Do not push, publish, force-push or add a remote without authorization. When the user says "PR it" or runs `/prit`, that is authorization to push the current branch, open a PR, merge it and delete the merged branch (see `docs/prit.md`). It does not cover other branches, force-push or a new remote.
