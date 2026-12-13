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
cells, 26,847 literals, comparisons and fallbacks in LOS AR/deadline and
Compliance domain rule files, and 26 individually traced outside sites. Of
28,275 sites, 533 map to settings, 144 are for policy review, 912 are metadata
and 26,686 remain unresolved. The full census has 146,528 sites. The other
118,253 are partitioned into 4,958 named, owned review cohorts with a path,
site IDs and a next review action. Cohort membership does not assert that a
site is nonregulatory. Other source paths and code outside the selected boundary
remain unreviewed; the gate does not prove they are nonregulatory.
Most selected code sites have only AST context and still need individual duty,
reader, source and unit review. Do not treat this triage as a legal finding.
The gate detects a missing selected site, stale value digest and a source not
named by its mapped setting.

The acquired 2026 and 2027 FHFA county workbooks are indexed by area and unit
count. The legal public holiday statute and 12 CFR 1003.5 are also archived.
Historic HPML appraisal amounts cover 2015 through 2027; unsupported years
require review. The Reg B 30-day no-closing clause is conditional on a waiver.
DL-20 and DL-21 refer to the meeting, not the scheduling date. DL-32 has an
archived source and a recorded March 1 rule; its native function fields need
reader review. February 2027 APOR observations are not in the acquired set. LOS uses a national
baseline and may substitute an unconsummated amount for HPML principal. Its
flood comparison needs proof of original principal and the one-year term. LOS
annual NFIP 2027 values and application of snapshot rules on other dates need
dated evidence. The captured HMDA item and Appendix B tables are native
engineering reference data, not proof of complete filing-guide parity. Complete
the remaining reader, source and condition checks before calling the step done.

The exact gate passed 24 tests on the isolated preparation branch, including
2026 area/unit selection and a policy-extension hook. The 2027-02-01 HPML
spread lookup requires review because its dated rule row and APOR observation
are unsupported. Most code sites still have structural roles rather than a
source-reviewed disposition. The LOS related-borrower receipts branch does not
show the full statutory debt-service dependency. A passing gate does not
establish that every actual regulatory site is reconciled. Continue the native
reader, source, event and unit review; then rerun the exact gate in the driver
worktree with both pins.

The previously identified 39 pack leaves now have individual dispositions.
Seventeen remain unresolved: sixteen native replay start/end boundaries do not
prove continuous legal applicability, and the LLIM commitment transition needs
its own exception and condition evidence. Seven source-reference strings are
metadata; the 2025 national one-unit limit is derived from the archived 2026
release and its announced increase. Native HMDA field limits remain engineering
reference data, and the cash-out purpose requires the refinancing definition.
The 2012-07-01 LLIM 15% effective day is sourced; later historical continuity
is not inferred. The HVCRE risk weight is sourced to 89 FR 25117 on its 2025 effective day;
later legal continuity and the 2026 LOS replay remain review-required. The
small-creditor asset amounts are sourced to comment 35(b)(2)(iii)-1.iii.E;
January 1-6, 2026 and prior-year alternative selection require review.
The committee-decision seed has no identified raw reader; flood exemption needs
original principal and contractual term evidence. The HVCRE native evaluator applies an absolute owner-occupied LTV cap
without the Table A footnote 2 enhancement. The LOS ATR evidence service uses a
false default for a missing securing-dwelling marker; the MLA draft anchors a
30-day check to recorded receipt without proving initiation. Keep these as
scoped review issues; do not alter consumer decisions in this step.

Minimum plan amendment if this work is handed off: add one sequential step
after 05 and before 06, with the same four data, reconciliation and test paths
as touches. Require it to resolve the 17 explicitly bounded pack boundary/transition
questions, then trace source-bearing duties in each named code and
reference cohort to a setting, a documented non-setting safeguard, a policy
owner or a specific unresolved fact/source. Its gate must retain the full
partition and existing source/digest tests and fail on any missing identified
site or unexplained regulatory value. Make 06 depend on that step. Do not
treat generic AST role labels or a passing partial test as legal review.
