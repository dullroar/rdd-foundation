# Running a plan with ralph-looper

`ralph-looper` is a separate repository (`dullroar/ralph-looper`). It runs the steps of a plan with a coding agent. It works with any repository that uses the plan layout in [AGENTS.md](../AGENTS.md).

## Why a separate repository

- One copy of the loop code. A fix applies to all repositories.
- A repository can still change the behavior. Add an optional `plans/<plan>/loop.yaml`.

## Where files go

| What | Where | Tracked? |
| --- | --- | --- |
| Goal, plan, steps, step status | `plans/<plan>/` | Yes |
| Output log, usage records, locks, pause flags | `~/repo-work/<repo>/<plan>/` | No |
| Git worktrees of the plan | `~/repo-work/<repo>/<plan>/worktrees/` | No |

On Windows, use `%USERPROFILE%\repo-work\<repo>\<plan>\`.

## How a run works

1. The loop makes a branch `plan/<plan>`.
2. It picks a ready step. A step is ready when all steps in `depends_on` are done.
3. It makes a worktree and a branch for the step. An agent works there.
4. The agent runs the step `gate` command and records `evidence`.
5. The loop merges the step into `plan/<plan>`.
6. The loop writes a usage block to `driver.out` (agent, model, tokens, cost where known).

## Stop and restart

- You can stop the loop at any time, for example with a crash, a kill or an empty token budget.
- All state is in Git (step files) and in `~/repo-work`. No state is in chat.
- Start the loop again with any agent. It reclaims old claims and continues the unfinished step.

## When a step blocks for a cause outside the step

A gate can fail on a control the step did not change, such as `plans.graph`.
The worker can also stop with a note that the fix is outside `touches`. Very
short attempts with few calls after the first attempt are another sign. Read
the findings that `scripts/check_context.py` prints under each `FAIL` line
before you decide what caused the block.

The driver reads `gate` and `touches` from the plan commit that started the
step worktree. A change to the step file on the plan branch does not change
the contract of a worktree that already exists.

The worker records the cause in "Resume notes", sets `status: blocked` and
does not retry. The orchestrator or operator reopens the step:

1. Save useful work from the old step branch. If needed, commit useful
   uncommitted work to that branch. Put a local tag on the commit to keep it.
2. On `plan/<plan>`, acquire the `merge.lock` lock in the plan work folder.
   Correct `depends_on` or `touches` in the step file and set
   `status: pending`. Record the cause and the tag name in "Resume notes".
   Commit the change before releasing the lock.
3. With no worker using the old step worktree, remove that worktree and its
   branch `step/<plan>/<step>`.
4. In the plan work folder, remove only the state for that step.
   Delete `attempts/<step>`, `results/<step>`, `base/<step>` and
   `spec/<step>.md`.
5. On the plan branch, run `python3 scripts/plan_preflight.py plans/<plan>`.
   Once it passes, restart the driver. It starts the step from the new plan
   commit. Delete the local tag after the step finishes.
