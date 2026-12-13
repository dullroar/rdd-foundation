# Shared lending foundation

The Farm Credit System (FCS) is regulated by the Farm Credit Administration
(FCA). This demonstration suite uses a shared foundation to keep dated
sources and lender choices together. A loan origination system and an
independent reviewer can use the same identified release while retaining
their own decisions and evidence.

The [loan origination PoC](https://github.com/dullroar/reg-driven-los-poc) and
the [compliance review PoC](https://github.com/dullroar/compliance_poc) are
separate demonstrations. This repository supplies local release data and a
review contract. It does not approve a loan or establish legal compliance.

Law, guidance and lender policy have different sources. A policy choice may
set a stricter internal target, but it cannot erase a legal duty. A source or
setting does not prove that a borrower received a notice. The applications
must record the relevant facts and dates. Missing evidence remains a hold.

Start with the [domain and authority directory](./docs/coverage.md) to find
the applicable source and review limits. The [fictional lender decisions](./docs/lender.md)
describe the choices; the [issue inventory](./inventory/issues.csv) keeps the
original issue identities and planned routes. A route is not a closure.

The [release guide](./docs/release.md) explains how to build, verify and roll
back a local bundle. The suite still requires independent consumer
projections, joined evidence and legal review.

For example, the fictional lender's D11 choice sets a ten-calendar-day flood
notice target. The legal notice timing remains a separate duty, and the
target does not prove that a notice was sent or received. The
[coverage guide](./docs/coverage.md) links the source and the chosen setting.

## ELIG

**Borrower Eligibility and Scope of Financing**. Covers who may borrow and which purposes may be financed.
[Primary authority](https://www.ecfr.gov/current/title-12/part-613).
[2025 CFR edition, part 613](https://www.govinfo.gov/content/pkg/CFR-2025-title12-vol7/xhtml/CFR-2025-title12-vol7-part613.html).

## TERR

**Chartered Territory**. Covers territory, notices and concurrence.
[Primary authority](https://www.ecfr.gov/current/title-12/section-614.4070).
[2025 CFR edition, part 614](https://www.govinfo.gov/content/pkg/CFR-2025-title12-vol7/xhtml/CFR-2025-title12-vol7-part614.html).

## LLIM

**Lending and Leasing Limit**. Covers borrower exposure and the applicable limit.
[Primary authority](https://www.ecfr.gov/current/title-12/section-614.4353).
[2025 CFR edition, part 614](https://www.govinfo.gov/content/pkg/CFR-2025-title12-vol7/xhtml/CFR-2025-title12-vol7-part614.html).

## BRR

**Borrower Rights and Effective Interest Rate Disclosures**. Covers borrower notices, review rights and interest-rate disclosure.
[Primary authority](https://www.ecfr.gov/current/title-12/part-617).
[2025 CFR edition, part 617](https://www.govinfo.gov/content/pkg/CFR-2025-title12-vol7/xhtml/CFR-2025-title12-vol7-part617.html).

## CEV

**Collateral Evaluation**. Covers appraisals and evaluations of collateral.
[Primary authority](https://www.ecfr.gov/current/title-12/section-614.4260).
[2025 CFR edition, part 614](https://www.govinfo.gov/content/pkg/CFR-2025-title12-vol7/xhtml/CFR-2025-title12-vol7-part614.html).

## YBS

**Young, Beginning, and Small Farmers and Ranchers**. Covers the program and classification evidence. Guidance and lender adoption remain separate.
[Primary authority](https://www.ecfr.gov/current/title-12/section-614.4165).
[2025 CFR edition, part 614](https://www.govinfo.gov/content/pkg/CFR-2025-title12-vol7/xhtml/CFR-2025-title12-vol7-part614.html).
[Farm Credit Administration YBS guidance](https://www.fca.gov/bank-oversight/guidance-faqs/young-beginning-and-small-farmers-and-ranchers).

## HVCRE

**High Volatility Commercial Real Estate**. Covers classification and capital treatment of applicable exposures.
[Primary authority](https://www.ecfr.gov/current/title-12/section-628.2).
[2025 CFR edition, part 628](https://www.govinfo.gov/content/pkg/CFR-2025-title12-vol7/xhtml/CFR-2025-title12-vol7-part628.html).

## TILA / Reg Z

The Truth in Lending Act (TILA) and [Regulation Z](https://www.ecfr.gov/current/title-12/part-1026)
provide the umbrella for the next three separate domains. Their facts,
clocks and outcomes can differ.

### TRID

**Truth in Lending Act - Real Estate Settlement Procedures Act Integrated Disclosure**. Covers loan estimates and closing disclosures.
[Primary authority](https://www.ecfr.gov/current/title-12/section-1026.19).
[CFPB Regulation Z, section 1026.19](https://www.consumerfinance.gov/rules-policy/regulations/1026/19/).

### ATR/QM

**Ability to Repay and Qualified Mortgages**. Covers repayment analysis and qualified mortgage conditions.
[Primary authority](https://www.ecfr.gov/current/title-12/section-1026.43).
[CFPB Regulation Z, section 1026.43](https://www.consumerfinance.gov/rules-policy/regulations/1026/43/).

### HPML

**Higher-Priced Mortgage Loans**. Covers rate-spread classification and related duties.
[Primary authority](https://www.ecfr.gov/current/title-12/section-1026.35).
[CFPB Regulation Z, section 1026.35](https://www.consumerfinance.gov/rules-policy/regulations/1026/35/).

## ECOA

**Equal Credit Opportunity Act**. Covers credit decisions, notices and other protections.
[Primary authority](https://www.ecfr.gov/current/title-12/part-1002).
[CFPB Regulation B](https://www.consumerfinance.gov/rules-policy/regulations/1002/).
[Regulation B valuation copies, section 1002.14](https://www.consumerfinance.gov/rules-policy/regulations/1002/14/).

## VMI

**Voluntary Monitoring Information**. Covers applicable collection and handling of monitoring information.
[Primary authority](https://www.ecfr.gov/current/title-12/section-1002.13).
[CFPB Regulation B, section 1002.13](https://www.consumerfinance.gov/rules-policy/regulations/1002/13/).

## HMDA

**Home Mortgage Disclosure Act**. Covers reporting scope and register data.
[Primary authority](https://www.ecfr.gov/current/title-12/part-1003).
[CFPB Regulation C](https://www.consumerfinance.gov/rules-policy/regulations/1003/).

## FCRA

**Fair Credit Reporting Act**. Covers relevant credit-report and notice rules.
[Primary authority](https://www.ecfr.gov/current/title-12/part-1022/subpart-H).
[CFPB Regulation V, section 1022.70](https://www.consumerfinance.gov/rules-policy/regulations/1022/70/).
[2024 U.S. Code, FCRA section 615](https://www.govinfo.gov/content/pkg/USCODE-2024-title15/html/USCODE-2024-title15-chap41-subchapIII-sec1681m.htm).

## E-SIGN

**Electronic Signatures in Global and National Commerce Act**. Covers consent and electronic records.
[Primary authority](https://www.govinfo.gov/content/pkg/USCODE-2024-title15/html/USCODE-2024-title15-chap96-subchapI-sec7001.htm).

## RESPA

**Real Estate Settlement Procedures Act**. Covers in-scope origination requirements. Servicing is outside this paired origination scope.
[Primary authority](https://www.ecfr.gov/current/title-12/part-1024).
[CFPB Regulation X](https://www.consumerfinance.gov/rules-policy/regulations/1024/).

## FZD

**Flood Zone Determination and Flood Insurance**. Covers flood determinations, insurance evidence and notices.
[Primary authority](https://www.ecfr.gov/current/title-12/part-614/subpart-S).
[2025 CFR edition, part 614](https://www.govinfo.gov/content/pkg/CFR-2025-title12-vol7/xhtml/CFR-2025-title12-vol7-part614.html).

## MLA

**Military Lending Act**. Covers applicable protections for covered borrowers.
[Primary authority](https://www.ecfr.gov/current/title-32/part-232).
[2025 CFR edition, part 232](https://www.govinfo.gov/content/pkg/CFR-2025-title32-vol2/xhtml/CFR-2025-title32-vol2-part232.html).

## Auditor

**Cross-Regime Audit** compares evidence and outcomes across domains under an
[institution audit policy](https://github.com/dullroar/compliance_poc/blob/2878a0cb6e3abfe352712c4ed22a962b335e15ef/compliance_mcp/auditor/pack/audit-policy.yaml).
It is separate from the regulatory domains and cannot replace their results.

## License

MIT. See [LICENSE](./LICENSE).
