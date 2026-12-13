---
id: 01-guidance
status: done
depends_on: []
touches:
  - AGENTS.md
  - README.md
  - .agents/skills/review/SKILL.md
  - .claude/skills/review/SKILL.md
lane: none
gate: cmp .agents/skills/review/SKILL.md .claude/skills/review/SKILL.md && grep -Fq 'Some ideas here were taken from [Ponytail](https://github.com/DietrichGebert/ponytail) with great gratitude.' README.md && python3 scripts/check_context.py
claimed_by: codex gpt-6.1-terra
claimed_at: "2026-12-12T15:53:53Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Write a shared coding rule and a read-only review skill

Add a short block in or next to the standing rules in `AGENTS.md`. Mark its bounds with `<!-- BEGIN SHARED IMPLEMENTATION RULE -->` and `<!-- END SHARED IMPLEMENTATION RULE -->`. The block tells planners and workers to confirm the need, trace callers and data, and choose in this order. Use existing repository code, standard library or platform features, installed dependencies, then a small complete implementation. Justify a new dependency, abstraction or option with a current requirement. Prefer removing obsolete code when the contract permits it. Preserve security, accessibility, validation, error handling, correctness and effective tests.

Write the `/review` skill at `.agents/skills/review/SKILL.md` and copy it to `.claude/skills/review/SKILL.md`. Cover local changes, a commit, a branch range, a completed plan and an existing PR. Name the base and head or the exact local diff scope, including staged, unstaged and relevant untracked paths. For a plan, check acceptance, evidence and relevant callers. For a PR, accept a read-only snapshot with its refs from the operator. If host threads are in scope, report incomplete collection. A session starts from repository rules, the task and the supplied evidence. It has read-only repository access and no publication credentials.

Trace callers, callees and data paths. Verify claims about dead code and expected load. Each material finding gives severity, requirement or invariant, file and line, a reproducible failure or concrete counterexample, impact, smallest fix and verification. Separate optional improvements and the conditions that would justify them. Give the tested scope, skipped checks, reason and residual risk. Say when no material finding was found and give the coverage. Carry prior decisions forward and reopen a decided finding only with new evidence. The reviewer does not edit files, requirements or PRs.

Add this sentence in an acknowledgement in `README.md`.

> Some ideas here were taken from [Ponytail](https://github.com/DietrichGebert/ponytail) with great gratitude.

Record the gate result and the local inputs used to walk through each supported review target. Use Resume notes for any untested target.

## Evidence

- Starting revision: `98443786b521fac5515cdbfd97d45186837667ae` on `step/agent-engineering/01-guidance`.
- The gate in front matter exited 0. The skill copies match, the acknowledgement is present, and all context checks passed.
- Local changes: used `git status --short` and `git diff -- AGENTS.md README.md` at the starting revision. Status identified both untracked skill paths, which require direct inspection. There were no staged changes.
- Commit: used `git show --stat 11adb40`; its parent is the base and `11adb40` is the head.
- Branch range: used `git diff --stat b20065e 11adb40`, with `b20065e` as base and `11adb40` as head.
- Completed plan: used `plans/archive/plan-preflight/goal.md` for acceptance and `plans/archive/plan-preflight/records/verify.md` for recorded evidence. Relevant implementation and callers require review for a complete finding.
- Existing PR: the operator supplied a read-only packet for PR 11 with `refs.json` and `change.diff`. The base is `main` at `035f6573f6ed27da9e154f92d640fe07baf42936`; the head is `plan/plan-preflight` at `a7f8698b54c963236756aa8249d85bbe18422c1e`. The target scope is the supplied diff: preflight and context scripts, CI, rules, archived plan and evidence, fixtures and tests. The walkthrough identified the refs and changed paths. Host threads were outside its scope. It did not verify packet completeness against the host, review all changes, trace callers or run the PR tests.
- These are input and scope walkthroughs, not a test of reviewer behavior or a full review of those targets.
