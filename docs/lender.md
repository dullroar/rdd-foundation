# Demonstration lender decisions

This register is derived from the lending registry and frozen issue assignments.
A policy value is not evidence that an event happened. Native implementation and legal review remain open.

## D01

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| decision_target_days | `lender.d01.decision_target_days` | "15" | policy (D01) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Prompt dispatch is an operating target; legal clocks remain independent. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| outer_control_days | `lender.d01.outer_control_days` | "30" | policy (D01) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Prompt dispatch is an operating target; legal clocks remain independent. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| decision_day_dispatch | `lender.d01.decision_day_dispatch` | "same decision day" | policy (D01) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Prompt dispatch is an operating target; legal clocks remain independent. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| next_day_escalation | `lender.d01.next_day_escalation` | "next day" | policy (D01) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Prompt dispatch is an operating target; legal clocks remain independent. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| BRR-006 | Decision | `lender.d01.decision_target_days` | BRR-DECISION-NOTICE period for prompt notice |
| ECOA-015 | Decision | `lender.d01.decision_target_days` | ECOA-NOTICE-CONTENT notice not due yet |

## D02

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| differential_rates | `policy.native.offers_differential_rates` | "true" | policy (P-4) | effective_date | fictional_lender | 2026-01-01 to ongoing | none recorded | los | Recorded native demonstration setting; it is not evidence that a historical event occurred. | Native baseline; review its applicable scope. |
| each_borrower_courtesy | `lender.d02.each_borrower_courtesy` | "each borrower by closing including TILA courtesy" | policy (D02) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Each borrower receives a written courtesy; the formal duty has its own scope. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| formal_notice_separate | `lender.d02.formal_notice_separate` | "separate legal recipient and formal disclosure" | policy (D02) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Each borrower receives a written courtesy; the formal duty has its own scope. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| unknown_scope_hold | `lender.d02.unknown_scope_hold` | "review when TILA scope unknown" | policy (D02) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Each borrower receives a written courtesy; the formal duty has its own scope. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| BRR-002 | Decision | `lender.d02.each_borrower_courtesy` | BRR-RATE-REVIEW-NOTICE and the Truth in Lending Act |
| BRR-003 | Decision | `lender.d02.each_borrower_courtesy` | BRR-RATE-REVIEW-NOTICE and the written form |
| BRR-004 | Decision | `lender.d02.each_borrower_courtesy` | BRR-RATE-REVIEW-NOTICE for a loan with more than one borrower |
| BRR-017 | Authority | `lender.d02.formal_notice_separate` | BRR-DECISION-RECIPIENT and the designated applicant |
| LOS-008 | Decision | `lender.d02.each_borrower_courtesy` | audit-brr-transfer-boundaries |

## D03

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| separate_amounts | `lender.d03.separate_amounts` | "requested and approved separately" | policy (D03) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A reduced approval keeps the requested amount, reasons and counteroffer clock distinct. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| combined_notice | `lender.d03.combined_notice` | "counteroffer reasons and review rights at decision" | policy (D03) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A reduced approval keeps the requested amount, reasons and counteroffer clock distinct. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| written_all_business_sizes | `lender.d03.written_all_business_sizes` | "written for all business sizes" | policy (D03) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A reduced approval keeps the requested amount, reasons and counteroffer clock distinct. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| independent_counteroffer_clock | `lender.d03.independent_counteroffer_clock` | "track acceptance expiry content and delivery independently" | policy (D03) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A reduced approval keeps the requested amount, reasons and counteroffer clock distinct. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| ECOA-001 | Decision | `lender.d03.written_all_business_sizes` | ECOA-NOTICE-CONTENT small business exceptions |
| ECOA-014 | Decision | `lender.d03.independent_counteroffer_clock` | ECOA-NOTICE-TIMING counteroffer notice not sent |
| ECOA-016 | Decision | `lender.d03.independent_counteroffer_clock` | ECOA-NOTICE-TIMING-COUNTEROFFER 90 days are the last day of the creditor |
| ECOA-019 | Decision | `lender.d03.combined_notice` | ECOA-NOTICE-CONTENT right to reasons disclosure |
| LOS-038 | Build | `lender.d03.independent_counteroffer_clock` | s06-ecoa-transfer-boundaries |

## D04

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| withdrawal_suppression | `lender.d04.withdrawal_suppression` | "immediate on receipt" | policy (D04) | receipt_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A received withdrawal stops future scoped electronic-only delivery. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| cancel_queued_sends | `lender.d04.cancel_queued_sends` | "cancel each scoped queued electronic send" | policy (D04) | receipt_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A received withdrawal stops future scoped electronic-only delivery. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| paper_route | `lender.d04.paper_route` | "paper until fresh consent" | policy (D04) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A received withdrawal stops future scoped electronic-only delivery. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| fresh_person_class_consent | `lender.d04.fresh_person_class_consent` | "affirmative consent per person and document class" | policy (D04) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A received withdrawal stops future scoped electronic-only delivery. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| uncertain_order_review | `lender.d04.uncertain_order_review` | "review uncertain event order" | policy (D04) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A received withdrawal stops future scoped electronic-only delivery. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| affirmative_before_first_act | `lender.d04.affirmative_before_first_act` | "Require recorded affirmative consent before the first covered electronic act." | policy (D04) | receipt_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A received withdrawal stops future scoped electronic-only delivery. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| separate_receipt_effect | `lender.d04.separate_receipt_effect` | "Record withdrawal receipt and effect separately for each person and document class." | policy (D04) | receipt_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A received withdrawal stops future scoped electronic-only delivery. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| AUDITOR-011 | Decision | `lender.d04.withdrawal_suppression` | Electronic delivery and the E-Sign consent (question 11) |
| AUDITOR-015 | Build | `lender.d04.withdrawal_suppression` | Withdrawal not recorded in AUD-ESIGN-TRID |
| ESIGN-003 | Decision | `lender.d04.withdrawal_suppression` | ESIGN-CONSENT-NOT-WITHDRAWN: no value for the reasonable period |
| ESIGN-004 | Decision | `lender.d04.withdrawal_suppression` | No institution policy file |
| ESIGN-009 | Decision | `lender.d04.fresh_person_class_consent` | ESIGN-CONSENT-AFFIRMATIVE: an event on the day of the first electronic record |
| HPML-007 | Build | `lender.d04.fresh_person_class_consent` | HPML-APPRAISAL-COPY electronic copy |
| TRID-020 | Decision | `lender.d04.fresh_person_class_consent` | TRID electronic delivery without E-Sign consent |
| LOS-012 | Build | `lender.d04.withdrawal_suppression` | audit-esign-delivery-evidence |

