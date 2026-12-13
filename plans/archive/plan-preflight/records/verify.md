# Clean-clone plan preflight verification

Date: 2026-12-04. Tested the integrated plan branch at commit `681da68`
before this record. The clone was clean before and after the proof cases.

| Command or proof | Result |
| --- | --- |
| `git clone --no-hardlinks --branch plan/plan-preflight <repo> <temp>` | Passed. `git status --porcelain` was empty. |
| `python3 -m unittest discover -s tests -v` | Passed, 86 tests. |
| `python3 scripts/check_context.py` | Passed, including plan, link, and secret checks. |
| `python3 scripts/build_indexes.py --check` | Passed. |
| `python3 scripts/plan_preflight.py --all` | Passed. Zero errors and notes for the plan and template. |
| Copy the template to `plans/tmp-proof`, add an unknown dependency, rebuild the clone's indexes, and run `python3 scripts/check_context.py`. | Expected exit 1. The shim printed `FAIL check_plan.py`, then `[error] plans.graph.unknown-dependency plans/tmp-proof 00-step-template depends on unknown step 'does-not-exist'`. The temporary plan was removed. |
| Run static preflight on `latent-overlap` and run `<cache>/venv/bin/python -m deterministic_controls check --root <temp> --profile ci --format text` with that fixture at `plans/latent-overlap`. | Both exited 1. The live result named `plans.graph.touch-overlap` for `s2` and `s3`, which matches the static pair and its witness gate `s2`. |
| Run the same static and live checks for `latent-lane`. | Both exited 1. The live result named `plans.graph.shared-lane` for `s2` and `s3`, which matches the static pair and its witness gate `s4`. |
| Remove each proof plan, rebuild the clone's indexes, and run `git status --porcelain`. | Passed. No diff remained. |

The live comparisons used the repository's pinned controls. In the temporary
fixture copies, the pair and its witness gate were ready together. Other steps
were marked done with test evidence. No check, gate, or fixture expectation
was weakened.

result: pass
