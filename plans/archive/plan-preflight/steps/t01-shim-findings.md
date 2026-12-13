---
id: t01-shim-findings
status: done
depends_on: []
touches:
  - scripts/check_context.py
  - tests/test_check_context.py
  - plans/plan-preflight/steps/t01-shim-findings.md
lane: none
gate: python3 -m unittest discover -s tests -v && python3 scripts/check_context.py && python3 scripts/build_indexes.py --check && git diff --check
claimed_by: ""
claimed_at: ""
evidence: "2026-12-04: python3 -m unittest discover -s tests -v (73 passed); python3 scripts/check_context.py (all checks passed); python3 scripts/build_indexes.py --check and git diff --check passed."
---

# The shim prints the findings of each failed check

`scripts/check_context.py` runs the pinned library and prints one line for each group of checks: `ok   <script>` or `FAIL <script>`. On a failure it prints nothing more. An agent in a loop sandbox cannot run the library directly, so it cannot find the cause. Make the shim print the findings.

## Change

- `scripts/check_context.py`:
  - Move the part of `main` that turns the library JSON into output lines into a pure function, for example `render(result: dict) -> tuple[list[str], bool]` (the lines and "failed"). `main` prints the lines and returns the exit code. Keep the exit codes `0`, `1` and `2` and all current `ok`/`FAIL` lines, in the same order.
  - Under each `FAIL` line, print each finding of each failed check of that group, one line each, in the text format of the library: `  [<severity>] <rule_id> <path>[:<line>] <message>`. Use `-` when `path` is empty or null. Read the keys with `.get` so that a missing key does not crash the shim.
  - Print at most 20 finding lines for one `FAIL` line. When there are more, print `  ... <n> more (run: python3 -m deterministic_controls check --root . --profile ci --format text)`.
  - The `Run me when:` line stays. Update the module docstring: say that the shim prints the findings of failed checks.
- `tests/test_check_context.py` (new): import the shim from `scripts/` with `importlib`. Do not run the library. Test `render` with hand-written result dictionaries:
  - All checks pass: only `ok` lines, not failed.
  - `plans.graph` fails with two findings: the line `FAIL check_plan.py`, then the two finding lines in the exact format.
  - A finding with `line` 7: `path:7` in the line. A finding with an empty `path`: `-`.
  - 25 findings: 20 lines, then the `... 5 more` line.
  - A check that is not in a group fails: the line `FAIL <check_id>` and its findings.
  - The file starts with a docstring that has a `Run me when:` line, like the other tests.

## Do not change

- Files outside `touches`. The `gate` command. The pin, `controls.toml` and the CI workflow.
- The names in `GROUPS`.

## Already done by earlier steps

- None in this plan. The shim exists since the plan `adopt-controls` (archived in `plans/archive/`).

## Done when

- The gate passes. A failed check prints its findings.

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If you cannot finish, write "Resume notes" below. Keep the status `in_progress`.

## Resume notes

(none)
