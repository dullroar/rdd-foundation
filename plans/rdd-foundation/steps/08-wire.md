---
id: 08-wire
status: pending
depends_on: [07-crosswalk]
touches:
  - contracts/**
  - vectors/**
  - foundation/contract.py
  - tests/test_contract.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_contract
requirements: [R3]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Specify the local review exchange and independent answers

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Define strict v1 JSON Schemas, canonical digest vectors and safe examples following contract.md. Use actual native field semantics from every input.schema.json. Include typed absent states, clock, view, provenance and replay. Do not circularly hash a digest field. Author independent expected outcomes for every regimes.md row. Explicitly distinguish advisory findings, LOS actions and status. Supply role-specific valid and invalid responses, synthetic crosswalk references and same-source comparisons. Include a complete, changed and insufficient case per domain plus the auditor matrix. Require all 18 registered keys exactly once in valid review responses with distinct evidence states. Allow a separate auditor result only. Include display order and authority pointers in the directory. Test TRID satisfied with ATR unresolved and ECOA triggered with VMI outside scope.

## Acceptance

Validate samples both ways. A cross-role response, unknown major, duplicate case, unexpected key, stale config, missing request, invented obligation, unsafe evidence, restricted attribute or different amount meaning masquerading as a conflict fails. Confirm coverage with catalog IDs.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

None yet.
