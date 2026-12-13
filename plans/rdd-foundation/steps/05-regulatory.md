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

Partial work only. The predecessor schema supports `reference_data`. Both FCA
PDF requests are acquired. The registry separates FCA guidance from lender
adoption and retains the material-change condition. A source snapshot alone
does not establish a full legal effective period. Counsel must review scope,
dates and calendar choices. APOR observations remain unsupported.

The selected review boundary is documented in `foundation/reconcile.py` and
checked against the frozen census. It includes 63 LOS regulatory seed values,
533 Compliance seed leaves, 55 annual cells, 102 holiday cells, 649 deadline
cells and 26,847 literals, comparisons and fallbacks in the LOS AR/deadline
and Compliance domain rule files. Of 28,249 sites, 368 map to settings, 147
are for policy review, 905 are metadata and 26,829 remain unresolved. The
full census has 146,528 sites. Other source paths and code outside that defined
boundary remain unreviewed; the gate does not prove they are nonregulatory.
Most selected code sites have only AST context and still need individual duty,
reader, source and unit review. Do not treat this triage as a legal finding.
The gate detects a missing selected site, stale value digest and a source not
named by its mapped setting.

The acquired 2027 FHFA county workbook is indexed by area and unit count.
Historic HPML appraisal amounts cover 2015 through 2027; unsupported years
require review. The Reg B 30-day no-closing clause is conditional on a waiver.
DL-20 and DL-21 refer to the meeting, not the scheduling date. The archive did
not locate 12 CFR 1003.5 for DL-32. The 2026 county/unit FHFA table and the
February 2027 APOR observations are not in the acquired set. LOS uses a national
baseline and may substitute an unconsummated amount for HPML principal. Its
flood comparison needs proof of original principal and the one-year term. LOS
annual NFIP 2027 values and application of snapshot rules on other dates need
dated evidence. The captured HMDA item and Appendix B tables are native
engineering reference data, not proof of complete filing-guide parity. Complete
the remaining reader, source and condition checks before calling the step done.

The exact gate now executes 18 tests and fails one acceptance assertion. The
2026 county workbook must be acquired and selected before the 2026 area and
unit example can pass. The other 17 tests pass. An operator will stage the
official 2026 workbook and the missing 1003.5 text. Then continue the code
review and rerun the gate. A passing partial gate alone would not establish the
step's full acceptance.

- Failing command: `PYTHONPATH=tests python3 -m unittest -v test_regulatory` (exit 1; `2026 area and unit workbook must be archived`).
- Working revision: `651e42d` plus this checkpoint.
- Observed phase: gate.
- Saved work: regulatory registry, crosswalk, reconciliation and tests.
- Missing permission or path: acquired request `fhfa-county-2026` and its matching registry row; captured 12 CFR 1003.5 is also missing.
- Next verification: stage both official sources, add the 2026 county selection, then rerun the exact gate and continue the unresolved review.
