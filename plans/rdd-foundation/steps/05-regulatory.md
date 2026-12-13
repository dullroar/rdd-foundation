---
id: 05-regulatory
status: pending
depends_on: [03a-fca-pdfs, 04a-reference-data]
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

Partial work only. The registry has initial HPML, ATR, TRID calendar, FHFA,
FCA lending limit, flood, NFIP and HVCRE records. Snapshot records cover only
the captured day when legal effective dates are not proved. The FHFA county
record points to the 2027 archived object and requires an area and unit count.
The general creditor-office calendar is not a legal-holiday calendar. APOR
observations remain unsupported. D06 and D25 still need the missing original
FCA documents. Counsel must review legal readings and calendar windows.

The census has 146,528 sites. Only two HPML annual table amount cells have
explicit dispositions. All other sites remain unreviewed. `reconcile.py`
reports them; it does not classify them by hash or path. Continue with the
native readers, structured data, code, comparisons, fallback and prose. Extend
the crosswalk, source checks and boundary tests. Do not treat the partial tests
as proof of the acceptance requirements.

The registry schema has no `reference_data` kind. FHFA reference data must not
be labelled guidance. The lead will repair the predecessor schema and loader.
Further substantive work remains after that repair. Tests before the schema
change passed six partial cases, but the final seven-case gate fails at setup.

- Failing command: `PYTHONPATH=tests python3 -m unittest -v test_regulatory` (exit 1; `/settings/6/kind: 'reference_data' is not one of` the schema kinds).
- Working revision: `60d571eb4658a3ff09549691822cab99c44edcad`
- Observed phase: gate
- Saved work: `config/lending.yaml`, `foundation/reconcile.py`, `inventory/regulatory.csv`, `tests/test_regulatory.py`
- Missing permission or path: predecessor schema and loader need `reference_data` support; they are outside this step's touches.
- Next verification: repair the predecessor, then run `PYTHONPATH=tests python3 -m unittest -v test_regulatory` and continue the census review.
