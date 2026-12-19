# Review rules

These rules apply to automated code review of this repository. `AGENTS.md` holds the rules for the code.

## What to report

- Report a finding only if you can give the file, the line and a concrete failure.
- Treat these as important: private data in a tracked file, a weaker control or gate, a change of behavior without a test that proves it, and a document that no longer matches the code.
- Report at most five nits in one review. If there are more, give the count in one line. A long list of nits hides the important findings.

## What to skip

- The generated part of an `AGENTS.md` index, and all files in `plans/archive/`. Agents do not edit them by hand.
- Problems that CI already reports, for example formatting or a stale index.

## Later reviews of the same PR

- Report only important findings in the lines that changed after the last review. New nits in each round stop a PR from closing.
- Do not raise a decided finding again without new evidence.
