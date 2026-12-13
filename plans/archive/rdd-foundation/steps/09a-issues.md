---
id: 09a-issues
status: done
depends_on: [09-export]
touches:
  - inventory/issues.csv
  - contracts/issue-disposition.json
  - foundation/issues.py
  - foundation/release.py
  - scripts/rdd_release.py
  - tests/test_issues.py
  - tests/test_release.py
  - docs/release.md
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_issues && PYTHONPATH=tests python3 -m unittest -v test_release && python3 scripts/rdd_release.py --check
requirements: [R5]
claimed_by: codex gpt-6.1-terra
claimed_at: "2026-12-13T22:14:58Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Freeze the issue inventory and reconciliation format

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Validate pinned issues.csv against the census. Export the frozen seed rows and a schema for per-repo results in the digest-checked bundle. Do not turn planned routes into statuses. Include evidence and residual fields from alignment.md. Preserve seed identity, domain, native ID or heading and immutable locator. Require links to applicable decision IDs and derived keys. Allow many child findings and new deltas without changing the original denominator. Associate the 25 decision families with mandatory mutation vectors for reader tests.

## Acceptance

Prove 63 plus 323 unique baseline entries, 126 primary or secondary decision links and 85 Decision routes. Reject missing or duplicate seeds, orphan children, stale references, fabricated closures and an untested lender assumption. Rebuild twice.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

The lead independently checked all eight issue tests on worker commit
`166fee5c1525dd5f5de0fa5526b0ad5bbedfb5a9` and exported that clean
revision. The exported lock matched the worker's separate double-build
check. Offline verification with both native checkout paths unset
checked all 632 payload files.

The frozen CSV matches the original seed bytes. All 386 original
entries, 126 linked decisions and 85 Decision routes remain intact.
The disposition schema requires independently verified evidence for
closure, boundary and implemented-policy claims. The 25 mutation
vectors specify proof for the consumer reader steps. The Foundation
release does not assign downstream results.
