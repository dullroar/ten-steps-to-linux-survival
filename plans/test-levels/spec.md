# test-levels: specification

The requirements come from the rollout table of the parent plan `test-scheduling` in `ralph-looper` (rollout, "Migration for each shape"), shape `content-book`.

## Requirements

### R1. The repository declares its full level, or records why none applies

- `test-levels.toml` with the existing checks of the repository as the full level, or the record `declaration: not-applicable` with a reason.
- Acceptance check: the gate of `f01-declare`.

## Limits

The executor changes only the files in the `touches` of its step. The executor does not weaken a check, change a gate, push or publish.
