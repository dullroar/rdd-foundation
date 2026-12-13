---
id: 04-registry
status: done
depends_on: [01-census]
touches:
  - foundation/settings.py
  - schemas/lending.schema.json
  - tests/test_settings.py
  - docs/value-model.md
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_settings
requirements: [R2]
claimed_by: codex gpt-6.1-terra
claimed_at: "2026-12-13T18:28:53Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Type and validate the single YAML

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Implement strict parse and lookup semantics from contract.md. Specify precedence of legal floor, narrower lender policy and synthetic scenarios. Reject duplicate/unknown keys, implicit coercions, unsafe YAML, gaps disguised as carry-forward, overlaps, invalid unit conversions, unknown sources, cycles, unsupported choices and policy attempts to waive a legal duty. Keep a documented branch for unresolved evidence. Support decimal money, rate units, calendars, ordered rule tables and structured policy. Produce a schema and a validation error pointing to the offending record.

## Acceptance

Use fixtures for equal thresholds, a cent either side, year end, leap day, time zones, incompatible units, amended records and simultaneous legal and policy windows. Never select a row by file order.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

None yet.
