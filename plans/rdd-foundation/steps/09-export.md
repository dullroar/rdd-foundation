---
id: 09-export
status: pending
depends_on: [06b-reader-coverage, 08-wire]
touches:
  - foundation/release.py
  - foundation/reconcile.py
  - scripts/rdd_release.py
  - tests/test_release.py
  - scripts/AGENTS.md
  - docs/release.md
  - catalog/**
  - vectors/**
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_release && python3 scripts/rdd_release.py --check
requirements: [R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Build reproducible release files and drift checks

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Implement python3 scripts/rdd_release.py --export DIR for a clean frozen commit. Build the complete bundle in contract.md with JSON access to all values and source alias mappings. Include the consumer projection specifications, a mapping for all historical CSV and pack paths, exact hashes and a local reproducibility command. Join final key IDs to vectors and catalog. --check must build twice in disposable directories without network and compare. Document pin rotation, changed duties, diff by value and consumer, rollback and independent review. Add a drift check for unclassified values or missing readers. Refresh indexes.

## Acceptance

A byte change, lost alias, mismatched revision or stale generated file fails. An authorized lender setting change affects exactly the expected consumer paths. Old bytes still replay with the previous release. Output contains no machine-local paths or wall clock noise.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

None yet.
