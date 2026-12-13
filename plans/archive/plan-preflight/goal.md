# Goal: plan preflight in repo-template

## Ralph loop prompt

Use this prompt for each loop iteration. It has no chat history, so keep it complete.

> You work on plan `plan-preflight` in this repository. Read `AGENTS.md`, then `plans/plan-preflight/goal.md` and `plan.md`.
> Open the step file you were given. Work only in the worktree you were given, on its branch.
> Do only that step. Change only the files in `touches`.
> Run the full unit test suite and the `gate` command. If one fails, find the cause and fix it. Do not weaken or delete the gate.
> When the gate passes, set `status: done` and write `evidence` (command, result, date). Commit.
> If you cannot finish, keep `status: in_progress`, write what remains under "Resume notes" in the step file, and commit.
> If you are blocked, set `status: blocked` and write the reason. Do not guess.
> Never push, publish, change a remote or change a GitHub setting.
> Never write secrets or personal data in any file. Write in Simplified Technical English.

## Goal

This repository is `repo-template`. Every new repository starts as a copy of it. A long plan in a repository made from this template found four faults that come from the template. Each fault blocked a step after four attempts, and no worker could repair it from inside the step:

1. The control `plans.graph` checks only the steps that are ready now. A plan passes it on the default branch, when no two steps are ready at the same time. In the middle of a run, two steps with overlapping `touches` (or with the same serial lane) become ready together. Then every gate that runs `scripts/check_context.py` fails, for a cause that is not in the step.
2. `scripts/check_context.py` prints only `FAIL check_plan.py`. It does not print the findings. The worker cannot see the cause, and the loop sandbox does not let it run the library directly.
3. An earlier step left a hook: its code calls a registry entry that a later step adds. When the later step adds the entry, the tests of the earlier step fail. Those tests were not in the `touches` of the later step. A test of the earlier step that counts items ("the catalog has 27 entities") failed in the same way.
4. A step told the worker to write a data file in a shape that the code of an earlier step refuses. The code was not in the `touches` of the step. Two workers wrote their work, could not pass the gate, and blocked. One of them worked around the code in its test, so the test passed but the real command still failed.

After this plan, a plan author finds fault 1 before the first run with one command, CI finds it in the pull request that adds the plan, the shim prints the findings of every failed check, and the plan rules tell the author how to prevent faults 1, 3 and 4 and what to do when a step blocks for a cause outside the step.

## Done when

- `python3 scripts/check_context.py` passes, and on a failed check it prints each finding under the `FAIL` line.
- `python3 scripts/plan_preflight.py --all` passes on this repository, and it fails on the fixture plans that have a latent overlap or a latent shared lane.
- CI runs `python3 scripts/plan_preflight.py --all`.
- `AGENTS.md`, `plans/for-each-plan/` and `docs/ralph-looper.md` have the new rules.
- `python3 -m unittest discover -s tests -v` passes.
- Every step of this plan is `done` with evidence.

## Out of scope

- Any repository other than this one. The rollout to repositories made from the template is a separate task.
- Changes to the pinned library `deterministic-controls`. A follow-up for that repository is in `plan.md`.
- Changes to `ralph-looper`.
- Pushing, publishing, changing a remote or a GitHub setting.
