---
gist: "Read me when: you need to shorten the repo-template test gate and preserve coverage."
---

# Keep the template efficiency work auditable

Reduce repeated parsing, fixture construction and equivalent assertions where the measurements support it. Preserve the existing full test and release paths. The [goal](goal.md) specifies what must pass.

## Baseline at e422f6f3cef4c1e55e908aa46c9c69c571fcd92c

Default branch `main`. These entries come from the tracked tree. Confirm branch protection, exact checks, timings and the complete local inventory in step 01.

- [.github/workflows/context.yml](../../../.github/workflows/context.yml) runs on pull_request, push, workflow_dispatch with jobs context. Entry points include `python3 scripts/secret_guard.py --tracked`, `python3 scripts/secret_guard.py --range "$BASE_SHA..$HEAD_SHA"`, `python3 scripts/plan_preflight.py --all`.

Start from the merged test and CI efficiency plan. Check that the current unittest discovery still runs the shared PR evidence tests once, the fixture initialization count has not regressed, and all generated-template smoke paths are covered. Measure repeated plan front matter reads by `scripts/check_context.py` and `scripts/plan_preflight.py` without conflating their distinct assertions.

Keep starter copy behavior, the exact-current-PR evidence tests, bad-plan fixtures, controls, shortcut marker negative tests, skill parity and the archived evidence. Document this plan as maintenance of the current baseline and record a no-change result if shared fixture work is already sufficient.

## Steps

| Step | Evidence | Depends on |
| --- | --- | --- |
| [01-baseline](steps/01-baseline.md) | Test inventory, timing and candidate duplicate list | None |
| [02-reuse](steps/02-reuse.md) | Assertion map, parser counts and fixture isolation | 01-baseline |
| [03-guidance](steps/03-guidance.md) | Maintenance instructions and review decisions | 02-reuse |
| [04-verify](steps/04-verify.md) | Coverage, workflow parity and full gate results | 03-guidance |

## References

- [Ralph runner efficiency](https://github.com/dullroar/ralph-looper/pull/29) and [template efficiency](https://github.com/dullroar/repo-template/pull/13) show fixture reuse, full discovery and verification on the exact candidate.
- [LOS performance](https://github.com/dullroar/reg-driven-los-poc/pull/12) describes the baseline, assertion map and common gate. `compliance_poc` local commit `94da1e6b6530eb492391865dff952a411560dfc6` is the source prototype for counting parses, protecting mutations and refreshing changed input.
- [Ralph review workflow](https://github.com/dullroar/ralph-looper/pull/28) and [template guidance](https://github.com/dullroar/repo-template/pull/12) describe the implementation order, fresh review, decisions and shortcut log.
