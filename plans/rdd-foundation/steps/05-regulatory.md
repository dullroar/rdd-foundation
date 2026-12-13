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

Partial work only. The predecessor schema supports `reference_data`. Both FCA
PDF requests are acquired. The registry separates FCA guidance from lender
adoption and retains the material-change condition. A source snapshot alone
does not establish a full legal effective period. Counsel must review scope,
dates and calendar choices. APOR observations remain unsupported.

The selected review boundary is documented in `foundation/reconcile.py` and
checked against the frozen census. It includes 63 LOS regulatory seed values,
533 Compliance seed leaves, 55 annual cells, 102 holiday cells, 649 deadline
cells and nine named HPML code sites. Of 1,411 sites, 158 map to settings, 144
are for policy review, 379 are metadata and 730 remain unresolved. The full
census has 146,528 sites; the rest are not silently classified as regulatory
or nonregulatory. In particular, other HPML and HVCRE code, Compliance rule
implementations and native reference tables need review. The gate detects a
missing selected site, stale value digest and a source not named by its mapped
setting. It does not prove that all regulatory candidates are selected.

The acquired 2027 FHFA county workbook is indexed by area and unit count.
Historic HPML appraisal amounts cover 2015 through 2027; unsupported years
require review. The Reg B 30-day no-closing clause is conditional on a waiver.
DL-20 and DL-21 refer to the meeting, not the scheduling date. The archive did
not locate 12 CFR 1003.5 for DL-32. LOS annual NFIP 2027 values and historical
application of snapshot rules need dated evidence. Complete the HMDA layout and
Appendix B dispositions, remaining deadline duties, reader traces and source
checks before calling the step complete.

The exact gate passed 16 tests on this partial work. Continue implementation,
then rerun `PYTHONPATH=tests python3 -m unittest -v test_regulatory`. A passing
partial gate does not establish the step's full acceptance.
