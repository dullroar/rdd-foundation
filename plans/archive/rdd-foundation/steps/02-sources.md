---
id: 02-sources
status: done
depends_on: [01-census]
touches:
  - foundation/sources.py
  - scripts/rdd_sources.py
  - inventory/source-requests.csv
  - tests/test_sources.py
  - scripts/AGENTS.md
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_sources && python3 scripts/rdd_sources.py --check-requests
requirements: [R1]
claimed_by: codex gpt-6.1-terra
claimed_at: "2026-12-13T18:33:42Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Build the content-addressed authority archive

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Implement import and offline check commands for the operator step. Read all manifests, builders/sources.yaml, builders/sources.lock.yaml, LOS parameter and annual URLs, citations, guides, notice and FIG references, opinion records and issue links. Create a request ledger for missing authority, definitions, statutes, commentary, Federal Register annual changes and dated reference tables. Prioritize HPML 2027, applicable limits and commentary, 1002.14 including official interpretations, 617.7100/7200, YBS guidance, NFIP and HMDA instructions. Separate third-party examples, guidance, unsupported or unverifiable records and operative authority. Design stable IDs and revision-aware aliases. No network in this command.

## Acceptance

Import rejects a changed byte, conflicting alias, unsafe archive path, empty source and silent replacement. Duplicate bytes can share storage while distinct legal versions retain metadata. Check that a failed fetch never becomes a new pin.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

None yet.
