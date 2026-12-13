---
gist: "Read me when: you want to see the format of a plan. (Template only. Copy this folder to start a plan.)"
---

# Plan: <plan name>

This file is the high-level plan. The detail is in `steps/`.

## Approach

Describe the approach in a few short paragraphs. Name the main decisions and why.

## Steps

| Step | Goal | Depends on |
| --- | --- | --- |
| 01-first-step | <one sentence> | none |

## Parallelism

Name the steps that can run at the same time. They must not touch the same files.

Run `python3 scripts/plan_preflight.py plans/<plan-name>` before the first run.
It must pass.

## Risks

- A later step adds a registry entry that earlier tests call or count. Include
  those test files in the later step's `touches`. State which setup may change.
- <Risk and how you handle it.>
