# Coverage and authority directory

The Farm Credit Administration (FCA) regulates the Farm Credit System (FCS).
The directory below gives an entry point for each of the 18 review domains.
CEV and FZD are abbreviations used by this suite. The separate auditor checks
consistency under an institutional policy. It is not a regulation.

To trace a particular setting, find its key and dated row in
[lending.yaml](../config/lending.yaml), then follow the source ID to the
[authority index](../authorities/index.json). The index records the original
source, date and sealed object hash. Check the relevant paragraph and its
scope; a domain link alone does not establish the duty. The
[lender decision register](./lender.md) identifies fictional policy choices.
The [issue ledger](../inventory/issues.csv) preserves original issue IDs and
planned routes. A route does not prove that an issue is resolved.

For example, D11 uses the fictional lender's
`policy.native.flood_notice_lead_days` row: ten calendar days selected by the
consummation date. It is an internal target, not proof that a notice was sent
or received. [12 CFR 614.4955(c)](https://www.ecfr.gov/current/title-12/section-614.4955)
addresses the time for the notice. The archived source ID is
`ecfr-12-cfr-614-4955-2026-10-07`; check its paragraph and facts before
applying it. See D11 in the lender register and the FZD section below. Unknown
facts or a missing source remain review holds. The [release guide](./release.md)
explains how the source and chosen row are preserved in a local bundle.

Current eCFR landing pages returned an access interstitial in the earlier
verification environment. Each section gives an official reader fallback.
GovInfo links specify the 2025 CFR edition or 2024 U.S. Code. The fallback is
an aid to reading and is not a replacement for the pinned source in the
archive. Access can change; an available page does not prove applicability.

`foundation.catalog.DOMAINS` is an ordered navigation index. The policy auditor
is separate. `domains_for_legacy_id` maps a historical LOS grouping to zero or
more domain headings. A grouping is not a duty match and cannot determine an
individual result. E-SIGN is cross-cutting and has no single legacy group.

The native trace inventory retains 387 Compliance rows and 458 LOS rows,
including 240 numbered rows and 218 rule-like tags. The separate deferred
inventory retains 27 reasons. These are counts of source rows, not coverage.
The Compliance trace includes 30 policy auditor requirements. The other 357
are domain requirements. The inventory preserves the pinned matrix fields;
it does not establish that a listed LOS reference is an equivalent duty.

This is not a completed crosswalk. Individual fact and timing locators,
verified duty links, gap ownership and regression cases still need work.
Do not use the index to claim coverage or to compare decisions.

The current eCFR landing pages returned an access interstitial in the
orchestrator's environment. `FALLBACK_AUTHORITIES` supplies separately
checked official reader links. The GovInfo links name their dated edition;
they do not replace the archive's pinned legal source. The primary E-SIGN
link uses the 2024 U.S. Code because the earlier House link returned 404.
`SUPPLEMENTAL_AUTHORITIES` lists valuation copies, FCRA section 615 and YBS
guidance. Live access can change and does not establish legal applicability.

`load_mapping(root)` validates all 845 rows against the retained native
inventory and archive. Fourteen Compliance requirements have pinned LOS
references. Each link is a trace reference, with equivalence unproved. The
mapping preserves both directions, native code and test paths. It links each
Compliance requirement to its specification section and its archive source
IDs. Fact, timing, basis and authority locators point to the same native
section until a narrower locator is assessed; they are not extracted facts.
Issue links are domain-level discovery aids, not assertions that every issue
applies to every row.

`open_mapping_gaps(root)` lists 788 unresolved rows, 27 unsupported LOS
deferred rows and 30 separate policy-auditor rows. Owners are initial domain
or implementation leads. These labels do not prove that an unresolved row
has no peer. The individual assessments need evidenced duty-level results.
The historical 17-row report directory is in `catalog/legacy-reports.json`.

`catalog/los-duty-facets.json` adds source-backed duty facets for the named
HPML, YBS, Regulation B, monitoring, ATR, TRID, E-SIGN, lending-limit and
borrower-rights paths. The AR-07 facets keep ECOA and VMI separate. Related
native requirements are candidates, not proven equivalent obligations.
The LOS specification identifies 94 `AT-` rows as acceptance cases; they
are classified as tests rather than legal duties. The remaining 301 rows
have sourced role dispositions in `catalog/los-source-dispositions.json`.
These include shared facts, actions, controls and unresolved scope. They
retain the actual definition, trace, code and test locators. The 34 native
group memberships are navigation evidence, not duty equivalence. A shared
workflow gate remains cross-cutting even when one group lists it.

Role dispositions do not resolve peer duties. In particular, absence of a
peer link does not establish a one-sided legal obligation. Compare the same
subject, act, source, evidence and time before changing the unresolved state.
The FCA YBS bookletter and HVCRE memorandum are now in the archive as
`ybs-bl-040` and `hvcre-memo`; their presence does not settle applicability.

`catalog/assessed-gaps.json` records a separate one-sided ECOA valuation-copy
gap with the source and its owner. `catalog/assessment-probes.json` retains
the four assessment probes and their expected follow-up. They are historical
observations, not new reruns. The independent native split and withdrawal
probes are reproducible with `catalog/native_probes.py` from the pinned
Compliance checkout with that checkout and its tests on `PYTHONPATH`. The
directory test reruns those probes when `RDD_COMPLIANCE_BASE` is set. Without
that variable it checks only the recorded outputs and catalog IDs. It does
not prove that one shared loan produced those independent results.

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

## Native citation examples

These examples identify one native requirement per domain and the paragraphs
listed in its pinned trace. The linked objects are sealed source snapshots.
They are starting points for review, not findings of applicability or proof
that the two applications implement the same duty. Use the full
[mapping](../catalog/mapping.json) for each requirement and its fact, timing,
basis, source and test locators.

| Domain | Native requirement | Native cited paragraphs | Archived source IDs |
| --- | --- | --- | --- |
| ELIG | ELIG-COVERAGE | 12 CFR 613.3000(b); 12 CFR 613.3005; 12 CFR 619.9060; 12 CFR 619.9020; 12 CFR 619.9140; 12 CFR 614.4050(b)(2) | [ecfr-12-cfr-613-3000-2026-12-07](../authorities/objects/528ae40c1abc4cd266ac605c464009777df3989ec2b70dec15c6b09450696bc5), [ecfr-12-cfr-613-3005-2026-12-07](../authorities/objects/69fd1583bc4dfd7064d1c26bb1c9c349b7f8698a55371ea23e79a596ab956d82), [ecfr-12-cfr-619-9060-2026-12-10](../authorities/objects/b2c776d17f6452e58b68c5dd397303cd591b09f7f19b8920084667a31cad379e), [ecfr-12-cfr-619-9020-2026-12-10](../authorities/objects/f56b30172210b88dc4a55d4dd282562a43878592adb615b13e392c21faaee98d), [ecfr-12-cfr-619-9140-2026-12-10](../authorities/objects/fccd4dae1af859403592ab58ea761807b8173a78262f0f5326b6cf9b6e840fe4), [ecfr-12-cfr-614-4050-2026-12-10](../authorities/objects/519cc3878323176db479491520c49ee191ac2592179c1cbc24f831751ed3e661) |
| TERR | TERR-COVERAGE | 12 CFR 614.4070; 12 CFR 614.4070(a); 12 CFR 616.6200 | [ecfr-12-cfr-614-4070-2026-12-07](../authorities/objects/18de26a52638015223ac8a49bfd613dc4fccc36532f8214a5930195dcae8292e), [ecfr-12-cfr-616-6200-2026-12-10](../authorities/objects/1d3c6bbd6a5d9fdbbaff190cc2ae4ff81521ae9a529f9fcf5aed659c67940680) |
| LLIM | LLIM-COVERAGE | 12 CFR 614.4353; 12 CFR 614.4350(c), making a loan or lease; 12 CFR 614.4350(c), purchased credit; 12 CFR 614.4350(a) | [ecfr-12-cfr-614-4353-2026-12-07](../authorities/objects/2173970b78d9d71848cd91caa12f106113d0de2d89af3012f2668078617ed4b6), [ecfr-12-cfr-614-4350-2026-12-07](../authorities/objects/3f2422a3edc08e6c5b1e5222e504b1a859a95e9b841704499b231329b836fd6d) |
| BRR | BRR-COVERAGE | 12 CFR 617.7000 (Loan); 12 CFR 617.7000 (Qualified lender)(1); 12 CFR 617.7000 (Qualified lender)(2) | [ecfr-12-cfr-617-7000-2026-12-07](../authorities/objects/51339af30a76ad4a4d42438b0052b8f1b96d74a724b6670565a20ac86197f986) |
| CEV | CEV-COVERAGE | 12 CFR 614.4250(a); 12 CFR 614.4245(a) | [ecfr-12-cfr-614-4250-2026-12-07](../authorities/objects/e7794a82330d808542983e432b883027ef244a1a5bb046b54cca6e655d0904e2), [ecfr-12-cfr-614-4245-2026-12-07](../authorities/objects/c677b31837f5511e8642dc393745e5386f32a21b43faaa5c961216e3b9da2c01) |
| YBS | YBS-PERSON-*-PRODUCER | 12 CFR 614.4165(b)(1)(i); 12 CFR 614.4165(d); 12 CFR 613.3000(a)(1); 12 CFR 613.3000(a)(4) | [ecfr-12-cfr-614-4165-2026-12-07](../authorities/objects/53113094b7679091d737c22290abb3fcf84ee5523f11ed6ee5525cd4187a0c28), [ecfr-12-cfr-613-3000-2026-12-10](../authorities/objects/528ae40c1abc4cd266ac605c464009777df3989ec2b70dec15c6b09450696bc5) |
| HVCRE | HVCRE-EFFECTIVE | 12 CFR 628.2, HVCRE exposure paragraph (3); 89 FR 25117, 25128, preamble on a material change | [ecfr-12-cfr-628-2-2026-10-07](../authorities/objects/1c4edaa62bdd73ced66c9ff7abe0cce55e396c6270cd76a0e91fceea7076c156), [fr-89-25117](../authorities/objects/bde7d8dc505b8974b73327eccf92772fd1881073ec2a380fa7b2585f11463d61) |
| TRID | TRID-APPLICATION-WINDOW | Supplement I to 12 CFR part 1026, comment 1(d)(5)-1.i; Supplement I to 12 CFR part 1026, comment 1(d)(5)-2.i | [ecfr-12-cfr-1026-supplement-i-2026-12-10](../authorities/objects/1cb0c0e53e1d2d5b3a77f9b4f9c06e6a864ffbf1829b050e88f612148fa8d748) |
| ATR/QM | ATR-APPLIES-PURPOSE | 12 CFR 1026.3(a)(1); 12 CFR 1026.3(a)(2); 12 CFR 1026.3(a) | [ecfr-12-cfr-1026-3-2026-12-07](../authorities/objects/0f84dc75bf434b13716984b51b2bc879d56d7f940f7db1a024d62f6089bb6c80) |
| HPML | HPML-SCOPE | 12 CFR 1026.35(a)(1) | [ecfr-12-cfr-1026-35-2026-10-07](../authorities/objects/aff13c044dacce6294921ab4c80d1383a3a7471ebde23d55086ce7856e88b0f2) |
| ECOA | ECOA-ADVERSE-ACTION | 12 CFR 1002.9(a)(1)(ii); Supplement I to 12 CFR part 1002, comment 9(a)(1)-3; 12 CFR 1002.2(c)(1)(i); 12 CFR 1002.2(c)(1)(ii); 12 CFR 1002.2(c)(2)(iv); 12 CFR 1002.2(c)(2)(v); 12 CFR 1002.9(a)(1)(iv) | [ecfr-12-cfr-1002-9-2026-10-07](../authorities/objects/34cbda7be6c3f3479a6b020be68b823f7a340fb47cc30be800ce78e96d40a5c0), [ecfr-12-cfr-1002-supplement-i-2026-12-10](../authorities/objects/dab059c075b7cd9bf42780b37e0d84c2ccd39d89b582a24cd0f704c92ebdb00d), [ecfr-12-cfr-1002-2-2026-10-07](../authorities/objects/199ede030254d4e57aadd78d83bad96c93eb5a6cf93025efd7a2806d3165fbbe) |
| VMI | VMI-COVERAGE | 12 CFR 1002.13(a)(1); 12 CFR 1002.13(a)(2), dwelling; 12 CFR 1002.13(a)(2), included units; Supplement I to 12 CFR part 1002, comment 13(a)-1; Supplement I to 12 CFR part 1002, comment 13(a)-3; Supplement I to 12 CFR part 1002, comment 13(a)-5 | [ecfr-12-cfr-1002-13-2026-10-07](../authorities/objects/fea2de33dd19128644db7c22cf168a826e51abfadbad5733b49d641aeb85c80b), [ecfr-12-cfr-1002-supplement-i-2026-12-10](../authorities/objects/dab059c075b7cd9bf42780b37e0d84c2ccd39d89b582a24cd0f704c92ebdb00d) |
| HMDA | HMDA-INSTITUTION | 12 CFR 1003.2(g); 12 CFR 1003.3(a)(1) | [ecfr-12-cfr-1003-2-2026-10-07](../authorities/objects/5a7075ee315c342fb397e5fd849515b8c2a2ec0def83d2d8fb44827b1dd18860), [ecfr-12-cfr-1003-3-2026-10-07](../authorities/objects/4f94854550943cc61d3986c9632f9e9da745d3923d452f8da8af10a7ba6c4e75) |
| FCRA | FCRA-COVERAGE-ADVERSE-ACTION | 15 U.S.C. 1681m(a); 15 U.S.C. 1681a(c); 15 U.S.C. 1681a(k)(1)(A); 15 U.S.C. 1691(d)(6); 12 CFR 1002.2(c)(1)(i) | [usc-15-1681m-2024](../authorities/objects/b487fb94e56d7fd7fa7b8d59f456db913d58273cfb831fffe5f7c22d2c372acd), [usc-15-1681a-2024](../authorities/objects/ea1d9a442a90b736184540cab3aa2e5a637e4767d7a3163f3366eb30ff589ade), [usc-15-1691-2024](../authorities/objects/2e29648cc33586a8ee7c84196f8e20772bc5a9f09e3422d3c42fab5342c13784), [ecfr-12-cfr-1002-2-2026-12-10](../authorities/objects/199ede030254d4e57aadd78d83bad96c93eb5a6cf93025efd7a2806d3165fbbe) |
| E-SIGN | ESIGN-COVERAGE | 15 U.S.C. 7001(c)(1); 15 U.S.C. 7001(c)(5); 15 U.S.C. 7001 note (Effective Date); 15 U.S.C. 7006(1) | [usc-15-7001-2024](../authorities/objects/f66b287d3f8b919a1b60083ec2aa76b593b51c0a4dbd3f1d30fd9d907e9754db), [usc-15-7006](../authorities/objects/b5a001f58747ff2488915834f23034361173173380190bd73d9cc175ed48bd1c) |
| RESPA | RESPA-COVERAGE-SECURITY | 12 CFR 1024.2(b) (Federally related mortgage loan)(1)(i); 12 CFR 1024.2(b) (Federally related mortgage loan)(1)(i)(A); 12 CFR 1024.2(b) (Federally related mortgage loan)(1)(i)(B); 12 CFR 1024.2(b) (Federally related mortgage loan)(2) | [ecfr-12-cfr-1024-2-2026-12-07](../authorities/objects/9c41c1d1f4a22afef7e3ec33486fa1b53eeb09240f07ef6490311feb68469a82) |
| FZD | FZD-APPLICABILITY | 12 CFR 614.4925, designated loan; 12 CFR 614.4925, building; 12 CFR 614.4925, mobile home; 12 CFR 614.4940(a) | [ecfr-12-cfr-614-4925-2026-10-07](../authorities/objects/72c04883e3680c20fa04f378cee977d18a5b9a4aef640e8da3aabc88fa654b7c), [ecfr-12-cfr-614-4940-2026-10-07](../authorities/objects/e8de86a1fdbe0eccc3a505e45b7f2b80c0aaeee4b735fece748070ab42b3d589) |
| MLA | MLA-COVERAGE-PURPOSE | 32 CFR 232.3(f)(1); 32 CFR 232.3(e) | [ecfr-32-cfr-232-3-2026-12-07](../authorities/objects/697f6cf8aad8a4d44c0f84793458a6f24f1c7c11ce06f970f8fc1715f3ce71d5) |
