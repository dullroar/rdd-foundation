---
id: 05-regulatory
status: pending
depends_on: [03b-dated-sources, 04a-reference-data]
touches:
  - config/lending.yaml
  - inventory/regulatory.csv
  - tests/test_regulatory.py
  - foundation/reconcile.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_regulatory
requirements: [R2]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Migrate values that derive from authority

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Populate the one file with all regulatory values, triggers, comparisons, coverage dates, calendars and reference choices from the census. Reconcile overlapping authorities by paragraph and actual use. Include LOS annual and deadline data, Compliance pack schedules and law embedded in both codebases. Check all numeric thresholds against the captured sources. Keep rule text and annual amounts separate. Preserve all historical windows and break out unsupported years. Bind every regulatory candidate to a key and reader or an explicit disposition. Include source and crosswalk checks in the test.

## Acceptance

Test the actual 2026/27 examples, ATR tiers, HPML rate-set vs consummation years, legal vs observed holidays, percentage points vs percent, HVCRE LTV by category, FCA and NFIP cutoffs. Require positive and negative evidence. No blanket transfer of V labels.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

None yet.
