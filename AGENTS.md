# Agent contract

This repository is `rdd-foundation`. It supplies versioned regulatory sources and demonstration lender decisions for the Farm Credit RDD suite.

For source provenance, dated settings, review holds and release promotion,
read [the foundation memory](memory/foundation-release.md). For the reader
directory and its limits, read [coverage](docs/coverage.md). The
[release guide](docs/release.md) owns build and rollback instructions. Keep
the auditor separate from regulatory authority. Do not treat a planned issue
route or a native trace link as proof of closure or duty equivalence.

## Standing rules

1. **No private data in tracked files.** Do not put PII, secrets, keys, tokens, passwords, personal paths or private host names in a file that Git tracks, because the repository can become public and its history keeps deleted text. This includes memory, plans, docs, logs and examples. Use placeholders. Keep working files outside the repository (see `~/repo-work` below).
2. **Start all work on a branch.** Do not commit to `main` directly, because a change reaches `main` only through a PR whose checks pass. This applies in a Git worktree too. A worktree does not replace a branch: create the branch first, or create the worktree with a new branch (`git worktree add -b <branch> <path>`).
3. **Write documents in Simplified Technical English** (ASD-STE100), or close to it. Use short sentences, one idea in each, active voice, simple words and consistent terms. The readers are technical and worldwide. Many do not read English as a first language. This rule applies to all Markdown and other English text.
4. **Do not push, publish or force-push** without authorization from the user, because other people can see a push and you cannot fully undo it. When the user says "PR it" or runs `/prit`, that is authorization to push the current branch, open a PR, merge it and delete the merged branch. See `docs/prit.md`. It does not cover other branches or force-push.
5. **Do not weaken the controls.** They are the evidence that a change is safe, so a weaker control hides the problem. You may run the local checks at any time. CI runs them in all cases. Do not change or disable the controls, the pin (`scripts/controls-requirements.txt`), `controls.toml` or the workflows to make an unrelated task pass. The driver checks the gate and `touches` of each step. A change to the gate or a file outside `touches` fails the step. For routing, see `docs/routing.md`.
6. User instructions come first. If sources conflict, use this order: user, this file, the named plan, `docs/`, `memory/`, code and tests, old notes.

<!-- BEGIN SHARED IMPLEMENTATION RULE -->
## Implementation rule

Before planning or changing code, confirm the need and trace the callers and data. Choose a solution in this order: existing repository code, standard library or platform features, installed dependencies, then a small complete implementation. Justify each new dependency, abstraction or option with a current requirement. Remove obsolete code when the contract permits it. Preserve security, accessibility, validation, error handling, correctness and effective tests.
<!-- END SHARED IMPLEMENTATION RULE -->

## Context

`memory/`, `plans/` and `scripts/` each have a generated `AGENTS.md` index. Its header holds the rules of that folder. `docs/` is for humans and has an index that you edit by hand: `docs/README.md`.

1. Read `memory/AGENTS.md`, `plans/AGENTS.md` and `scripts/AGENTS.md`.
2. Open only the files whose "Read me when" or "Run me when" line matches your task.
3. Stop when you know the decision, the files, the limits and how to verify.

A memory file starts with this front matter. The index is built from it.

```yaml
---
gist: "Read me when: <the situation in which an agent needs this file>"
---
```

### Plan rules

- A step file has front matter: `id`, `status`, `depends_on`, `touches`, `lane`, `gate`. A step is done only when its `evidence` is recorded.
- Give each step its own worktree and branch where steps can run in parallel.
- Run `python3 scripts/plan_preflight.py plans/<plan>` before the first run and after any change to `depends_on`, `touches`, `lane` or `gate`. CI runs it on every plan. The live control `plans.graph` sees only the steps that are ready now. It does not see conflicts that can occur later.
- Fix a preflight error with `depends_on`. Put one step of the pair after the other. Do not remove a path from `touches` to pass preflight. The driver fails a step that writes outside `touches`.
- **Hook rule.** A later step can add a registry entry, plug-in, gate or configuration key that earlier code already calls when it exists. List the earlier test files in the later step's `touches`. State which setup changes are allowed. Prefer earlier tests that already satisfy the hook.
- Apply the hook rule when earlier tests count or list items that a later step adds. Include the earlier test files in `touches`, or write those tests to check a minimum or a named item instead of an exact total or list.
- **Contract rule.** If a step writes a file that earlier code reads or validates, check that the existing code accepts the required folder, name and format before the run. If it does not, add a small step to change that code first. Do not bypass the reader in a test. The real command would still fail.
- If the cause is outside the step, the worker records it in "Resume notes", sets `status: blocked` and does not retry. The orchestrator or operator takes over. See [how to reopen the step](docs/ralph-looper.md#when-a-step-blocks-for-a-cause-outside-the-step).

### Generated indexes

Run `python3 scripts/build_indexes.py` after any change to a memory, a plan or a script.
CI uses the pinned `context.index-freshness` control to reject stale indexes.
Run `python3 scripts/check_context.py` for the context checks.
See [Local and hosted verification](#local-and-hosted-verification) for the complete gate.

## Validation

Run the smallest check that proves your change. For any change to Markdown, memory, plans or scripts, run `python3 scripts/check_context.py`.

### Test setup and ownership

- Load and validate shared immutable inputs once per run or isolated worker. Give each test its own mutable files, state and environment.
- Check the existing assertion owner before you add a test. Preserve each distinct input, failure and execution boundary.
- Before you retire an assertion, map it to a retained owner. Update the links from every requirement and gate that it covers.

### Local and hosted verification

Run the complete local test and context gate from the repository root.
The test command below uses the Python interpreter from the controls environment.
It also needs the packages in [requirements-build.txt](./requirements-build.txt).
To supply them without changing the controls cache, run these commands in a
temporary shell before the gate. Use the same Python version for both environments.

```sh
set -e
build_deps=$(mktemp -d)
python3 -m pip install --target "$build_deps" -r requirements-build.txt
export PYTHONPATH="$build_deps${PYTHONPATH:+:$PYTHONPATH}"
```

```sh
set -e
python3 scripts/secret_guard.py --tracked
controls_bin=$(python3 -c 'from scripts.check_context import pinned, ensure_environment; print(ensure_environment(*pinned()).parent)')
PATH="$controls_bin:$PATH" python3 -m deterministic_controls check --root . --profile ci --format json
python3 scripts/plan_preflight.py --all
PATH="$controls_bin:$PATH" python3 -c 'import deterministic_controls'
PATH="$controls_bin:$PATH" python3 -m unittest discover -v -s tests
python3 scripts/check_context.py
```

To mirror the PR-only range guard, run `python3 scripts/secret_guard.py --range "$BASE_SHA..$HEAD_SHA"` with the actual base and head commits. Record `git rev-parse HEAD` and the working tree status with the results. Verify the hosted workflow and required job conclusions on the exact PR head before merge. Treat missing, stale, skipped, neutral and failed evidence as distinct from success. Report test skips and their reasons. A required test or prerequisite that skips does not prove that it passed.

Supply the PR number and workflow run ID for these hosted checks.

```sh
gh pr view "$PR_NUMBER" --json headRefOid,url
gh pr checks "$PR_NUMBER"
gh run view "$RUN_ID" --json headSha,status,conclusion,jobs,url
gh run view "$RUN_ID" --log
```

Compare the PR head with the run head and the checkout SHA in the log. Check the required job names and conclusions. Recheck after the head changes.
