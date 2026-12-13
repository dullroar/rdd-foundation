# Decisions of Demonstration Farm Credit, ACA

These are decisions for the fictional lender, under the owner’s delegated authority. Use them for the next paired demo release. Preserve earlier versions and their actual effective dates. Do not rewrite historical loans. Use the demonstration date of 2027-03-03 for **new** policy defaults, with an explicit new-release scenario for earlier applications. Replay the old rules for earlier acts. Reconcile transition effects and stricter legal requirements before a changed control is used. Retain the supported 2024 YBS threshold window. The new entity screen has no retroactive effect.

The names below are logical key families for the single shared `config/lending.yaml`. Reuse existing keys and reference them by ID. Record each atomic choice once with the selector, typed value, authority class, owner, reason, consumer and test. New invented thresholds are synthetic. Adopted practice is institution policy. Neither can change regulatory text or create evidence. The heading numbers are decision IDs for the issue ledger. Record explicit supersession for OI-02. Correct OI-10’s old blanket exclusions for MLA and origination escrow. Keep later servicing outside the demo.

Use each decision in both products where it applies. If only one app owns the act, the other checks its dated evidence or reports the precise limitation. Enforce the configured choice and a changed-value test before closing the policy portion of an issue. Retain a linked record for the remainder. Counsel must confirm legal readings before real use.

## D01 · `credit.prompt_notice`

Keep OI-03a’s 15-calendar-day internal decision target after completeness and 30-day outer operating control. Dispatch written decisions and committee results on the decision day. Escalate next-day dispatch for explanation. Apply any earlier or different legal clock independently.

The institution controls dispatch. Part 617 promptness needs separate judgment. A decision on day 5 with dispatch on day 6 misses this target even if a Reg B clock is open.

Basis and review references include P-7 and OI-03a, BRR prompt-notice issue.

## D02 · `rights.rate_review`

Keep P-4 differential rates. Give each borrower the written rate-review notice by closing, including TILA loans as a lender courtesy. Respect applicable recipient and privacy rules. Send any required formal disclosure to the legally appropriate recipient. Track the broader practice independently.

This preserves an existing protection. A missed courtesy alone is a policy exception. If TILA scope is unclear, preserve the hold pending review.

Basis and review references include 12 CFR 617.7100 and 617.7200, P-4, audit-brr-transfer-boundaries.

## D03 · `credit.reduced_approval`

Keep separate request and decision amounts. Issue the combined counteroffer, applicable adverse-action reasons and review rights at the decision. Use the written path for all business sizes, with specific lawful reasons and separate tracking of acceptance and expiry. For a combined notice, preserve the independent counteroffer clock and verify the actual content and delivery before suppressing a follow-up.

OI-12 already combines the forms. A documented $425k request reduced to $400k is explainable. Two inconsistent final principals for one version remain a finding.

Basis and review references include OI-03c, OI-12, 12 CFR 1002.9.

## D04 · `electronic.withdrawal`

Stop new electronic-only delivery upon receipt of withdrawal. Cancel queued sends within scope and switch to paper until fresh valid consent. Record receipt and effect separately for each person and document class. Treat uncertain time order as review. Require a recorded affirmative consent before the first covered electronic act. Same-day events need an auditable order.

Immediate suppression is feasible locally and avoids guessing a statutory grace period. A queued send one minute later fails policy. No retroactive invalidation of previous delivery.

Basis and review references include 15 USC 7001(c)(4), ESIGN withdrawal and policy-file entries.

## D05 · `territory.clearance`

Use the dated P-2 county list. Require evidence of written notice or affirmative written concurrence from each applicable institution before making the loan. Compliance verifies the list, search basis, identity and event order. Silence never counts. A documented no-peer search needs independent sign-off. For this internal screen include peers serving the same borrower class and credit purpose even when their term or collateral differs. Require a dated policy reference for each involved bank or association. Resolve uncertainty by review.

The charter does not supply a complete peer roster. A same-day date without evidence of sequence cannot clear the lender hold. The notice deadline is our operating rule.

