# RDD Foundation: Shared Regulatory Sources & Lender Policy Baseline

The single, dated library of **pinned federal authorities**, **published reference tables**, and **fictional lender policy decisions** shared by both the Loan Origination System and the Independent Compliance Reviewer for **Demonstration Farm Credit, ACA** (a fictional Farm Credit System direct lender regulated by the Farm Credit Administration).

**Nothing here is legal advice.** This repository supplies versioned local release data and a shared review contract for offline demonstrations. It does not approve a loan, prove that a borrower received a notice, or establish legal compliance.

## Why we are here

When two independent Regulation-Driven Development (RDD) systems—an origination system and an independent compliance reviewer—evaluated the exact same loan facts, they disagreed. They read different dates of annual thresholds, used different domain lists, and mixed institution policy with federal law.

**RDD Foundation eliminates that drift.** It gives both systems one verified baseline while keeping each system's decisions and evidence independent—reinforcing the core RDD thesis: *"Don't say 'Regulations' anymore. Say 'Requirements.'"*

This four-repository suite grew out of two LinkedIn articles and an initial 225-item requirements inventory:

- **Article 1:** [Why I Have Learned to Love "The Regs"](https://www.linkedin.com/pulse/why-i-have-learned-love-regs-jim-lehmer-t6qhc/) — *"Don't say 'Regulations' anymore. Say 'Requirements.'"*
- **Article 2:** [Getting Specs From "The Regs"](https://www.linkedin.com/pulse/getting-specs-from-regs-jim-lehmer-lenjc/) — Deriving 225 initial LOS requirements across 15 business capabilities before kickoff.
- **Origin Gist:** [Initial 225-Item Regulatory Requirements Inventory](https://gist.github.com/dullroar/52eb08c42e9eead4e39e08e4fe37d2dd)

## The four-repository RDD suite

| Repository | Role in the Suite | Start Here If You Want To… |
| --- | --- | --- |
| **[reg-driven-los-poc](https://github.com/dullroar/reg-driven-los-poc)** *(Primary Showcase)* | Working Loan Origination System built from regulatory requirements | See RDD working end-to-end across 11 lending roles, screens, hard-stop controls, and audit trails |
| **[rdd-playbook](https://github.com/dullroar/rdd-playbook)** | The methodology, templates, and lessons learned | Understand the business case, build order, result vocabulary, and how to run RDD on a real program |
| **[rdd-foundation](https://github.com/dullroar/rdd-foundation)** *(You are here)* | Shared library of pinned regulatory texts and lender policy decisions | See how law, official interpretations, and institution policy stay separated and dated |
| **[compliance_poc](https://github.com/dullroar/compliance_poc)** | Independent compliance reviewer across 18 regulatory domains | See how deterministic rules, adversarial audits, and two-audience reports catch silent compliance gaps |

## Three governance rules this foundation enforces

1. **Law, guidance, reference data, and lender policy stay separate.** A policy choice may set a stricter internal target (for example, Decision D11 sets a ten-calendar-day flood notice target for Demonstration Farm Credit, ACA), but policy can never weaken or erase a binding legal duty.
2. **A policy setting is never evidence.** Recording a lender standard does not prove a borrower actually received a notice. Origination and review systems must record the relevant facts and dates; missing evidence remains a hold.
3. **Dates are first-class controls.** Annual tables (such as FHFA conforming loan limits and FFIEC APOR rates) apply only within their verified date windows. Out-of-window dates trigger **Review required** rather than silently carrying stale values forward.

## Where to go next

| If you are… | Read this next |
| --- | --- |
| **Looking to see the working demo first** | [reg-driven-los-poc](https://github.com/dullroar/reg-driven-los-poc) *(Primary Showcase)* |
| **An executive, compliance officer, or examiner** | [Domain and authority directory](./docs/coverage.md), [Fictional lender decisions (D01–D25)](./docs/lender.md), and [Issue inventory](./inventory/issues.csv) *(a route is not a closure)* |
| **A technical lead or release engineer** | [Release guide](./docs/release.md), [Lending value model](./docs/value-model.md), and [Contracts](./contracts/README.md) |

---

# Canonical 18-Domain Authority Directory

The 18 regulatory domains below (plus the separate Cross-Regime Audit) form the authoritative directory shared across the suite. Every link points to primary federal authority and an official dated fallback.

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
