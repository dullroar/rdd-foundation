# Handoff to the local lead

The files are plans only. No project changes are included. Copy the matching folder under `plans/` into a clean planning branch of each target. Use an independent local repository based on repo-template for the proposed foundation. Keep its controls, remove example product assumptions in the named steps, and check its license. No remote creation, upload, PR, push, provider spending or gist publication is authorized by these files.

## Order of work

1. Opus or Sol checks the four SHAs in `assessment.md`, the current AGENTS and child indexes, Git differences since the pins, and `ralph-looper/docs/planning.md` and `docs/orchestration.md`. Rebase the plan on actual paths before launch. Seek an explicit scope decision for a change to a protected acceptance condition. For routine drift amend the unstarted plan and preflight it. Do not edit archived history.
2. Finish `rdd-foundation` first. Supply local detached clean baseline copies in `RDD_LOS_BASE` and `RDD_COMPLIANCE_BASE`, outside worker trees. The acquisition step belongs to the operator. Stage approved public source material in `RDD_SOURCE_STAGE` and preserve a reason for unavailable sources. The export must identify the frozen commit and digest. Set `RDD_BUNDLE` to the verified export for the consumer operator steps. Do not use a moving branch or sibling-relative checkout in a gate.
3. Start `rdd-review` in compliance_poc and `rdd-origination` in reg-driven-los-poc against that same bundle. Independent work may overlap. For minimum spend finish Compliance first. Set `RDD_REVIEW_ROOT` to a clean checkout of the completed review revision and `RDD_REVIEW_PYTHON` to its absolute interpreter for the LOS join. The LOS join owns the real end-to-end proof. A changed contract goes through a new foundation export and both import checks before replay. The last operator checks outbound links against the matching local docs and resolves publication URLs before release.
4. Stop on a proved conflict or material gap at the owning step. Keep the other independent work available. Use a fresh worktree and the documented amendment and resume workflow. Never have a worker patch another repository. Archive plans only after the final run. Refresh indexes and run controls again after any move. Publishing and approval of a legal interpretation stay separate.

## Before each launch

Substitute the folder name for PLAN. Use Bash gates and a local branch. Keep the step gates and rule expectations independent of workers. After the census, break up any step whose true write set is too large for one worker. Check the plan contents, regenerate indexes, stage only the plan and its index, review the diff and commit it before using the driver. Confirm local tools, provider live-test flags off, dependencies cached, clean synthetic data and disposable databases. The first context check may install its pinned controls. LOS uses Python 3.12 and the dev wrapper with uv. Compliance needs its isolated requirements and the documented test import path. Foundation uses Python 3.12 and its declared build dependencies.

```bash
python3 scripts/build_indexes.py
python3 scripts/plan_preflight.py plans/PLAN --notes
python3 scripts/check_context.py
python3 "$RALPH_HOME/lib/pick_step.py" explain plans/PLAN --max 2
```

The local lead supplies RALPH_HOME and reviews the preview. Select the usual Sonnet or Terra worker through the installed Claude or Codex driver profile. Use `ralph-looper --repo "$PWD" --plan PLAN --agent claude --jobs 2` or the Codex equivalent only after local authorization. No vendor model IDs are hardwired. Start with one job on limited hardware. Do not run both drivers on one plan. Use `--status` between runs. Operator steps run only a gate. Exit 12 normally means the operator must supply an artifact or do the named work on the plan branch and restart. Check gate output before retrying.

## Cost and safety

Use focused offline tests on each step. Run the expensive suite once at the join using a script step where practical. Do not call provider APIs or live checks. Existing budget ledgers and provider rules continue to apply. Keep runtime output outside Git in the driver's work directory. Keep each step within its files, including generated output. Read-only baselines are evidence, never migration targets. Record the actual result, command, date, skipped checks, risk and next verification. An unset external prerequisite cannot count as a passing test.


## Copyable brief for Opus or Sol

> Take the local lead on the installed plan. Read its goal, agreement, handoff, assessment and scope before delegating. Reconcile the pinned revisions with the current target and verify the first batch. Respect the rollout order, preserved controls and offline budget. Assign one ready step per Sonnet or Terra worktree. Keep the operator steps with the lead. Validate each actual gate, explain material differences and record the exact revision for the next repository. Do not publish or spend provider funds. Stop only for a real decision or missing prerequisite. Return the joined evidence, remaining exceptions, and what a practitioner can demonstrate.


## Directory and lender decisions for this revision

Use [alignment](alignment.md), [decisions D01–D25](lender-decisions.md) and [the baseline ledger](issues.csv) in all three plans. The 18-entry directory is mandatory in the apps and all five business artifacts. Preserve historical grouping only for compatibility. Use the separate policy auditor. Carry the checked ledger schema, baseline seeds and decision test vectors in the release. Do not use these planning files at runtime. Count each original entry once, even if the work splits. Verify current statuses before retaining or resolving anything. The local lead splits a large domain batch by seed or duty into preflighted steps before assigning workers. Give each native issue file one writer at a time. Assign the first four proof examples early. Resolve routine lender choices with the decision record. Preserve missing legal or factual evidence explicitly.