Basis and review references include 12 CFR 614.4070, P-2, audit-terr-scope-and-timing.

## D06 · `ybs.measurement`

Retain P-5 from 2024 for the supported demo. Use actual origination, age through 35, farming experience through 10 years and combined normal annual gross cash farm income strictly under $350,000. Count unique primary-obligor income sources once. Use a signed normal-year assessment based on completed-year records available then. Require a documented projection and independent approval for new or abnormal operations. A date range crossing the experience boundary requires review.

A later statement cannot silently reclassify a booked loan. Test the 36th birthday, ten-year anniversary and one day later, $349,999.99 and $350,000. Hold historical gaps outside the supported window.

Basis and review references include P-5, FCA BL-040 and YBS FAQ, AR-14.

## D07 · `ybs.entity`

For the demo flag closely held when at most five natural persons control more than half the votes in aggregate. A qualifying material owner must be an active producer with at least 10% documented beneficial ownership. Apply the adopted one-material-owner method to Young and Beginning and entity income for a sole entity obligor. Require a complete owner inventory. Trusts, successors, ambiguous control, overlap or mixed structures require documented specialist review.

These are fictional governance thresholds to make review reproducible. They determine demo routing only. Test 9.99% vs 10%, exactly half the votes and missing owners. Do not use this test to deny credit or determine eligibility under Part 613.

Basis and review references include YBS FAQ question 4 and entity_policy.yaml.

## D08 · `valuation.revision`

Only the assigned independent evaluator may issue a successor with reason, dated evidence, document and prior version. Retain originals. Changed value, calculation or method is material and reopens affected underwriting and delivery reviews. Require independent classification of a clerical revision before any narrow timing treatment. Require an effective date of value and separation from origination, approval and financial interest on every evaluation. For new secured real estate work require at least the prescribed evaluation. Escalate to a qualified independent USPAP appraisal for material market disruption, unusual property without reliable local comparisons or a documented material collateral dispute. Do not offer a minimum-information program. Preserve any stricter legal trigger. Record board adoption and any required bank approvals separately as unverified unless proved.

This makes a real revision possible in the demo. A one-cent estimate change cannot pass as clerical. A waiver for one duty cannot satisfy another.

Basis and review references include AR-13, DL-14a, §1002.14, a16-valuation-revision-authoring.

## D09 · `mortgage.escrow`

Supersede the blanket OI-02 Y assumption for the paired demo. Do not claim a small-creditor HPML escrow exemption by default. Require dated, independently reviewed support for an explicitly selected exception. Keep the small-creditor QM determination separate. Retain valid historic fixtures as explicit scenarios.

A lender can decline to rely on an unproved exception. Test an inherited Y without documentation, valid documented exemption and changed year. Preserve unrelated exclusions.

Basis and review references include 12 CFR 1026.35(b), OI-02.

## D10 · `mortgage.pricing`

Require documented comparable APOR product and table date, property units and applicable area limit above the national baseline. Use only verified annual sources. Date the limit at rate set and confirm principal at consummation. No arbitrary supplied number can override verified reference data.

The $900k probe can change the duty. Test missing source, stale price, high-cost area and a value below baseline. Unknown data keeps the result unresolved.

Basis and review references include AR-05 and HPML-SPREAD.

## D11 · `flood.notice`

Keep OI-03b at ten calendar days before completion with documented shorter-period review. Notify an outside servicer as soon as practicable, internally the same day as the borrower notice if known, otherwise immediately on identification. Compare actual other similar servicer notices. Use the applicable model form with transaction-specific content review. For self-servicing, record who services the loan and assess the outside-servicer rule separately. Never invent a second transmission.

The lead time is a service target. Nine days triggers review. An earlier similar notice or missing recipient evidence cannot be dismissed by meeting the target.

Basis and review references include 12 CFR 614.4955, OI-03b.

## D12 · `flood.proof`