## D05

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dated_charter | `lender.d05.dated_charter` | "require dated charter evidence" | policy (D05) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Dated territory, peer search and each written response need separate evidence. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| peer_search_scope | `lender.d05.peer_search_scope` | "Same borrower class and credit purpose, including different terms or collateral." | policy (D05) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Dated territory, peer search and each written response need separate evidence. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| each_peer_notice_concurrence | `lender.d05.each_peer_notice_concurrence` | "written notice or affirmative concurrence from each applicable institution before loan" | policy (D05) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Dated territory, peer search and each written response need separate evidence. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| no_peer_signoff | `lender.d05.no_peer_signoff` | "independent signoff for no-peer search" | policy (D05) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Dated territory, peer search and each written response need separate evidence. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| silence_is_not_concurrence | `lender.d05.silence_is_not_concurrence` | "true" | policy (D05) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Dated territory, peer search and each written response need separate evidence. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| policy_authorization | `lender.d05.policy_authorization` | "Require applicable board policy and each legally required authorization." | policy (D05) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | D05 retains each territorial authorization and required evidence. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| compliance_search_review | `lender.d05.compliance_search_review` | "Compliance verifies the list search basis institution identity and event order; uncertain scope is reviewed." | policy (D05) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Dated territory, peer search and each written response need separate evidence. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| TERR-003 | Decision | `lender.d05.each_peer_notice_concurrence` | Time of notice and concurrence |
| TERR-004 | Decision | `lender.d05.each_peer_notice_concurrence` | Form of notice and concurrence |
| TERR-008 | Decision | `lender.d05.each_peer_notice_concurrence` | Notice and concurrence of all institutions in paragraph (b) |
| TERR-010 | Decision | `lender.d05.peer_search_scope` | Meaning of similar credit |
| TERR-012 | Decision | `lender.d05.policy_authorization` | Whose policies must authorize the loan |
| TERR-014 | Decision | `lender.d05.dated_charter` | Territory of the chartered institution |
| LOS-017 | Decision | `lender.d05.each_peer_notice_concurrence` | audit-terr-scope-and-timing |

## D06

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| young_age | `policy.native.ybs_young_max_age` | "35" | adoption (P-5) | origination_date | fictional_lender | 2024-01-01 to ongoing | none recorded | los, compliance | Recorded native demonstration setting; it is not evidence that a historical event occurred. | Native baseline; review its applicable scope. |
| beginning_years | `policy.native.ybs_beginning_max_years` | "10" | adoption (P-5) | origination_date | fictional_lender | 2024-01-01 to ongoing | none recorded | los, compliance | Recorded native demonstration setting; it is not evidence that a historical event occurred. | Native baseline; review its applicable scope. |
| small_income | `policy.native.ybs_small_max_income` | "350000.00" | adoption (P-5) | origination_date | fictional_lender | 2024-01-01 to ongoing | none recorded | los, compliance | Recorded native demonstration setting; it is not evidence that a historical event occurred. | Native baseline; review its applicable scope. |
| unique_normal_income | `lender.d06.unique_normal_income` | "deduplicate normal annual gross cash farm income" | policy (D06) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Measure adopted YBS guidance at origination using documented normal-year income. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| exception_review | `lender.d06.exception_review` | "review exceptional year and missing evidence" | policy (D06) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Measure adopted YBS guidance at origination using documented normal-year income. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| origination_measurement | `lender.d06.origination_measurement` | "Use the actual origination date and retain booked classification." | policy (D06) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Measure adopted YBS guidance at origination using documented normal-year income. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| normal_year_assessment | `lender.d06.normal_year_assessment` | "Require signed normal-year assessment using completed-year records available at origination." | policy (D06) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Measure adopted YBS guidance at origination using documented normal-year income. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| new_operation_projection | `lender.d06.new_operation_projection` | "Require a documented projection and independent approval for new or abnormal operations." | policy (D06) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Measure adopted YBS guidance at origination using documented normal-year income. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| experience_range_review | `lender.d06.experience_range_review` | "Review an experience date range that crosses the eligibility boundary." | policy (D06) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Measure adopted YBS guidance at origination using documented normal-year income. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| YBS-006 | Decision | `lender.d06.unique_normal_income` | YBS different results for requested subjects |
| YBS-007 | Proof | `policy.native.ybs_young_max_age` | YBS-PERSON-YOUNG limit and operator |
| YBS-008 | Proof | `policy.native.ybs_small_max_income` | YBS-PERSON-SMALL limit, operator and measure |
| YBS-009 | Decision | `lender.d06.unique_normal_income` | YBS measurement date |
| YBS-010 | Decision | `lender.d06.unique_normal_income` | YBS definitions of young, beginning and small |
| YBS-014 | Build | `lender.d06.unique_normal_income` | YBS covered credit and territory |
| LOS-004 | Authority | `lender.d06.unique_normal_income` | a02-ybs-classification |
| LOS-019 | Decision | `lender.d06.unique_normal_income` | audit-ybs-classification-evidence |

