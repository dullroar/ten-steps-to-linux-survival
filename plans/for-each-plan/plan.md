---
gist: "Read me when: you want to see the format of a plan. (Template only. Copy this folder to start a plan.)"
---

# Plan: <plan name>

This file is the high-level plan. The detail is in `steps/`. Define the requirements and acceptance checks in [spec.md](./spec.md).

## Approach

Describe the approach in a few short paragraphs. Name the main decisions and why.

Copy the step template for each task. Give each copy a unique ID and a matching filename, then remove the placeholder. Start actual IDs at `01-`. Ralph reserves `00-` for templates.

## Steps

| Step | Goal | Depends on |
| --- | --- | --- |
| 01-first-step | <one sentence> | none |

## Parallelism

Name the steps that can run at the same time. They must not touch the same files.

## Risks

- <Risk and how you handle it.>
