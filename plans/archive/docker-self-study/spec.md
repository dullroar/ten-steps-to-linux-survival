# Docker self-study course specification

Status: approved by the owner on 2026-12-01 (instruction to implement). Completed 2026-12-02; see `steps/` for evidence.

## Goal and scope

Ship the book with a disposable Linux practice environment, a guided workbook and a self-study curriculum. The learning scope is the current book from introduction through appendices and colophon. BSD-only and PowerShell/CMD examples are outside the exercise target. In mixed examples keep the Linux actions. Preserve the existing native Linux practice path and published book formats. Slide-only material, translations, a hosted lab, an image registry and publishing a release are outside this plan.

### R1. Account for every printed Linux example and exercise

**Documented basis.** The owner requested all Linux examples and exercises, including the ones that should fail. The Makefile defines the book inputs. The previous plan's inventory includes slides and describes an earlier revision.

**Protected check.** Audit all current book inputs against planning baseline `b30be8b` and existing inventory IDs. Read prose, tables, Try it/Check pairs, fenced transcripts (including different prompt styles), standalone scripts, continuations, editor keys and follow-up variations. Make an enumerable catalog per group. Each row needs a stable ID, original and current source locator, reader action or classification, start state, tools/fixtures, expected status and observable, and a case or replay binding by integration. One ordered scenario can cover many rows if it proves each observation. Give output, artwork, bare glossary entries, host-only Docker bootstrap and excluded platform text a specific disposition and reason. A command shown with operands in a “reference” example is an audit candidate. Compare the current sources again after edits.

**Example.** The printed SSH login and the existing configuration-inspection exercise each get their own result. A configuration dump cannot establish a login. Fail the coverage gate for missing, duplicate, stale, unexecuted or unbound learner actions and for an exclusion that hides a Linux action.

### R2. Provide the same lab to learners and tests

**Documented basis.** The owner requested Dockerfile(s), directories and sample files. The repository already supplies `samples/setup`, `exercises/linux/workspace.sh` and `exercises/linux/env/docker.sh shell|test`.

**Design assumption for approval.** Start with one Ubuntu-based reader image. Add an isolated service or a second userspace only where the audit identifies a real need. The reader uses Docker and the documented launcher. Build-time package access is allowed. Runtime practice must work with loopback or a private, internal Docker network and the resources packaged at build time.

**Protected check.** Build from a clean checkout, launch as an ordinary user with a real home and TTY, and reach the documented book and practice directories. Seed the named files, permissions, ownership, timestamps, archives, logs, services and missing paths each lesson needs. Preserve `Foo`, `Invoices`, the native reset contract and existing launcher modes. Publish exact host build/start and in-container prepare, reset, exit and cleanup commands. Each learner action must work with the fixtures visible through those commands. Keep host home, devices, Docker socket and writable host mounts outside the learner environment. Isolate worktree resources and remove only resources owned by that session. Confirm a fresh launch resets the previous session's changes.

### R3. Prove the intended behavior inside the built image

**Documented basis.** The owner requested successful examples and the specific failures shown in the book. The original verifier runs isolated Bash cases and limits privileged commands.

**Protected check.** Execute the actual reader commands and keys from the stated directory, as the stated user, with the indicated filesystem state. For each action assert a visible result (stdout, stderr, file contents, state change, protocol exchange or screen observation) and relevant status. For an intentional error assert the failing command's own status and diagnostic or specified no-change effect. A later successful command must not mask it. For variable data check stable properties, e.g. child PID identity or diagnostic class. Bound all interactive/background work and test cleanup. Run the existing inventory checker on the Git checkout, the workspace and verifier tests, and the full pre-existing case suite inside the reader image for runtime behavior. No Docker socket or Git history is required in the learner image.

**Adaptation rule.** Prefer provisioning paths, exact command implementations, users and real local endpoints. Change an operand for a local target or correct a stale command only when necessary. Show the exact container version in the book, link it to the original ID and prove the same operation and teaching result. Preserve the author's explanation and mark historically different output where it matters. A stub is legitimate when creating the stub is itself the printed exercise. An echo wrapper, canned protocol transcript, dry run of an actual copy, or source inspection cannot prove an operation that the example asks the reader to perform.

**Boundary cases.** Run privileged package or service work only inside a disposable, narrowly scoped exercise environment, separately from the non-root denial examples. Use real local packages and peers. For kernel or obsolete software examples, such as rebooting a machine or installing the dated FreeRDP dependencies, identify the exact observable. A container lifecycle demonstration is acceptable only for a lesson about lifecycle that it actually reproduces. If the original effect cannot be achieved within this boundary, retain the row as blocked and request an owner decision with the command, observed failure and proposed change. No silent skips or conversion of executable examples to historical reference.

### R4. Ship a study guide tied to verified practice

**Documented basis.** The owner named the study guides in `learn-programming-the-weird-way` as the model.

**Protected check.** Provide a beginner guide covering orientation, all ten numbered steps and appendix exercises. Use the method of predicting, running, observing and explaining. Give each unit a book heading, lab setup, a verified worked sequence, a variation or failure, a reset and a self-check with evidence or an answer. Map all in-scope catalog actions to a guide unit, using compact groups where appropriate. Check source links, stable IDs and command bindings. At release, repeat a representative unit from each edition using only reader instructions.

### R5. Give an independent learner a course they can finish

**Documented basis.** The owner requested overall self-study direction informed by the reference curriculum.

**Protected check.** Include audience and prerequisites, outcomes, an ordered route with time estimates, exact readings and guide/lab assignments, checkpoints with remediation and a reusable evidence log. End with a cumulative container exercise, expected artifacts and a self-scoring rubric. Check all references and ID mappings. Complete the capstone from a fresh session using the published directions. Session length and pacing are editorial decisions.

### R6. Deliver the book, study guide and curriculum in PDF and EPUB

**Documented basis.** The owner requested companions for the completed PDF and EPUB book. The reference project ships each volume in both formats. This repository builds the book and README from Markdown with Make and Pandoc.

**Protected check.** Keep the book at `build/pdf/TenStepsToLinuxSurvival.pdf` and `build/epub/TenStepsToLinuxSurvival.epub`. Ship `TenStepsToLinuxSurvivalStudyGuide` and `TenStepsToLinuxSurvivalCurriculum` beside it in each format. Check six distinct, readable artifacts. Rebuild in scratch, compare with shipped content, verify titles, TOCs, section order, code, printed navigation and EPUB links/spine. Include stable book and unit names for offline navigation and a discoverable repository/launcher route for a PDF-only or EPUB-only reader. Preserve existing book edition checks and regenerate README from source. The learner image does not need TeX or the publishing toolchain.

## Execution agreement

The executor may change paths delegated by its step, build local images, fetch build dependencies, start disposable local peers and produce the tracked reader artifacts. Preserve earlier protected checks. Do not send mail externally, contact real lesson targets, publish images, push branches or give the learner a privileged Docker run. Full validation is the literal gate of step 24 plus its recorded clean-reader walkthrough. Record date, command and result in each step's evidence and keep large logs outside Git.

Return to the owner for contradictory requirements, a scope change, an unavailable required behavior or a protected check that needs to change. Record the actual example and smallest decision needed. Distinguish an incorrect check, outdated book text, a withdrawn requirement and a tolerated violation. Use the repository exception template for the last case. Only the owner can approve a coverage exception. Report its effect on the original all-examples goal.