## D07

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| natural_person_limit | `lender.d07.natural_person_limit` | "5" | synthetic (D07) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | The synthetic entity screen routes a case and does not decide legal eligibility. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| control_votes | `lender.d07.control_votes` | "50" | synthetic (D07) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | The synthetic entity screen routes a case and does not decide legal eligibility. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| material_owner | `lender.d07.material_owner` | "10" | synthetic (D07) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | The synthetic entity screen routes a case and does not decide legal eligibility. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| active_producer | `lender.d07.active_producer` | "The qualifying material owner is an active producer." | synthetic (D07) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | D07 is a synthetic routing screen and does not decide legal eligibility. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| one_owner_method | `lender.d07.one_owner_method` | "one material owner for Young and Beginning" | synthetic (D07) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | The synthetic entity screen routes a case and does not decide legal eligibility. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| entity_income | `lender.d07.entity_income` | "sole entity income" | synthetic (D07) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | The synthetic entity screen routes a case and does not decide legal eligibility. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| complete_owners | `lender.d07.complete_owners` | "complete inventory and beneficial ownership evidence" | synthetic (D07) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | The synthetic entity screen routes a case and does not decide legal eligibility. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| complex_structure_review | `lender.d07.complex_structure_review` | "Refer trusts successors ambiguous control overlap and mixed structures for specialist review." | synthetic (D07) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | The synthetic entity screen routes a case and does not decide legal eligibility. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| no_credit_denial | `lender.d07.no_credit_denial` | "This routing screen does not deny credit or decide Part 613 eligibility." | synthetic (D07) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | The synthetic entity screen routes a case and does not decide legal eligibility. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| YBS-003 | Decision | `lender.d07.one_owner_method` | YBS entity attribution rule (FAQ question 4) |
| YBS-004 | Decision | `lender.d07.complete_owners` | YBS entity kind not recorded |
| YBS-005 | Decision | `lender.d07.one_owner_method` | YBS entity mixed outcomes |

## D08

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| assigned_independent_evaluator | `lender.d08.assigned_independent_evaluator` | "assigned independent evaluator only" | policy (D08) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | An independent successor preserves the valuation history and reopens affected reviews. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| successor_lineage | `lender.d08.successor_lineage` | "retain original reason evidence document effective date and prior version" | policy (D08) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | An independent successor preserves the valuation history and reopens affected reviews. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| material_review | `lender.d08.material_review` | "Value calculation or method change reopens affected underwriting and delivery reviews." | policy (D08) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | An independent successor preserves the valuation history and reopens affected reviews. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| independent_clerical_review | `lender.d08.independent_clerical_review` | "independent classification before narrow clerical timing" | policy (D08) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | An independent successor preserves the valuation history and reopens affected reviews. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| valuation_date_independence | `lender.d08.valuation_date_independence` | "Every evaluation has an effective value date and independence from origination approval and financial interest." | policy (D08) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | An independent successor preserves the valuation history and reopens affected reviews. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| secured_real_estate_evaluation | `lender.d08.secured_real_estate_evaluation` | "Require at least the prescribed evaluation for new secured real estate." | policy (D08) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | An independent successor preserves the valuation history and reopens affected reviews. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| stricter_legal_trigger | `lender.d08.stricter_legal_trigger` | "Preserve any stricter legal trigger." | policy (D08) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | An independent successor preserves the valuation history and reopens affected reviews. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| board_bank_approvals | `lender.d08.board_bank_approvals` | "Board adoption and required bank approvals remain unverified unless proved." | policy (D08) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | An independent successor preserves the valuation history and reopens affected reviews. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| escalate_appraisal | `lender.d08.escalate_appraisal` | "Qualified independent USPAP appraisal for material market disruption, unusual property without reliable local comparisons, or a documented material collateral dispute." | policy (D08) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | An independent successor preserves the valuation history and reopens affected reviews. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| minimum_information_program | `lender.d08.minimum_information_program` | "not offered" | policy (D08) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | An independent successor preserves the valuation history and reopens affected reviews. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| CEV-001 | Decision | `lender.d08.assigned_independent_evaluator` | Institution policies and standards |
| CEV-009 | Decision | `lender.d08.assigned_independent_evaluator` | CEV-APPRAISER-INDEPENDENCE and the credit decision role |
| CEV-014 | Decision | `lender.d08.successor_lineage` | Date of value of an evaluation report |
| ECOA-026 | Build | `lender.d08.successor_lineage` | ECOA scope of other sections of part 1002 |
| HPML-010 | Build | `lender.d08.successor_lineage` | HPML-APPRAISAL-COPY date of a copy |
| HPML-011 | Build | `lender.d08.successor_lineage` | HPML-APPRAISAL-SECOND reasonable diligence of the prior sale facts |
| LOS-007 | Build | `lender.d08.successor_lineage` | a16-valuation-revision-authoring |
| LOS-009 | Build | `lender.d08.assigned_independent_evaluator` | audit-cev-transfer-boundaries |

## D09

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| default_exemption | `lender.d09.default_exemption` | "no default claim" | policy (D09) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | An exception needs independent support; a historical assumption is not proof. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| independent_exception_support | `lender.d09.independent_exception_support` | "dated independently reviewed evidence for selected exception" | policy (D09) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | An exception needs independent support; a historical assumption is not proof. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| qm_separate | `lender.d09.qm_separate` | "separate QM determination" | policy (D09) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | An exception needs independent support; a historical assumption is not proof. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| historic_replay | `lender.d09.historic_replay` | "retain valid dated historical scenarios" | policy (D09) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | An exception needs independent support; a historical assumption is not proof. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| HPML-003 | Decision | `lender.d09.independent_exception_support` | HPML-ESCROW exemption conditions |
| HPML-004 | Decision | `lender.d09.independent_exception_support` | HPML-ESCROW insured depository exemption |

