---
id: t02-preflight
status: done
depends_on: []
touches:
  - scripts/plan_preflight.py
  - scripts/AGENTS.md
  - tests/test_plan_preflight.py
  - tests/fixtures/plan_preflight/**
  - plans/plan-preflight/steps/t02-preflight.md
lane: none
gate: python3 -m unittest discover -s tests -v && python3 scripts/plan_preflight.py --all && python3 scripts/plan_preflight.py plans/plan-preflight && python3 scripts/check_context.py && python3 scripts/build_indexes.py --check && git diff --check
claimed_by: ""
claimed_at: ""
evidence: "2026-12-04: The exact gate passed. All 81 unit tests passed. The latent overlap fixture returned 1 and reported s2/s3. See Verification."
---

# Write `scripts/plan_preflight.py`: the static check of latent overlaps and shared lanes

Read `plans/plan-preflight/plan.md` section "Facts" first: it defines the live check of the library, "can be ready at the same time" and "runs the controls".

The live check `plans.graph` looks only at the steps that are ready now. This script looks at every state that the plan can reach. It finds the pairs that will make a controls gate fail in the middle of a run.

## Change

- `scripts/plan_preflight.py` (new, Python standard library only, no YAML package):
  - Usage: `plan_preflight.py PLAN_DIR [PLAN_DIR ...]` or `plan_preflight.py --all` (every folder `plans/*/` that has a `steps/` folder; skip `plans/archive/`). Exit `0` when there is no error, `1` when there is an error, `2` for a bad argument or a step file that it cannot read.
  - Read the front matter of each `steps/*.md`: `id`, `status`, `depends_on` (inline list `[a, b]` or block list), `touches` (block list or inline list), `lane`, `gate`. Accept quoted and unquoted values. A step file with no front matter is an error with exit `2`.
  - Ignore steps with `status: done`. A `depends_on` entry that names a step that is done or unknown is not an edge.
  - For each pair (A, B) of steps that are not done, where neither is an ancestor of the other:
    - Touch overlap: a pattern of A overlaps a pattern of B. Two patterns overlap when some path can match both. Compare them segment by segment on `/`. `**` matches zero or more segments. Two segments overlap when they are equal, or one matches the other with `fnmatch.fnmatchcase`, or both contain a wildcard (`*`, `?`, `[`). This is conservative on purpose.
    - Shared lane: A and B have the same `lane`, and it is not empty and not `none`.
    - The pair is an **error** when a step G exists that runs the controls (its gate contains `check_context.py` or `deterministic_controls`) and G is A, or G is B, or G is an ancestor or descendant of neither A nor B. Then G can run while A and B are both ready, and the live check fails G. Otherwise the pair is a **note**: the driver serializes it, and no controls gate can see it.
  - Output, one line for each finding, sorted: `<plan>: error: <A> and <B> can be ready together while the gate of <G> runs the controls; touches overlap '<pa>' / '<pb>'` (or `share lane '<lane>'`), then the line `  fix: add one of them to depends_on of the other, or order both after <G>`. Print notes only with `--notes`. Last line: `<plan>: <n> error(s), <m> note(s)`.
  - The script starts with a docstring that has a `Run me when:` line: "I wrote or changed a plan, before its first run, and in CI."
- `tests/fixtures/plan_preflight/` (new): small plans, each a folder with `steps/*.md`. Use generic step names. At least:
  - `clean/`: four steps, two of them parallel with disjoint `touches`; one gate runs `check_context.py`. Passes.
  - `latent-overlap/`: step `s1` is first. Then `s2` writes `docs/issues/**` and `s3` writes `docs/issues/s3-*.md`, both after `s1`, neither after the other; `s2` has a gate with `check_context.py`. Fails with one error for `s2`/`s3`. This is the case that blocked a real run.
  - `latent-lane/`: two steps of lane `integration` after the same step, and a third step with a controls gate that can run beside them. Fails with one shared-lane error.
  - `lane-safe/`: the same two lane steps, but no step with a controls gate can run beside them (the only controls gate is an ancestor of both). Passes, and `--notes` prints one note.
  - `done-steps/`: the overlap of `latent-overlap/` with `s3` done. Passes.
  - Markdown fixture files keep the `.md` name only if `python3 scripts/check_context.py` accepts them as plans. If the controls read them as plans of this repository and fail, give the fixture files the suffix `.md.fixture` and let the test copy them to a temporary folder without the suffix (as the archived plan `adopt-controls` did).
- `tests/test_plan_preflight.py` (new): run the script on each fixture (copy to a temporary folder when needed) and assert the exit code and the finding lines. Add a table test of pattern pairs for the overlap function: `docs/issues/**` and `docs/issues/a-*.md` overlap; `src/a.py` and `src/b.py` do not; `src/**` and `tests/x.py` do not; `src/*/x.py` and `src/web/*` overlap; `**` and any path overlap; `data/x.csv` and `data/x.csv` overlap. Add a test that block lists, inline lists and quoted values parse the same. The file starts with a docstring that has a `Run me when:` line.
- `scripts/AGENTS.md`: generated. Run `python3 scripts/build_indexes.py`.

## Do not change

- Files outside `touches`. The `gate` command. The shim `scripts/check_context.py` (step `t01` changes it).

## Already done by earlier steps

- None in this plan.

## Done when

- The gate passes. `python3 scripts/plan_preflight.py tests/fixtures/plan_preflight/latent-overlap` (or the copied fixture) exits `1` with the error line.

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If you cannot finish, write "Resume notes" below. Keep the status `in_progress`.

## Verification

On 2026-12-04, this command passed in the step worktree:

```sh
python3 -m unittest discover -s tests -v && python3 scripts/plan_preflight.py --all && python3 scripts/plan_preflight.py plans/plan-preflight && python3 scripts/check_context.py && python3 scripts/build_indexes.py --check && git diff --check
```

All 81 tests passed. Both preflight invocations reported zero errors.
`python3 scripts/plan_preflight.py tests/fixtures/plan_preflight/latent-overlap`
returned 1 and reported the touch overlap between `s2` and `s3`.
The fixture files kept the `.md` suffix. The repository controls passed
without treating them as active plans.

## Resume notes

(none)
