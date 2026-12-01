---
id: 02-workspace
status: done
depends_on: [01-inventory]
touches:
  - samples/setup
  - exercises/linux/workspace.sh
  - exercises/linux/test_workspace.sh
  - exercises/linux/README.md
  - exercises/linux/env/*
lane: none
gate: bash exercises/linux/test_workspace.sh
requirements: [R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:38:51Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Build a repeatable practice directory

Reuse the Foo and Invoices data in `samples/setup`. Its bare `cd` sends the invoice writes to the real home directory. Make setup accept an explicit practice root and provide a documented safe default. Preserve the filenames, repeated invoice rows and totals that the text uses. Give the reader commands to start, restore a fixture and repeat.

Run twice under a temporary home from a different directory, including a path with spaces. Assert fixture contents, totals, no writes above the practice root and no damage to a pre-existing sentinel. Reset only a directory created for the exercise. Keep the reader's login files and other work intact.

If a lesson benefits from a disposable environment, document the launch and reset commands beside the native setup. Docker can supply a known Linux userspace. BusyBox can demonstrate how a particular applet behaves with the chapter’s arguments. Run Bash-specific examples in Bash. Windows Sandbox can host a Windows-side walkthrough. Put any needed launch files in `exercises/linux/env/` and run the relevant fixture check in the environment you describe.

## Resume notes

Done 2026-12-01. `bash exercises/linux/test_workspace.sh` gives ALL PASS. `bash exercises/linux/env/docker.sh test` also gives ALL PASS in ubuntu:24.04.