## D10

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| apor_product_date | `lender.d10.apor_product_date` | "document comparable product and table date" | policy (D10) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A comparable rate and verified area limit need their own event dates. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| property_area_units | `lender.d10.property_area_units` | "verified applicable area and unit count" | policy (D10) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A comparable rate and verified area limit need their own event dates. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| rate_set_limit | `lender.d10.rate_set_limit` | "limit at rate set" | policy (D10) | rate_set_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A comparable rate and verified area limit need their own event dates. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| consummation_principal | `lender.d10.consummation_principal` | "principal at consummation" | policy (D10) | consummation_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A comparable rate and verified area limit need their own event dates. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| verified_sources | `lender.d10.verified_sources` | "verified annual source and no arbitrary override" | policy (D10) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A comparable rate and verified area limit need their own event dates. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| HPML-001 | Decision | `lender.d10.apor_product_date` | HPML-SPREAD comparable transaction |
| HPML-002 | Decision | `lender.d10.verified_sources` | HPML-SPREAD baseline method |
| HPML-015 | Proof | `lender.d10.verified_sources` | HPML-SPREAD supplied limit below the baseline |
| LOS-043 | Build | `lender.d10.verified_sources` | s12-hpml-transfer-boundaries |

## D11

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| notice_lead_days | `policy.native.flood_notice_lead_days` | "10" | policy (OI-03b) | consummation_date | fictional_lender | 2026-01-01 to ongoing | none recorded | los | Recorded native demonstration setting; it is not evidence that a historical event occurred. | Native baseline; review its applicable scope. |
| shorter_review | `lender.d11.shorter_review` | "document review for shorter period" | policy (D11) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | The ten-day target and servicer notice supplement the legal timing test. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| outside_servicer_notice | `lender.d11.outside_servicer_notice` | "same day as borrower notice if known otherwise immediately on identification" | policy (D11) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | The ten-day target and servicer notice supplement the legal timing test. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| other_notice_comparison | `lender.d11.other_notice_comparison` | "compare other similar notices" | policy (D11) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | The ten-day target and servicer notice supplement the legal timing test. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| model_content_review | `lender.d11.model_content_review` | "applicable model and transaction-specific content; distinguish self servicing" | policy (D11) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | The ten-day target and servicer notice supplement the legal timing test. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| FZD-008 | Decision | `lender.d11.outside_servicer_notice` | FZD-NOTICE time of the servicer notice |
| FZD-012 | Build | `lender.d11.model_content_review` | FZD-NOTICE content facts of a notice that a seller or lessor wrote |
| FZD-015 | Decision | `lender.d11.outside_servicer_notice` | FZD-NOTICE institution is its own servicer |

## D12

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fresh_determination | `lender.d12.fresh_determination` | "fresh per supported origination" | policy (D12) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Fresh determinations and property-level allocations support flood coverage review. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| building_contents_allocations | `lender.d12.building_contents_allocations` | "separate documented building and pledged contents" | policy (D12) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Fresh determinations and property-level allocations support flood coverage review. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| disputed_policy_review | `lender.d12.disputed_policy_review` | "qualified reviewer for disputed private or mutual aid policy" | policy (D12) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Fresh determinations and property-level allocations support flood coverage review. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| mandatory_acceptance | `lender.d12.mandatory_acceptance` | "preserve mandatory acceptance rights" | policy (D12) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Fresh determinations and property-level allocations support flood coverage review. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| FZD-001 | Decision | `lender.d12.building_contents_allocations` | FZD-INSURANCE amount for personal property |
| FZD-004 | Authority | `lender.d12.mandatory_acceptance` | FZD-INSURANCE mandatory acceptance of private insurance |
| FZD-007 | Decision | `lender.d12.fresh_determination` | FZD-DETERMINATION date of the form |
| LOS-005 | Decision | `lender.d12.fresh_determination` | a03-prior-flood-proof |
| LOS-013 | Build | `lender.d12.building_contents_allocations` | audit-fzd-transfer-boundaries |
| LOS-046 | Proof | `lender.d12.building_contents_allocations` | systest-s02-flood-coverage |

## D13

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reporter_scope | `lender.d13.reporter_scope` | "fictional closed-end supported year and entity; no voluntary low-volume reporting" | policy (D13) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A fictional reporter needs a dated institution-year event and specialist review. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| institution_year_job | `lender.d13.institution_year_job` | "first daily run after year end once per institution-year, effective year end" | policy (D13) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A fictional reporter needs a dated institution-year event and specialist review. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| quarterly_annual_review | `lender.d13.quarterly_annual_review` | "compliance specialist each quarter and annual draft" | policy (D13) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A fictional reporter needs a dated institution-year event and specialist review. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| no_partial_exemption | `lender.d13.no_partial_exemption` | "no partial exemption claimed" | policy (D13) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A fictional reporter needs a dated institution-year event and specialist review. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| draft_only | `lender.d13.draft_only` | "draft and synthetic identifier" | policy (D13) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A fictional reporter needs a dated institution-year event and specialist review. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| HMDA-001 | Decision | `lender.d13.reporter_scope` | HMDA-INSTITUTION criteria not tested |
| HMDA-005 | Decision | `lender.d13.reporter_scope` | HMDA-EXCL-VOLUME voluntary reporting |
| HMDA-007 | Decision | `lender.d13.no_partial_exemption` | HMDA partial exemption voluntary optional data |
| HMDA-008 | Decision | `lender.d13.no_partial_exemption` | HMDA partial exemption loan counts |
| HMDA-009 | Decision | `lender.d13.quarterly_annual_review` | HMDA quarterly recording |
| LOS-006 | Build | `lender.d13.institution_year_job` | a16-hmda-reporting-year-event-production |
| LOS-014 | Build | `lender.d13.quarterly_annual_review` | audit-hmda-transfer-boundaries |

