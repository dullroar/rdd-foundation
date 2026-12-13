---
id: 11-verify
status: done
depends_on: [10-readers]
touches:
  - docs/release.md
lane: none
gate: python3 scripts/rdd_sources.py --check && python3 scripts/rdd_release.py --check && python3 scripts/check_rdd_docs.py && python3 scripts/build_indexes.py --check && python3 scripts/check_context.py && PYTHONPATH=tests python3 -m unittest -v test_issues && PYTHONPATH=tests python3 -m unittest -v test_lender
requirements: [R4]
agent: script
run: python3 -m unittest discover -s tests -v
claimed_by: script cli-default
claimed_at: "2026-12-13T22:29:39Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Verify the complete foundation before export

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

The driver runs offline discovery. The lead then freezes the passing local revision, exports it into an empty operator directory and records the revision and bundle digest outside the repo for both operators. Do not record an export of a worktree with uncommitted changes as a release.

## Acceptance

All baseline, negative, coverage, source, directory and rebuild tests pass. Repeat export at the same revision and compare digests before moving to the two consumers.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

None yet.
