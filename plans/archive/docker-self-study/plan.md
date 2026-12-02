---
gist: "Read me when: building and verifying the Docker practice lab, study guide and self-study curriculum for the Linux book."
---

# Docker practice lab and self-study course

Read the [execution agreement](./spec.md) for the coverage standard and the [restart prompt](./goal.md) for each Ralph iteration.

## Starting point

The first plan is archived under `plans/archive/interactive-shell/`. Its [verification record](../../../exercises/linux/verification.md) reports 283 historical inventory entries including slides and 91 passing cases across 12 groups. The [practice directory](../../../exercises/linux/README.md) already makes Foo and Invoices. The existing Docker helper mounts exercises and samples into plain Ubuntu and its test runs the workspace check. Use these assets. A successful host replay or that Docker smoke test leaves the current book's reader actions to be verified.

The old inventory checker reads commit `8fa3620`. The old verifier can execute selected commands, apply replacements or run a separate script. Keep both as regression checks. Audit the book at `b30be8b` and its final text to catch actions the first plan did not replay verbatim. For example, the Step07 SSH, SCP and SMB sessions include rows previously classified as reference. `ssh -G`, a listing of staged files and a stored transcript cannot demonstrate logging in or copying a file over a protocol.

## Course and runtime layout

- `exercises/linux/coverage/` owns the coverage checker, tests and frozen `catalog/GROUP.tsv` obligations. Later implementation bindings and fixtures live in `exercises/linux/labs/GROUP/`. Separate the audited reader actions from replay implementation so a missing case is visible.
- `exercises/linux/env/` owns the Dockerfile(s), launcher and shared lifecycle. Package the reader-visible files and chapter sources in the image. Keep fixtures disposable. Own each optional service under its teaching group, with a documented start, ready check and teardown.
- `course/study-guide/GROUP.md` holds the handwritten units, one per instructional chapter within a group. `course/curriculum.md` holds the route through those units. The existing Makefile owns publication. Use separate titles and navigation for the six artifacts in the spec.
- The reference project's [guide method](https://github.com/dullroar/learn-programming-the-weird-way/blob/HEAD/lessons/study-guides/README.md) and [curriculum](https://github.com/dullroar/learn-programming-the-weird-way/blob/HEAD/docs/curriculum.md) show worked traces, predictions, learning logs, a weekly route and a capstone rubric. Adapt the method to a first Linux course. Its semester length, advanced audience, codebase and publishing stack are particular to that book. The plan must execute without the sibling checkout.

| Group | Book source stems | Legacy case groups |
| --- | --- | --- |
| start | Step-1, Step00, Step01, Colophon | intro, shell |
| files | Step02 | files |
| search | Step03, Step04, Step05 | find, grep, pipes |
| editor | Step06 | vi |
| network | Step07 | network |
| operations | Step08, Step09 | process, help |
| admin | Step10, Appendices | scripts, appendix |

## Steps