## D14

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| action_date_originator | `lender.d14.action_date_originator` | "primary responsibility at action date" | policy (D14) | decision_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Correct the action-date assignment without rewriting a locked register. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| independent_correction | `lender.d14.independent_correction` | "compliance specialist independently approves correction" | policy (D14) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Correct the action-date assignment without rewriting a locked register. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| source_reason_lineage | `lender.d14.source_reason_lineage` | "source reason and superseded assignment required" | policy (D14) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Correct the action-date assignment without rewriting a locked register. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| locked_amendment | `lender.d14.locked_amendment` | "retain locked original and linked amendment proposal" | policy (D14) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Correct the action-date assignment without rewriting a locked register. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| LOS-025 | Build | `lender.d14.independent_correction` | b03-originator-evidence-correction |

## D15

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| request_proceeds_screen | `lender.d15.request_proceeds_screen` | "more than 50 percent agricultural request allocated proceeds" | policy (D15) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Separate agricultural measures route uncertain cases to independent review. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| aggregate_credit_screen | `lender.d15.aggregate_credit_screen` | "more than 50 percent agricultural documented aggregate credit" | policy (D15) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Separate agricultural measures route uncertain cases to independent review. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| borderline_review | `lender.d15.borderline_review` | "review exact 50 percent conflicting or missing evidence" | policy (D15) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Separate agricultural measures route uncertain cases to independent review. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| part_time_approval | `lender.d15.part_time_approval` | "second credit approval and stressed cash flow for less than full time" | policy (D15) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Separate agricultural measures route uncertain cases to independent review. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| other_needs_cap | `lender.d15.other_needs_cap` | "lesser of verified need and demonstrated repayment capacity" | policy (D15) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Separate agricultural measures route uncertain cases to independent review. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| measure_evidence | `lender.d15.measure_evidence` | "Record amounts denominators date and independent judgment for both measures." | policy (D15) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Separate agricultural measures route uncertain cases to independent review. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| repayment_source_verification | `lender.d15.repayment_source_verification` | "Verify the repayment source for other needs separately." | policy (D15) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Separate agricultural measures route uncertain cases to independent review. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| coverage_separation | `lender.d15.coverage_separation` | "Do not reuse this screen for Regulation Z or HMDA coverage." | policy (D15) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Separate agricultural measures route uncertain cases to independent review. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| ELIG-004 | Decision | `lender.d15.request_proceeds_screen` | ELIG-TOTAL-AGRICULTURAL and the measure of "primarily" |
| ELIG-006 | Decision | `lender.d15.request_proceeds_screen` | Conservative and restricted credit |
| ELIG-012 | Decision | `lender.d15.other_needs_cap` | A need that is not agricultural and credit for other requirements |
| LOS-011 | Build | `lender.d15.request_proceeds_screen` | audit-elig-transfer-boundaries |

## D16

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dated_base | `policy.native.lending_limit_base` | "200000000.00" | policy (P-3) | event_date | fictional_lender | 2027-03-01 to 2027-04-01 | native-lending-limit-base | los | Synthetic February 2027 month-end base for the next month; it is not portfolio proof. | Native baseline; review its applicable scope. |
| internal_warning | `policy.native.internal_hold_limit_pct` | "10" | policy (P-9) | effective_date | fictional_lender | 2026-01-01 to ongoing | none recorded | los | Recorded native demonstration setting; it is not evidence that a historical event occurred. | Native baseline; review its applicable scope. |
| separate_legal_limit | `lender.d16.separate_legal_limit` | "15 percent legal limit separate" | policy (D16) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A dated base and reconciled portfolio support separate warning and legal tests. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| unique_portfolio | `lender.d16.unique_portfolio` | "unique obligations and guarantors; document exclusions and prior inclusion" | policy (D16) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A dated base and reconciled portfolio support separate warning and legal tests. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| signed_finance_reconciliation | `lender.d16.signed_finance_reconciliation` | "signed finance reconciliation with independent total and as-of date" | policy (D16) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A dated base and reconciled portfolio support separate warning and legal tests. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| exclusion_review | `lender.d16.exclusion_review` | "documented separately approved abundance-of-caution analysis and standards" | policy (D16) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A dated base and reconciled portfolio support separate warning and legal tests. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| LLIM-004 | Decision | `lender.d16.exclusion_review` | Underwriting standards |
| LLIM-005 | Decision | `lender.d16.signed_finance_reconciliation` | Content of the limit base |
| LOS-015 | Build | `lender.d16.unique_portfolio` | audit-llim-portfolio-boundaries |
| LOS-020 | Proof | `lender.d16.unique_portfolio` | b01-guarantee-attribution |
| LOS-024 | Build | `lender.d16.unique_portfolio` | b02-guarantee-verification-limits |

