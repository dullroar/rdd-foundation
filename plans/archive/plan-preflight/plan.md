---
gist: "Read me when: you add the static plan preflight check, make the check_context shim print findings, or change the plan rules for latent touch overlaps, shared lanes and hooks that a later step activates."
---

# Plan: plan preflight in repo-template

This file is the high-level plan. The detail is in `steps/`. Every step is self-contained. Read this file for the shared facts.

## Approach

The fault is not in the control `plans.graph`. That control answers a correct question: "can two steps that are ready now conflict?" The fault is that the template asks that question only at run time, inside the step gates, where the step cannot change the answer. So this plan asks the static question before the run: "can two steps ever be ready at the same time, while a gate runs the controls, and conflict?" A new standard-library script answers it from the step files alone. The plan author runs it, and CI runs it on every pull request. An author who sees a finding adds a `depends_on` entry. That is the fix that worked in the run that found the fault.

The shim change is small: on a failed check, print the findings that the library already returns in its JSON result. The text format of the library is the model.

The rules for authors go where authors read: `AGENTS.md` (section `plans/`), the plan template `plans/for-each-plan/`, and `docs/ralph-looper.md` (what to do when a step blocks for a cause outside the step).

## Facts

- Library: `deterministic-controls`, pinned in `scripts/controls-requirements.txt`. `python3 -m deterministic_controls check --root . --profile ci --format json` gives `{"status": ..., "checks": [{"check_id", "status", "findings": [{"rule_id", "severity", "path", "line", "message", "evidence"}]}]}`. The text format (`--format text`) prints one finding as `  [<severity>] <rule_id> <path>[:<line>] <message>`.
- The live check in the library (`plans.graph`, rules `plans.graph.touch-overlap` and `plans.graph.shared-lane`): it takes the steps that are `ready` (status `pending` and every `depends_on` step `done`) or `in_progress`. For each pair of them where neither is an ancestor of the other, it gives an error when a `touches` pattern of one overlaps a pattern of the other, and an error when both have the same `lane` and that lane is not `none`.
- Two steps A and B can be ready at the same time when neither is an ancestor of the other in the `depends_on` graph. Three steps can be ready at the same time when no one of them is an ancestor of another. Proof: finish all ancestors of the three first; no ancestor of one is one of the others or a descendant of one of the others.
- A gate "runs the controls" when its text contains `check_context.py` or `deterministic_controls`.
- `ralph-looper` reads `gate` and `touches` of a step from the plan commit where the step worktree started (`~/repo-work/<repo>/<plan>/base/<step>`), not from the current plan branch. A change to the step file on the plan branch does not reach a step worktree that exists. See step `t04`.
- Do not compare literal versions in tests. Assert behavior.
- Run the full unit test suite (`python3 -m unittest discover -s tests -v`) before each commit, not only the test file of the step.

## Steps

| Step | Goal | Depends on |
| --- | --- | --- |
| [t01-shim-findings](./steps/t01-shim-findings.md) | The shim prints the findings of each failed check. | none |
| [t02-preflight](./steps/t02-preflight.md) | `scripts/plan_preflight.py`: the static check of latent overlaps and shared lanes, with fixtures and tests. | none |
| [t03-ci](./steps/t03-ci.md) | CI runs the preflight on every plan. | t02 |
| [t04-rules](./steps/t04-rules.md) | The plan rules: preflight before a run, the hook rule, the contract rule, a step that blocks for a cause outside the step. | t01, t02 |
| [t05-verify](./steps/t05-verify.md) | Verify the whole result on a clean clone and write the record. | t03, t04 |

## Parallelism

- `t01` and `t02` run together. `t01` touches the shim and its test. `t02` touches a new script, its test and its fixtures.
- `t03` and `t04` run together. `t03` touches the CI file and its test. `t04` touches `AGENTS.md`, `docs/` and `plans/for-each-plan/`.
- `t05` runs last.
- `python3 scripts/plan_preflight.py plans/plan-preflight` must pass on this plan. The gate of `t02` proves it.

## Follow-ups (not in this plan)

- `deterministic-controls`: the live rule `plans.graph.shared-lane` gives an error when two steps of one serial lane are ready at the same time. A serial lane exists for that case: the driver runs the steps one at a time. Propose that the rule gives an error only for two lane steps that are both `in_progress`. Propose also a static mode of `plans.graph` that does what `scripts/plan_preflight.py` does, so that the template can drop the script.
- Roll the new script, the shim and the rules out to the repositories made from the template.

## Risks

- **The preflight is too strict and gives false findings.** It reports a pair only when a third step with a controls gate (or one of the pair) can be ready at the same time. The fixtures of `t02` include a plan that must pass for that reason.
- **The glob overlap of the preflight differs from the library.** `t02` has a table test of pattern pairs. `t05` compares the preflight with the library on the fixture plans at each state that the fixtures define.
- **An author fixes a finding by removing a pattern from `touches`.** Then the driver fails the step when it writes the file. The rules in `t04` say: add `depends_on`, do not shrink `touches`.
