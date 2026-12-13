---
id: t03-ci
status: done
depends_on: [t02-preflight]
touches:
  - .github/workflows/context.yml
  - tests/test_workflow.py
  - plans/plan-preflight/steps/t03-ci.md
lane: none
gate: python3 -m unittest discover -s tests -v && python3 scripts/check_context.py && grep -q 'python3 scripts/plan_preflight.py --all' .github/workflows/context.yml && git diff --check
claimed_by: ""
claimed_at: ""
evidence: "2026-12-04: python3 -m unittest discover -s tests -v (86 passed); python3 scripts/check_context.py passed; the workflow preflight grep and git diff --check passed."
---

# CI runs the preflight on every plan

A pull request that adds or changes a plan must show a latent overlap before the plan runs. At that time all steps are pending, so the preflight sees the whole graph.

## Change

- `.github/workflows/context.yml`: in the job `context`, after the step "Run the ci profile of the controls", add a step `name: Plan preflight` with `run: python3 scripts/plan_preflight.py --all`. No `continue-on-error`, no `paths` filter. Keep every other step, the job name `context`, the pinned `uses:` lines and `permissions: contents: read`.
- `tests/test_workflow.py`: add a test that the workflow has a step that runs `python3 scripts/plan_preflight.py --all`, and that it comes after the controls step. Keep all current tests.

## Do not change

- Files outside `touches`. The `gate` command. The other workflow steps.

## Already done by earlier steps

- `t02-preflight`: `scripts/plan_preflight.py` with `--all`. It exits `0` on this repository.

## Done when

- The gate passes.

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If you cannot finish, write "Resume notes" below. Keep the status `in_progress`.

## Resume notes

(none)