## D17

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| general_atr | `lender.d17.general_atr` | "general ATR with verified cash flow and obligations" | policy (D17) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Verified cash flow and obligations support ATR; tolerances reconcile measurements only. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| documented_portfolio_qm | `lender.d17.documented_portfolio_qm` | "only when documented and supported" | policy (D17) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Verified cash flow and obligations support ATR; tolerances reconcile measurements only. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| prepayment_penalty | `lender.d17.prepayment_penalty` | "none in new examples" | policy (D17) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Verified cash flow and obligations support ATR; tolerances reconcile measurements only. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| dti_tolerance | `lender.d17.dti_tolerance` | "0.05" | policy (D17) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Verified cash flow and obligations support ATR; tolerances reconcile measurements only. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| residual_tolerance | `lender.d17.residual_tolerance` | "0.50" | policy (D17) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Verified cash flow and obligations support ATR; tolerances reconcile measurements only. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| tradeline_reconciliation | `lender.d17.tradeline_reconciliation` | "match each tradeline to inclusion payoff exclusion or review" | policy (D17) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Verified cash flow and obligations support ATR; tolerances reconcile measurements only. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| subject_dwelling_excluded | `lender.d17.subject_dwelling_excluded` | "exclude subject dwelling as repayment asset" | policy (D17) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Verified cash flow and obligations support ATR; tolerances reconcile measurements only. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| signed_ability_finding | `lender.d17.signed_ability_finding` | "signed supported ability finding" | policy (D17) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Verified cash flow and obligations support ATR; tolerances reconcile measurements only. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| nonpositive_residual_review | `lender.d17.nonpositive_residual_review` | "second review for nonpositive residual or conflict" | policy (D17) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Verified cash flow and obligations support ATR; tolerances reconcile measurements only. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| no_universal_cutoffs | `lender.d17.no_universal_cutoffs` | "No universal hard DTI maximum or residual-income minimum for general ATR." | policy (D17) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Verified cash flow and obligations support ATR; tolerances reconcile measurements only. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| positive_residual_insufficient | `lender.d17.positive_residual_insufficient` | "A positive residual alone is insufficient." | policy (D17) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Verified cash flow and obligations support ATR; tolerances reconcile measurements only. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| ATR-012 | Decision | `lender.d17.general_atr` | ATR-CONSIDER-DTI limits |
| ATR-018 | Decision | `lender.d17.dti_tolerance` | Agreement of the recorded debt-to-income value with the totals |
| ATR-019 | Decision | `lender.d17.tradeline_reconciliation` | A debt that the credit report shows and the total leaves out |
| ATR-020 | Decision | `lender.d17.tradeline_reconciliation` | Verification of mortgage-related obligations, simultaneous loans and credit history |
| ATR-023 | Decision | `lender.d17.subject_dwelling_excluded` | Dwelling value as an asset |
| LOS-058 | Proof | `lender.d17.dti_tolerance` | t11-dti-evidence-limits |
| LOS-059 | Build | `lender.d17.tradeline_reconciliation` | t12-atr-debt-reconciliation |
| LOS-060 | Build | `lender.d17.subject_dwelling_excluded` | t12-atr-dwelling-value |
| LOS-061 | Build | `lender.d17.documented_portfolio_qm` | t12-atr-qm-evidence-limits |
| LOS-062 | Decision | `lender.d17.documented_portfolio_qm` | t12-atr-transfer-boundaries |

## D18

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| residential_score_route | `lender.d18.residential_score_route` | "document qualification per consumer" | policy (D18) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Score use, report use and delivery are separate for each consumer. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| other_notice_route | `lender.d18.other_notice_route` | "ordinary risk-based pricing notice for other supported transactions" | policy (D18) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Score use, report use and delivery are separate for each consumer. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| report_score_use_separate | `lender.d18.report_score_use_separate` | "record report and score use separately" | policy (D18) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Score use, report use and delivery are separate for each consumer. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| no_assumed_proxy | `lender.d18.no_assumed_proxy` | "no assumed cutoff proxy or prescreen" | policy (D18) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Score use, report use and delivery are separate for each consumer. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| each_consumer_delivery | `lender.d18.each_consumer_delivery` | "evidence of delivery to each consumer" | policy (D18) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Score use, report use and delivery are separate for each consumer. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| FCRA-005 | Decision | `lender.d18.no_assumed_proxy` | Method rules of the cutoff score |
| FCRA-010 | Decision | `lender.d18.each_consumer_delivery` | FCRA-RBP-NOTICE-TIMING: no notice and a disclosure in the file |
| FCRA-011 | Decision | `lender.d18.no_assumed_proxy` | FCRA-RBP-NOTICE-SCORE: the proxy method and no score in the terms |
| LOS-039 | Build | `lender.d18.each_consumer_delivery` | s06-score-duty-basis |
| LOS-040 | Build | `lender.d18.each_consumer_delivery` | s07-score-evidence-limits |
| LOS-042 | Decision | `lender.d18.each_consumer_delivery` | s09-fcra-transfer-boundaries |

## D19

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| creditor_open_days | `lender.d19.creditor_open_days` | "Monday through Friday" | policy (D19) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Creditor-open, precise and calendar-day clocks have different inputs. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| holidays_closures | `lender.d19.holidays_closures` | "exclude observed holidays and dated office closures" | policy (D19) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Creditor-open, precise and calendar-day clocks have different inputs. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| precise_calendar_separate | `lender.d19.precise_calendar_separate` | "precise business days and calendar days separate" | policy (D19) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Creditor-open, precise and calendar-day clocks have different inputs. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| event_time_revision | `lender.d19.event_time_revision` | "retain actual event time and original revision terms" | policy (D19) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Creditor-open, precise and calendar-day clocks have different inputs. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| no_automatic_reset | `lender.d19.no_automatic_reset` | "no restart from rounded aggregate alone" | policy (D19) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Creditor-open, precise and calendar-day clocks have different inputs. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| TRID-002 | Build | `lender.d19.event_time_revision` | TRID revised Loan Estimates |
| TRID-003 | Build | `lender.d19.event_time_revision` | TRID reasons for a revised estimate |
| TRID-014 | Decision | `lender.d19.holidays_closures` | TRID holiday default for creditor business days |
| LOS-045 | Build | `lender.d19.event_time_revision` | s18-trid-transfer-boundaries |
| LOS-053 | Build | `lender.d19.event_time_revision` | t08-credit-revision-row |
| LOS-054 | Decision | `lender.d19.event_time_revision` | t08-historical-offer-boundary |

