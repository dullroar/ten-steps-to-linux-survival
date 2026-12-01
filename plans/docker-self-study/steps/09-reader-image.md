---
id: 09-reader-image
status: pending
depends_on: [02-audit-start, 03-audit-files, 04-audit-search, 05-audit-editor, 06-audit-network, 07-audit-operations, 08-audit-admin]
touches:
  - exercises/linux/env/*
  - .dockerignore
  - exercises/linux/README.md
lane: none
gate: bash exercises/linux/env/docker.sh smoke && bash exercises/linux/env/docker.sh test
requirements: [R2, R3]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Build the reader image and the common replay entry points

Read all catalog shards for tools, users, services and seed data. Extend the existing wrapper. Pin the Linux distribution release and record the resolved base and installed versions at verification. Bake the actual book Markdown, samples, workspace, verifier, case files and new coverage/lab sources into /book. Keep the build context small. Do not copy Git history or personal configuration. Install Bash, Python and the tools identified in the catalog, including PTY, archive, man and networking tools. Ensure documentation pages and indexes survive a minimized base. Verify Python, vi and the pre-existing case suite in the image.

Implement `build`, `shell`, `test`, `smoke`, `check GROUP` and `check all`. Keep the existing shell and test entry points and the documented image override usable. Supply a stable, non-root account, writable HOME, /book as the known source directory and a seeded practice root. Starting a new shell restores initial state. Expose a documented in-container command to select a lesson and prepare its fixtures. Dispatch group setup/replay from `exercises/linux/labs/GROUP/`; document exact interfaces, report location and how chapter-specific package lists, build inputs or optional services are discovered. Absent groups may not pass a replay. Build from the exact worktree contents including new, uncommitted inputs. Never reuse another worker's image by accident.

The smoke command builds, enters through the reader launcher, checks identity, cwd, tool availability and initial invoice totals, writes a sentinel, exits, reopens and proves a reset. Verify the packaged image works with no source bind mount. Test mode must still run the original workspace test. Use a real disposable service fixture to test the dispatcher if needed. Leave group-specific implementations to their owners.

For check GROUP, replay that group's frozen obligations and current text, then run its original verifier group(s) and the coverage results checker against the newly produced report. For check all, run every group, test_verify.py and verify.py --all in the image and reconcile the complete results with the catalog. Propagate any child or cleanup failure. Run with no external egress, including when local peers are needed.

## Resume notes

Record the last verified result and the next action here if interrupted.
