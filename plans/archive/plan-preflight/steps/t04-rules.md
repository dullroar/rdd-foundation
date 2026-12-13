---
id: t04-rules
status: done
depends_on: [t01-shim-findings, t02-preflight]
touches:
  - AGENTS.md
  - docs/ralph-looper.md
  - docs/README.md
  - plans/for-each-plan/**
  - plans/AGENTS.md
  - plans/plan-preflight/steps/t04-rules.md
lane: none
gate: python3 -m unittest discover -s tests -v && python3 scripts/check_context.py && python3 scripts/build_indexes.py --check && python3 scripts/plan_preflight.py --all && grep -q 'plan_preflight.py' AGENTS.md && grep -q 'plan_preflight.py' plans/for-each-plan/plan.md && grep -qi 'hook' AGENTS.md && grep -qi 'outside the step' docs/ralph-looper.md && git diff --check
claimed_by: ""
claimed_at: ""
evidence: "2026-12-04: The exact gate passed in the step worktree. All 85 tests passed, context and index checks passed, and preflight found no errors."
---

# Write the plan rules: preflight, the hook rule, the contract rule, a step that blocks for a cause outside the step

Read `plans/plan-preflight/goal.md` (the four faults) and `plan.md` section "Facts" first. Write in Simplified Technical English. Keep the text generic: no project names.

## Change

- `AGENTS.md`, section `### plans/`: add these rules as bullets, short:
  - Before the first run of a plan, and after each change to `depends_on`, `touches`, `lane` or `gate`, run `python3 scripts/plan_preflight.py plans/<plan>`. CI runs it on every plan. The live control `plans.graph` sees only the steps that are ready now, so it cannot find these faults before the run.
  - Fix a preflight error with `depends_on`: put one step of the pair after the other. Do not remove a path from `touches` to pass the preflight. The driver fails a step that writes a file outside `touches`.
  - The hook rule: when step B adds something that code of an earlier step A already calls when it exists (a registry entry, a plug-in, a gate, a configuration key), B makes the tests of A see new behavior. Put the test files of A in the `touches` of B, and say in B which setup changes are allowed. Better: A writes its tests so that they already satisfy the hook.
  - The same rule applies to a test of A that counts or lists items (for example "the catalog has 27 entities"). When B adds an item, that test fails. Put it in the `touches` of B, or make A test a minimum or a named item, not an exact count.
  - The contract rule: when a step tells the worker to write a file in a shape that code of an earlier step reads or validates (a data folder, a file name, a column layout), check that this code accepts the shape before the run. If it does not, add a small step before it that changes that code. Do not let the worker work around the code in a test: the real command still fails.
  - A step that blocks for a cause outside the step (a plan-graph finding, a missing file in `touches`, a wrong dependency) is for the orchestrator or the operator, not for the worker. The worker writes the cause in "Resume notes" and sets `status: blocked`. It does not try again. See `docs/ralph-looper.md`.
- `plans/for-each-plan/plan.md`: in section "Parallelism", add: "Run `python3 scripts/plan_preflight.py plans/<plan-name>` before the first run. It must pass." In section "Risks", add one example risk line for the hook rule.
- `plans/for-each-plan/steps/00-step-template.md`: in the comment under `touches`, add two short lines: if this step adds something that code of an earlier step calls or counts, list the test files of that step here; if this step writes files that code of an earlier step reads, make sure that code accepts them.
- `docs/ralph-looper.md`: add a section `## When a step blocks for a cause outside the step`. Content:
  - Signs: a gate fails on a control that the step did not change (for example `plans.graph`), or the worker stops early with a note that the fix is outside `touches`. Short attempts (seconds, few calls) after the first are a sign.
  - The shim prints the findings under each `FAIL` line. Read them first.
  - The driver reads `gate` and `touches` from the plan commit where the step worktree started, not from the plan branch. So a change to the step file on the plan branch does not reach an existing step worktree.
  - The procedure to reopen a step, in order: keep the useful work of the old step branch (a tag on its commit); on the plan branch, under the lock file `merge.lock` of the work folder, change the step file (`depends_on`, `touches`), set `status: pending`, write the cause and the tag name in "Resume notes", and commit; remove the step worktree and the branch `step/<plan>/<step>`; delete `attempts/<step>`, `results/<step>`, `base/<step>` and `spec/<step>.md` in the work folder. Then run `python3 scripts/plan_preflight.py plans/<plan>` on the plan branch. The driver starts the step again from the new plan commit. Delete the tag when the step is done.
- `docs/README.md`: update the line of `ralph-looper.md` only if it lists the sections.
- `plans/AGENTS.md`: generated. Run `python3 scripts/build_indexes.py`.

## Do not change

- Files outside `touches`. The `gate` command. The shim and the preflight script.

## Already done by earlier steps

- `t01-shim-findings`: the shim prints the findings of each failed check.
- `t02-preflight`: `scripts/plan_preflight.py`, its usage line and its output format.

## Done when

- The gate passes. A new author who reads `AGENTS.md` and the plan template runs the preflight before the first run.

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If you cannot finish, write "Resume notes" below. Keep the status `in_progress`.

## Verification

On 2026-12-04, the complete gate passed in the step worktree:

```sh
python3 -m unittest discover -s tests -v && python3 scripts/check_context.py && python3 scripts/build_indexes.py --check && python3 scripts/plan_preflight.py --all && grep -q 'plan_preflight.py' AGENTS.md && grep -q 'plan_preflight.py' plans/for-each-plan/plan.md && grep -qi 'hook' AGENTS.md && grep -qi 'outside the step' docs/ralph-looper.md && git diff --check
```

All 85 tests passed. The context and index checks passed. Preflight reported
zero errors and zero notes for both plans. The routing index did not need a
change after regeneration. The document index does not list sections.

## Resume notes

(none)