## D20

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| comparison_identity | `lender.d20.comparison_identity` | "match request and subject" | policy (D20) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Compare the same subject, measure, event and evidence before reporting a conflict. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| comparison_measure_event_version | `lender.d20.comparison_measure_event_version` | "match semantic measure evidence version and event" | policy (D20) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Compare the same subject, measure, event and evidence before reporting a conflict. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| distinct_states | `lender.d20.distinct_states` | "hold policy unknown not-run and stage distinct" | policy (D20) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Compare the same subject, measure, event and evidence before reporting a conflict. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| no_unresolved_pass | `lender.d20.no_unresolved_pass` | "true" | policy (D20) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Compare the same subject, measure, event and evidence before reporting a conflict. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| auditor_independent | `lender.d20.auditor_independent` | "auditor separate from regulatory vote" | policy (D20) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Compare the same subject, measure, event and evidence before reporting a conflict. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| ybs_labels | `lender.d20.ybs_labels` | "classified or outside all three; no credit eligibility implication" | policy (D20) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Compare the same subject, measure, event and evidence before reporting a conflict. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| AUDITOR-002 | Decision | `lender.d20.comparison_measure_event_version` | One term for each compared date (AUD-F10) |
| AUDITOR-006 | Decision | `lender.d20.comparison_measure_event_version` | A missing evaluation date and the conclusion (AUD-F07) |
| AUDITOR-007 | Decision | `lender.d20.comparison_measure_event_version` | Decision date of CEV and ELIG (question 7) |
| AUDITOR-008 | Decision | `lender.d20.comparison_measure_event_version` | Farmer status of ELIG and HVCRE (question 8) |
| AUDITOR-009 | Decision | `lender.d20.comparison_measure_event_version` | Producer status of YBS and farmer status of ELIG (question 9) |
| AUDITOR-010 | Decision | `lender.d20.comparison_measure_event_version` | Regulation Z coverage of MLA, HMDA, TRID, ATR and HPML (question 10) |
| AUDITOR-013 | Decision | `lender.d20.comparison_measure_event_version` | Escrow account, natural person, open days and lender kind (question 13) |
| YBS-011 | Decision | `lender.d20.ybs_labels` | YBS compliance result "Compliant" |
| YBS-012 | Decision | `lender.d20.ybs_labels` | YBS classification label "Not Eligible" |
| LOS-010 | Decision | `lender.d20.comparison_measure_event_version` | audit-cross-regime-evidence |

## D21

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| class_retention | `lender.d21.class_retention` | "select schedule by record class and actual trigger" | policy (D21) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Record classes, legal floors and holds use their actual trigger dates. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| committee_disposition_years | `lender.d21.committee_disposition_years` | "7" | policy (D21) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Record classes, legal floors and holds use their actual trigger dates. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| longest_legal_floor | `lender.d21.longest_legal_floor` | "preserve longest applicable minimum" | policy (D21) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Record classes, legal floors and holds use their actual trigger dates. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| holds_and_loan_life | `lender.d21.holds_and_loan_life` | "preserve legal holds and loan-life triggers" | policy (D21) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Record classes, legal floors and holds use their actual trigger dates. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| no_automatic_purge | `lender.d21.no_automatic_purge` | "true" | policy (D21) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Record classes, legal floors and holds use their actual trigger dates. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| missing_trigger_review | `lender.d21.missing_trigger_review` | "Escalate a missing trigger or unsupported period and retain the record." | policy (D21) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Record classes, legal floors and holds use their actual trigger dates. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| ATR-017 | Decision | `lender.d21.class_retention` | Record retention |

## D22

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shared_cost_allocation | `policy.native.eir_allocation_method` | "pro_rata_by_principal" | policy (OI-06) | effective_date | fictional_lender | 2026-01-01 to ongoing | none recorded | los | Recorded native demonstration setting; it is not evidence that a historical event occurred. | Native baseline; review its applicable scope. |
| direct_cost_allocation | `lender.d22.direct_cost_allocation` | "direct per loan" | policy (D22) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Separate existing stock, new purchases and exact allocations. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| old_new_stock | `lender.d22.old_new_stock` | "record separately" | policy (D22) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Separate existing stock, new purchases and exact allocations. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| cent_reconciliation | `lender.d22.cent_reconciliation` | "reconcile cents before issue" | policy (D22) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Separate existing stock, new purchases and exact allocations. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| missing_holdings_review | `lender.d22.missing_holdings_review` | "review missing prior holdings" | policy (D22) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Separate existing stock, new purchases and exact allocations. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| zero_purchase_not_no_holdings | `lender.d22.zero_purchase_not_no_holdings` | "No new stock purchase does not establish no prior holdings or risk disclosure." | policy (D22) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Separate existing stock, new purchases and exact allocations. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| BRR-010 | Decision | `lender.d22.old_new_stock` | BRR-EIR-STOCK-RISK when the loan requires no new purchase of stock |
| BRR-013 | Decision | `policy.native.eir_allocation_method` | Effective interest rate policies |