Order a fresh determination for each supported origination instead of relying on an unverified old form. Require separate documented coverage allocations for buildings and pledged contents. Route disputed private or mutual-aid acceptance to a qualified reviewer. Preserve any mandatory acceptance rights.

A fresh record is inexpensive in the simulator. A missing contents schedule cannot prove that no contents are pledged. A missing review cannot justify refusing a qualifying private policy.

Basis and review references include AR-16, a03-prior-flood-proof, audit-fzd-transfer-boundaries.

## D13 · `hmda.reporting`

Use a fictional closed-end reporter only for the supported year and entity with no voluntary low-volume reporting and no partial exemption claimed. The daily job creates one institution-year event on first run after year end, effective at year end. A compliance specialist reconciles each quarter and the annual draft. Preserve unknown real reporter eligibility and the synthetic identifier warning.

Avoids accidental claims of relief. Test catch-up, duplicate job, a nonreporting year, both weekend shifts and no application selected. The report stays a draft.

Basis and review references include OI-01, P-12, 12 CFR 1003.3–5, DL-32.

## D14 · `hmda.originator`

Use the identified person with primary responsibility at the action date. A compliance specialist independently approves correction of a documented assignment with source, reason and superseded record. Recompute an open register only. For a locked register retain a linked amendment proposal.

Current assignment is insufficient proof. Two competing claims stay unresolved. A correction must not rewrite the locked original or invent a registry number.

Basis and review references include 12 CFR 1003.4(a)(34), b03-originator-evidence-correction.

## D15 · `eligibility.purpose`

For the internal Part 613 screen require more than half of allocated proceeds in the request AND more than half of documented aggregate credit in scope to be agricultural before recommending the primarily agricultural path. Record amounts, denominator, date and independent judgment. Refer borderline or missing evidence. Do not reuse this screen as Reg Z or HMDA coverage. Require a second credit approval and a stressed cash-flow worksheet for less than full-time operations. For other needs require separate verification of the repayment source and a documented cap at the lesser of verified need and demonstrated repayment capacity. Preserve applicable limits and eligibility restrictions.

A conservative review screen makes both interpretations visible. Exactly 50% or conflicting measures require specialist review, never an automatic statutory denial.

Basis and review references include 12 CFR 613.3005, ELIG-TOTAL-AGRICULTURAL.

## D16 · `exposure.reconciliation`

Use the $200m February 2027 month-end base only within its applicable window. Keep the P-9 10% warning separate from the applicable 15% limit. Require a dated synthetic portfolio extract with unique obligation and guarantor IDs, exclusions, prior inclusion and an independent total. Other months need their own basis. For the demo, accept only a signed finance reconciliation of capital and adjustments, with its own as-of date. Do not rely on the abundance-of-caution exclusion without a separately approved documented analysis and verified underwriting standards. Keep the §614.4150 source issue open until pinned and tested.

At $20m no over-limit warning fires. At $20,000,000.01 show the internal warning. At $30m distinguish equality from one cent over. An empty search or duplicated guarantee cannot establish available capacity.

Basis and review references include P-3, P-9, AR-15, LLIM.

## D17 · `underwriting.atr`

Use general ATR with documented small-creditor portfolio QM only when supported. No prepayment penalties in new suite examples. Compare totals at the existing 0.05 percentage point DTI and $0.50 residual tolerances for reconciliation only. Reconcile every synthetic tradeline to inclusion, payoff, supported exclusion or review. Refuse a subject dwelling as repayment evidence. Set no universal hard DTI maximum or residual-income minimum for the general path. Require a signed ability finding supported by verified cash flow and obligations. Escalate nonpositive residual or conflicting measures for a second review. A positive residual is insufficient on its own.

A neat worksheet may omit a debt. Test just inside and outside tolerances and an unmatched tradeline. An unsupported QM designation never implies a safe harbor.

Basis and review references include OI-08, ATR thresholds, AR-22.

## D18 · `notices.score_route`

Keep the supported residential score route only on documented qualification and delivery per consumer. Use ordinary applicable risk-based pricing notices for other supported transactions. No assumed cutoff proxy or prescreen exception. Record credit-report use separately from score use.

