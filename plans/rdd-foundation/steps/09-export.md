---
id: 09-export
status: done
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
claimed_by: codex gpt-6.1-terra
claimed_at: "2026-12-13T21:59:03Z"
evidence: gate passed 2026-12-13 (driver-verified)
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

The lead independently ran the exact nine-test gate and double-build
check on clean worker commit `ef3163aa3af2db659cfbf5876f027078cab33ee5`.
The two builds used this revision and produced the same bytes. The lead
also verified the candidate with both consumer checkout variables
unset. Context and whitespace checks passed.

The candidate has 630 listed payload files. These include 86 sealed
LOS reference CSVs and 262 sealed Compliance pack files. An explicit
path and hash inventory accounts for 170 excluded LOS CSVs. It preserves
the delegation evidence without releasing actor-specific identifiers.
The candidate lock SHA-256 is
`c26f9cb9660a5e2a69c9eec847c5d5db8285c29cde7bdd86bd2cad321059562b`.

The D07 fixture changes one value in both generated projection specs.
Its native reader remains a review hold. Step 09a adds the frozen issue
package. The final clean revision needs its own two-build check and
external digest record.