## D23

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| inquiry_context | `lender.d23.inquiry_context` | "written inquiry context channel presence refusal and source per applicant" | policy (D23) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Protect monitoring data and document the lawful inquiry context per applicant. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| restricted_monitoring | `lender.d23.restricted_monitoring` | "only existing authorized route; log access" | policy (D23) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Protect monitoring data and document the lawful inquiry context per applicant. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| voluntary_response | `lender.d23.voluntary_response` | "true" | policy (D23) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Protect monitoring data and document the lawful inquiry context per applicant. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| no_narrative_answers | `lender.d23.no_narrative_answers` | "true" | policy (D23) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Protect monitoring data and document the lawful inquiry context per applicant. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| lawful_marital_basis | `lender.d23.lawful_marital_basis` | "document lawful basis before inquiry for individual unsecured credit" | policy (D23) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Protect monitoring data and document the lawful inquiry context per applicant. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| marital_terms | `lender.d23.marital_terms` | "married unmarried separated" | policy (D23) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Protect monitoring data and document the lawful inquiry context per applicant. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| uncertain_inquiry_review | `lender.d23.uncertain_inquiry_review` | "Escalate uncertain inquiries and disputed scope without inventing an answer." | policy (D23) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Protect monitoring data and document the lawful inquiry context per applicant. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| AUDITOR-012 | Decision | `lender.d23.lawful_marital_basis` | Community property and marital status facts of ECOA and VMI (question 12) |
| ECOA-017 | Decision | `lender.d23.lawful_marital_basis` | ECOA-MARITAL-INQUIRY community property fact not recorded |
| HMDA-014 | Decision | `lender.d23.inquiry_context` | HMDA-LAR-10 appendix B duties of the institution |
| VMI-005 | Decision | `lender.d23.inquiry_context` | VMI written application |
| VMI-008 | Decision | `lender.d23.lawful_marital_basis` | VMI-MARITAL-TERMS under the community property exception |
| VMI-013 | Decision | `lender.d23.voluntary_response` | VMI answer is optional |
| LOS-018 | Build | `lender.d23.inquiry_context` | audit-vmi-transfer-boundaries |

## D24

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| permitted_source | `lender.d24.permitted_source` | "documented timely permitted source" | policy (D24) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A timely permitted source and exact person scope support a safe-harbor claim. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| covered_person_scope | `lender.d24.covered_person_scope` | "exact covered person" | policy (D24) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A timely permitted source and exact person scope support a safe-harbor claim. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| simulator_not_safe_harbor | `lender.d24.simulator_not_safe_harbor` | "own fictional simulator is not a safe harbor" | policy (D24) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A timely permitted source and exact person scope support a safe-harbor claim. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| own_method_not_relied_on | `lender.d24.own_method_not_relied_on` | "Do not rely on the institution own method for the demonstration." | policy (D24) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A timely permitted source and exact person scope support a safe-harbor claim. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| stale_or_unclear_review | `lender.d24.stale_or_unclear_review` | "specialist review" | policy (D24) | event_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | A timely permitted source and exact person scope support a safe-harbor claim. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| MLA-005 | Decision | `lender.d24.simulator_not_safe_harbor` | MLA-STATUS-SAFE-HARBOR: own method |
| MLA-016 | Decision | `lender.d24.permitted_source` | MLA-STATUS-SAFE-HARBOR: a check during the processing of the application |
| LOS-030 | Build | `lender.d24.simulator_not_safe_harbor` | c05-mla-proof-boundaries |
| LOS-031 | Build | `lender.d24.simulator_not_safe_harbor` | c06-mla-evidence-and-calculation-limits |
| LOS-044 | Authority | `lender.d24.simulator_not_safe_harbor` | s15-mla-transfer-boundaries |

## D25

| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rule_date | `hvcre.definition.conditions` | {"contributed_capital_operator": "ge", "contributed_capital_percent": "15", "dwelling_share_operator": "ge", "dwelling_share_percent": "50", "origination_exclusion_before": "2025-01-01", "small_loan_operator": "lt", "small_loan_usd": "500000"} | law (ecfr-12-cfr-628-2-2026-10-07) | event_date | source rule | 2026-10-07 to 2026-10-08 | none recorded | los, compliance | 12 CFR 628.2 HVCRE definition (2)(i), (2)(iv), (2)(v), and (3). Capital must satisfy the timing, source and retention conditions. The archive proves this snapshot only. The separate FCA memorandum has an implementation date and a material-change condition. | source checked; counsel review required |
| guidance_adoption_date | `lender.d25.guidance_adoption_date` | "2026-01-01" | adoption (D25) | origination_date | fictional_lender | 2026-01-01 to ongoing | none recorded | los, compliance | Keep the rule boundary, guidance adoption and disputed scope separate. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| date_scope_review | `lender.d25.date_scope_review` | "review exact-day interpretation" | policy (D25) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Keep the rule boundary, guidance adoption and disputed scope separate. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| material_change_review | `lender.d25.material_change_review` | "review material change and its timing" | policy (D25) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Keep the rule boundary, guidance adoption and disputed scope separate. | Demonstration adoption; consumer implementation and counsel review remain separate. |
| property_ltv_evidence | `lender.d25.property_ltv_evidence` | "require dated property-specific LTV table" | policy (D25) | origination_date | fictional_lender | 2027-03-03 to ongoing | none recorded | los, compliance | Keep the rule boundary, guidance adoption and disputed scope separate. | Demonstration adoption; consumer implementation and counsel review remain separate. |

| Seed | First route | Direct control | Native heading |
| --- | --- | --- | --- |
| HVCRE-009 | Decision | `lender.d25.guidance_adoption_date` | HVCRE-IMPLEMENTATION implementation date 2026-01-01 (HVCRE-F13) |

The seed-to-decision association is a planning assignment. It does not close the issue.
Specific consumer proof, missing facts and legal review remain separate.
