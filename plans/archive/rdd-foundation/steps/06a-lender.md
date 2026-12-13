---
id: 06a-lender
status: done
depends_on: [06-policy]
touches:
  - config/lending.yaml
  - schemas/lending.schema.json
  - inventory/policy.csv
  - inventory/dispositions.csv
  - foundation/reconcile.py
  - tests/test_lender.py
  - docs/lender.md
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_lender && PYTHONPATH=tests python3 -m unittest -v test_policy
requirements: [R5]
claimed_by: codex gpt-6.1-terra
claimed_at: "2026-12-13T21:14:28Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Adopt the 25 lender decisions with dated controls

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Turn lender-decisions.md D01–D25 into atomic entries or references in the existing config/lending.yaml. Record the actual owner, decision, rationale, policy or synthetic basis, effective selector, date, conflicts, prior value, consumer and review state. Link every seed assignment to its exact atomic controls. Supersede blanket OI-02 prospectively. Preserve OI-08, OI-14, verified source values and existing replay. Separate adopted guidance from binding dates in D25. Keep D07 a routing screen. Store no test facts as default evidence. Derive the readable decision register from the YAML.

## Acceptance

Cover all decision IDs, ordinary, changed and missing facts, dates either side of adoption and rejection of unsafe edits. Reject missing owner, overlapping authority, invented source, second policy copy or a threshold used to waive a duty. Include the existing $20m warning boundary and verify 9.99% versus 10% in the fictional screen.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

The lead added the registry schema to the editable paths. Record the decision owner and applicable D01–D25 IDs on the effective YAML row so the register can be derived and a missing owner rejected. Preserve compatibility with existing source and historical rows. The gate and acceptance are unchanged.

The lead independently ran 13 lender tests, 13 policy tests and the 24
regulatory regression tests at worker commit `8c1e7ad` with both frozen
consumer pins. Context and whitespace checks passed. The registry has
151 atomic control references across the 25 decisions. There are 150
owned rows and one link to the independent D25 legal source. All 126
linked issue seeds retain their first action.

The local examples check configured choices and missing evidence.
Native reader coverage and release projections follow in steps 06b and
09. The paired consumer workflows still require their own evidence.
Keep the disputed D25 dates and the missing February 2027 APOR observation
visible in review.
