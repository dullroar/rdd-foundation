---
gist: "Read me when: you need the proof that test-levels.toml is valid, that the full level passed on the plan head, and the regression command with its time."
---

# Declare record

runner-commit: 866c80f162ca8697a345dbeb5933a33c8434e8ce
validator: ok
full-level: passed
ids-equal-to-audit: yes
verdict: fresh
regression: python3 -c "import io,sys,unittest; ... discover('tests', pattern='test_[a-su-z]*.py') ..." (all test files except `test_template_smoke.py`), 41.7 seconds on the host

## What the file declares

- `[levels.full]`: the commands of `.github/workflows/context.yml`. Three commands run only in hosted CI and are in `ci_only`: `secret_guard.py --range`, the controls install into `$GITHUB_PATH` and `pip install -r requirements-build.txt`. The timeout is 30 minutes (three times the median of 70.4 seconds is 211 seconds, so the minimum of 30 applies). `ids = "unittest-verbose"`.
- `[levels.regression]`: the buffered unittest command with pattern `test_[a-su-z]*.py`. It skips only `test_template_smoke.py` (about 29 seconds alone). It runs all other test files, which cover the sources, the policy, the lender decisions, the release, the readers and the secret guard.
- Three `[[escalate]]` rules, each with a reason: shared test modules and fixtures (`compare_ids = true`), test discovery and infrastructure, and security controls with the hosted workflow. No rule has a command, so no command had to pass on the base commit.

## Known differences from the hosted workflow

The parity test `tests/test_levels_parity.py` names each one.

- Controls check and import check: the hosted job puts the controls on `PATH` in an earlier step. A level command must stand alone, so it sets `PATH` itself. The check does not write the `--report` file.
- Test run: the hosted job runs `python3 -m unittest discover -s tests`. The full level runs the same discovery with a buffered verbose report (start dir `tests`, pattern `test*.py`). The audit says `report-split: no` for this form.

## IDs

The audit was run again on the commit that holds the parity test. The IDs of the audit and of the full check are equal (246 IDs). The first audit had 236 IDs. The 10 new IDs are the tests of `test_levels_parity`. The audit tool does not keep its ID file, so this step compared the count and the run hashes of the audit with the check, and did not run `suite_ids.py compare` on the audit file itself.

## Commands that ran

| Command | Result | Time |
| --- | --- | --- |
| `levels.py validate test-levels.toml` | `levels: ok` | under 1 s |
| `python3 tests/test_levels_parity.py` | 10 tests OK | under 1 s |
| `checkpoint.py check . test-levels <scratch>/rt/test-levels f73071b --level full` | `CHECK PASSED` | 83.5 s (secret guard 6.6, controls 6.6, preflight 0.0, import 0.0, suite 70.2) |
| `audit.py` on f73071b, 3 runs, buffered command | `audit pass`, 246 IDs, median 70.4 s | about 4 min |
| `suite_ids.py compare <check IDs> <check IDs>` | `equal: 246 IDs` (self-check of the tool) | under 1 s |
| `evidence.py status . test-levels <scratch>/rt/test-levels` | `verdict fresh` | under 1 s |
| regression command | exit 0 | 41.7 s |

## Skipped checks

- Hosted CI on the exact head: not run here. Next check: `gh pr checks` after the PR exists.
- The three `ci_only` commands: they cannot run on the host. The parity test checks that they stay in `ci_only`.
- `suite_ids.py compare` of the audit ID file against the check IDs: the audit tool deletes its ID file. Risk: a changed ID with the same count is not found by this record. Next check: run the audit with the tool that keeps its scratch, or compare the hash of the check IDs with `d6626e093ca8ae0d`.

## Planner text

Keep the gate of each step focused: run only the tests of the files that the step changes, and leave the full suite to the driver. Name each shared fixture or shared test module (`tests/fixtures/`, `tests/test_policy.py`) in the step, so that the `escalate` rules of `test-levels.toml` can ask for the full level.