| Step | Deliverable | Depends on |
| --- | --- | --- |
| [01-coverage-contract](./steps/01-coverage-contract.md) | Define how a printed example earns a passing result | Start here |
| [02-audit-start](./steps/02-audit-start.md) | Inventory the reader actions in Step-1.md, Step00.md, Step01.md, Colophon.md | 01-coverage-contract |
| [03-audit-files](./steps/03-audit-files.md) | Inventory the reader actions in Step02.md | 01-coverage-contract |
| [04-audit-search](./steps/04-audit-search.md) | Inventory the reader actions in Step03.md, Step04.md, Step05.md | 01-coverage-contract |
| [05-audit-editor](./steps/05-audit-editor.md) | Inventory the reader actions in Step06.md | 01-coverage-contract |
| [06-audit-network](./steps/06-audit-network.md) | Inventory the reader actions in Step07.md | 01-coverage-contract |
| [07-audit-operations](./steps/07-audit-operations.md) | Inventory the reader actions in Step08.md, Step09.md | 01-coverage-contract |
| [08-audit-admin](./steps/08-audit-admin.md) | Inventory the reader actions in Step10.md, Appendices.md | 01-coverage-contract |
| [09-reader-image](./steps/09-reader-image.md) | Build the reader image and the common replay entry points | 02-audit-start, 03-audit-files, 04-audit-search, 05-audit-editor, 06-audit-network, 07-audit-operations, 08-audit-admin |
| [10-course-checks](./steps/10-course-checks.md) | Define the study guide and curriculum checks | 01-coverage-contract |
| [11-lab-start](./steps/11-lab-start.md) | Make the start examples work at the reader’s prompt | 09-reader-image, 15-lab-network |
| [12-lab-files](./steps/12-lab-files.md) | Make the files examples work at the reader’s prompt | 09-reader-image |
| [13-lab-search](./steps/13-lab-search.md) | Make the search examples work at the reader’s prompt | 09-reader-image |
| [14-lab-editor](./steps/14-lab-editor.md) | Make the editor examples work at the reader’s prompt | 09-reader-image |
| [15-lab-network](./steps/15-lab-network.md) | Make the network examples work at the reader’s prompt | 09-reader-image |
| [16-lab-operations](./steps/16-lab-operations.md) | Make the operations examples work at the reader’s prompt | 09-reader-image |
| [17-lab-admin](./steps/17-lab-admin.md) | Make the admin examples work at the reader’s prompt | 09-reader-image |
| [18-combined-replay](./steps/18-combined-replay.md) | Replay every Linux example from the integrated image | 11-lab-start, 12-lab-files, 13-lab-search, 14-lab-editor, 15-lab-network, 16-lab-operations, 17-lab-admin |
| [19-guide-basics](./steps/19-guide-basics.md) | Write the study guide units for start, files | 10-course-checks, 18-combined-replay |
| [20-guide-tools](./steps/20-guide-tools.md) | Write the study guide units for search, editor | 10-course-checks, 18-combined-replay |
| [21-guide-systems](./steps/21-guide-systems.md) | Write the study guide units for network, operations, admin | 10-course-checks, 18-combined-replay |
| [22-curriculum](./steps/22-curriculum.md) | Write the self-study route and capstone | 19-guide-basics, 20-guide-tools, 21-guide-systems |
| [23-reader-editions](./steps/23-reader-editions.md) | Build and link the three PDF and EPUB volumes | 22-curriculum |
| [24-clean-release](./steps/24-clean-release.md) | Verify the finished course from a clean checkout | 23-reader-editions |

## Running the plan

Start after spec approval from the branch containing this committed plan. Run one driver from the repository root. The external Ralph driver creates its plan and step worktrees and runs gates at each merge. The default is Sonnet with three workers. Override the job count for a serial run or select a configured equivalent with the driver's agent option.

```sh
../ralph-looper/ralph-looper --repo . --plan docker-self-study --agent claude --jobs 3
```

Prerequisites for execution are a working Linux Docker engine with build-time package access, Bash, Python 3, a full Git checkout with the baseline commit, and the repository's Make/Pandoc/XeLaTeX, indexing, PDF and EPUB inspection tools for the publishing gates. Use Docker Compose only if a selected multi-service design needs it and document that prerequisite. Check Docker access with an actual build and run. Missing access is a blocker for image evidence.

## Parallelism and recovery

After step 01 the seven audit shards and the course checker can proceed independently. The shared image contract waits for all audits. Each lab owns its chapter sources, local fixtures and replay cases. The start lab also waits for the network lab's SSH service. The integrated replay waits for every lab. Three guide steps can then run together. The curriculum, publishing and final clean replay run in order.

Use each worker's own worktree, content-specific image tags, private network names, internal ports and scratch output. Running a gate twice or running a second worktree must not change another learner's state. Keep chapter-specific build inputs under the lab's owned directory. For a defect in a shared prerequisite outside a step's touches, record a reproducer and return it to that prerequisite's owner. Repair and rerun the affected gate before merging. Keep runtime output outside the checkout. Rebuild the shared reader volumes only in the publishing step.
