# adopt-plan-preflight: specification

## Requirements

### R1. The pinned plan checker runs in this repository

- Example: a plan with two unordered steps that touch the same path. The checker exits with 1.
- Acceptance check: the gates of the four steps.

## Limits

The executor changes only the files in the `touches` of its step. The executor does not weaken a check, change a gate, push or publish.