A score in the file does not prove reliance or delivery. Test one of two consumers missing a notice.

Basis and review references include AR-17/18 and s09-fcra-transfer-boundaries.

## D19 · `timing.calendar`

Keep OI-04 Monday through Friday excluding observed holidays and dated closures for applicable creditor-open days. Maintain the separate precise and calendar-day rules. Retain actual event time and original terms for each revision. Do not restart a tolerance or receipt clock from a rounded aggregate alone.

July 3, 2026 is an observed closure and can still count for the precise test. Preserve original dates and require evidence of a permitted reset.

Basis and review references include OI-04, CAL-1 through CAL-3, t08-credit-revision-row.

## D20 · `suite.comparison`

Match request, subject, semantic measure, evidence version and event before comparing. Report changed stage separately. Keep a missed protective hold, policy-only finding, unknown legal coverage and not-run status distinct. Do not convert an unresolved legal question to a pass. Retain P-16 as a legacy operational mark. For YBS describe a completed classification as classified, and a negative result as outside all three categories. Explain that neither label decides credit eligibility or board-level compliance. Preserve native machine codes.

Two receipt dates can both be true. An inconsistent spread from the same pricing version remains an auditor finding. No extra auditor vote in coverage totals.

Basis and review references include P-16, S-1 through S-4, AUD-AMOUNT and AUD-DATES.

## D21 · `records.retention`

Adopt OI-14 by record class including seven years after final committee disposition, and preserve longer applicable minima, holds and loan-life triggers. No automatic purge in the POC. Escalate missing trigger or unsupported period.

A disposition date and payoff date are different. A scheduled review cannot imply permission to destroy evidence.

Basis and review references include OI-14, ATR retention issue.

## D22 · `pricing.stock`

Allocate shared stock and charges by principal. Use direct allocation for loan-specific costs. Record existing stock and new purchases separately. Require an exact reconciliation of cents before issue. Escalate missing prior holdings.

Retain OI-06 and P-1. No new stock purchase does not prove there are no existing holdings or risk disclosures.

Basis and review references include P-1, OI-06, BRR-EIR-STOCK-RISK.

## D23 · `audit.monitoring`

Require documented written inquiry context, channel, applicant presence, refusal and source per applicant when applicable. Restrict access to the existing authorized route. No monitoring values in either suite narrative. Escalate uncertain permitted inquiries. Keep any monitoring response voluntary. Do not request marital status for individual unsecured credit on the strength of a presumed community-property exception. Require a documented lawful basis and restrict any permitted inquiry to married, unmarried or separated. Route disputed scope for review without inserting an answer.

A stored answer or refusal alone cannot establish a lawful request. Test video, absent co-applicant and mixed responses.

Basis and review references include MI-1/2, VMI, ECOA and HMDA Appendix B.

## D24 · `military.status`

Use a documented, timely permitted source and exact covered-person scope for any safe-harbor claim. Do not rely on our own method for the demo. Retain the simulator label. Unclear ancillary credit or stale evidence goes to specialist review.

This avoids inferring a safe harbor from a fictional indicator. Preserve tests for a documented positive and negative result, unknown status and the 36% boundary.

Basis and review references include AR-21 and MLA-STATUS-SAFE-HARBOR.

## D25 · `capital.hvcre`

Retain Compliance’s 2026-01-01 implementation date as our guidance-based adoption for the demonstration. Preserve the 2025-01-01 exclusion boundary from the rule independently. Show the effect of both tests on a 2025 loan. Require review when the selected record depends on a disputed date or lacks the applicable LTV table.

The FCA FAQ describes the extension. Test the days before, on and after both dates. Preserve uncertainty over exact-day applicability and material changes until the sources support the reading. Acquire the cited memorandum before marking it verified.

Basis and review references include 12 CFR 628.2, FCA HVCRE FAQ, 2024-10-16 memorandum and HVCRE-IMPLEMENTATION.
