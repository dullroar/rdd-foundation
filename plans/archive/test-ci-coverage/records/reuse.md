# Reuse decision

## Result

The measurements support retaining the existing tests and workflow. See [assertion ownership](assertions.md) before changing any of these boundaries.

## Measured candidates

Measurements use the same Linux, Python, cached controls pin and repository as [the baseline](baseline.md), now at commit `4d8cdc55a8ff263d3005ea3839ff7b070d9cf888`. Warm standalone `unittest discover -s tests -p test_prit.py` took 4.21, 4.20 and 4.13 seconds (45 tests each). The smoke module took 1.26, 1.29 and 1.24 seconds (2 tests each). These are separate invocations, not additive measurements of a single full run. The baseline full discovery median is 10.73 seconds. Each command passed without skips.

| Rank | Candidate and measured bound | Decision |
| --- | --- | --- |
| 1 | Prit: median 4.20 seconds, 45 cases. One shared seed and 45 fixture copies, including one deliberate isolation copy. | The one-time seed is already reused. The copies own mutable remotes and fake service state. The whole 4.20 seconds is only a loose upper bound on all Prit work, not a predicted saving. Do not merge cases or share mutable state without profiling and isolation proof. |
| 2 | Fresh and old smoke paths: median 1.26 seconds for two cases. | Fresh template and old-template adoption have different inputs and contracts. Keep both and their clean/bad-plan checks. |
| 3 | Duplicate schema and graph loads inside the pinned controls library. Baseline CI profile median 0.14 seconds total. two front-matter loads per step are only part of that time. | Profile total is an upper bound on possible local saving, not a measurement of parse cost. The implementation is in the separately pinned library, outside this step's authorized paths. Do not alter the pin or bypass checks. |
| 4 | Preflight: median 0.03 seconds in its own process. shim median 0.16 seconds, not a workflow step. | Separate processes and distinct latent versus live graph assertions need separate execution. A cross-process cache has invalidation and tamper risks. No cache is justified here. |

The plan asks for a single validated snapshot per meaningful run or worker. The controls library currently loads the same front matter separately for schema and graph. That is an unresolved library-level optimization opportunity, not a claim that the default is met. Address it in a separately scoped library change with file replacement, content, validation, missing-file and tamper tests. No longer-lived cache was introduced. Reusing the installed library or standard library cannot change that internal runner without changing its implementation or pin.

## Regression probe

In a separate local scratch clone, replace only the final latest-run identity assertion in `verify_pr_evidence` with `insist(True, ...)`. Run `test_prit.Merge.test_new_attempt_during_verification_refuses_merge` through unittest discovery with `-k test_new_attempt_during_verification_refuses_merge`. The `completed` new-attempt subcase fails its expected exit 1 because the fake merge returns exit 0. The `in_progress` subcase passes. The run reports one failure and zero errors. It uses fake `gh` and a local bare remote.

## Verification

The step gate and context check passed. A sequential local run of tracked guard, controls CI profile, preflight, full verbose discovery and context shim passed in 13.81 seconds. Discovery ran 99 tests in 13.225 seconds with no skips. The host was also running other work, so this single elapsed time is not a paired speed comparison. Local scratch logs stay outside Git. Hosted checks and exact candidate evidence remain step 04 work. The PR-only commit range and hosted deployment are not simulated as evidence here.
