---
id: t05-verify
status: done
depends_on: [t03-ci, t04-rules]
touches:
  - plans/plan-preflight/records/verify.md
  - plans/plan-preflight/steps/t05-verify.md
lane: none
gate: python3 -m unittest discover -s tests -v && python3 scripts/check_context.py && python3 scripts/build_indexes.py --check && python3 scripts/plan_preflight.py --all && test -s plans/plan-preflight/records/verify.md && grep -q '^result: pass' plans/plan-preflight/records/verify.md && git diff --check
claimed_by: ""
claimed_at: ""
evidence: "2026-12-04: exact t05 gate passed with 86 unit tests. Clean-clone checks passed. Unknown dependency and both live graph failures matched expected findings. See ../records/verify.md."
---

# Verify the whole result and write the record

Do not trust the earlier steps. Prove the result from a clean clone.

## Change

- Clone the plan branch into a temporary folder outside the repository (`git clone --branch <plan branch> <this repository path> <temp>`). In the clone run: the full unit test suite, `python3 scripts/check_context.py`, `python3 scripts/build_indexes.py --check`, `python3 scripts/plan_preflight.py --all`.
- Prove that the shim prints findings: in the clone, copy `plans/for-each-plan/` to `plans/tmp-proof/`, make a `depends_on` entry name an unknown step, run `python3 scripts/check_context.py`, and keep the `FAIL` line and the finding line. Delete the copy.
- Compare the preflight with the live library on the fixtures: for each fixture that has an error, set the status of the steps so that the pair of the error and the step G are ready at the same time (the other steps `done`), and run `python3 -m deterministic_controls check --root <copy> --profile ci --format text` on a copy that has the fixture under `plans/`. The library must report the same pair. Use the library from the cache of the shim (`$XDG_CACHE_HOME/deterministic-controls/<commit>/venv/bin/python`, default `~/.cache/...`). If the sandbox refuses that command, write that in the record and stop with `status: blocked`: the operator runs it.
- `plans/plan-preflight/records/verify.md` (new): one row for each command above, with the result. Do not write a personal path: write `<temp>` and `<cache>`. The last line is `result: pass` only when each row passed.

## Do not change

- Files outside `touches`. The `gate` command. Any file of the clone stays in the clone.

## Already done by earlier steps

- `t01` to `t04`: the shim, the preflight, CI and the rules.

## Done when

- The gate passes.

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If you cannot finish, write "Resume notes" below. Keep the status `in_progress`.

## Resume notes

(none)
