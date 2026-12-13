---
id: 01-ci-fixtures
status: done
depends_on: []
touches:
  - .github/workflows/context.yml
  - tests/test_prit.py
  - tests/test_workflow.py
lane: none
gate: python3 -m unittest discover -s tests && python3 scripts/check_context.py && python3 scripts/plan_preflight.py --all
claimed_by: codex gpt-6.1-terra
claimed_at: "2026-12-12T16:59:54Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Cover the shipped template while sharing setup

Run ordinary unittest discovery once in the existing context job, including
shortcut, preflight, workflow, /prit, secret and smoke tests. Replace the
standalone shortcut test in this job since discovery includes it. Preserve
the required context job, all existing events and triggers, strict guards,
controls profile, pin, report artifact, read-only permissions and action SHAs.
On PR explicitly check out the full head SHA. The merge helper will require
that head to include the current default base. Keep full history for old-copy
and range checks.

Use the pinned control environment once for the command and smoke tests.
The existing check_context.py cache bootstrap can supply that environment
to the hosted workflow while leaving the formats and checks intact. Ensure
the complete hosted suite has its pinned dependencies and history. Report
the current tests that would silently skip if setup is missing. Refactor
test_prit.py to build an immutable seed fixture once per module and copy it
into an isolated temporary location for each test. Bound cleanup to scratch
directories. Check that tests which write refs cannot affect another case.
Keep fake service state isolated. Record baseline and after timings, counts,
and which distinct tests and workflows still execute.

## Evidence

- The baseline has 91 discovery tests in 10.32 seconds and 38 focused
  `/prit` tests with a 3.75 second median. See [baseline](../baseline.md).
- One module seed replaces repeated bare init, seed clone, commit, push and
  work clone operations. Each case copies the seed once. A new test changes
  one copied remote and fake host state, then checks the seed and another
  copy. Copies do not use shared Git object hard links.
- Three warm focused runs passed 39 tests in 2.97, 2.87 and 2.91 seconds
  wall time. The median is 2.91 seconds. One local full discovery run passed
  93 tests in 9.588 seconds, with no skips. These samples do not measure
  hosted CI and include two new tests.
- Discovery runs the shortcut, preflight, workflow, `/prit`, secret guard,
  context shim and fresh and old copy smoke tests. It replaces only the
  separate shortcut test command. The single context workflow still runs
  both tracked-file and PR commit-range secret scans, the pinned CI controls,
  plan preflight and report upload. The PR checkout uses the head SHA and
  full history.
- The fresh and old smoke classes can skip when the library is missing. The
  old copy test can also skip when the adoption commit or its parent is
  missing. CI bootstraps and imports the pinned library before discovery.
  The smoke tests use the same cached environment as the controls command.
  A repository created from this template does not have the template history,
  so the old copy test may skip there. The template checkout uses full history
  and exercises that test. Checkout does not persist credentials.
- A scratch repository made from `git archive` and the current edits, with
  one new root commit, passed 93 discovery tests with exactly one skip:
  `OldCopyTest.test_old_copy_matches_after_adopt_apply` lacked template
  history. Its pinned CI controls, tracked secret scan and plan preflight
  passed. This is a local simulation, not a hosted workflow run.
- The full gate passed locally. Hosted timing and execution are not yet
  measured. Verify them on the PR after this plan is integrated.
