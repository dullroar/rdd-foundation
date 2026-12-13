"""Check explicit census dispositions without assuming that unknown sites are policy.

The selected boundary is the 63 LOS regulatory value seeds and every leaf in
the 26 Compliance value seed files from baseline.csv, every cell in the LOS
annual, holiday and deadline tables, and all literals, comparisons and
fallbacks in LOS AR rules and deadline modules and Compliance domain rules.
These are review sites, not a claim that every site is a legal parameter.
Other census sites are unreviewed until a later reconciliation identifies them.
For example, LOS src/los/services/atr.py and workflow gates, Compliance modules
other than domain rules.py, and product specifications are outside this code
boundary apart from the individually traced sites below. They can contain
further regulatory readers or comparisons.
"""

import csv
import hashlib
import json
import re

# Independently maintained required controls. Each entry is one atomic choice.
# These names are deliberately not discovered from the editable YAML.
LENDER_CONTROLS = {
    'D01': ('decision_target_days', 'outer_control_days', 'decision_day_dispatch', 'next_day_escalation'),
    'D02': ('differential_rates', 'each_borrower_courtesy', 'formal_notice_separate', 'unknown_scope_hold'),
    'D03': ('separate_amounts', 'combined_notice', 'written_all_business_sizes', 'independent_counteroffer_clock'),
    'D04': ('withdrawal_suppression', 'cancel_queued_sends', 'paper_route', 'fresh_person_class_consent', 'uncertain_order_review', 'affirmative_before_first_act', 'separate_receipt_effect'),
    'D05': ('dated_charter', 'peer_search_scope', 'each_peer_notice_concurrence', 'no_peer_signoff', 'silence_is_not_concurrence', 'policy_authorization', 'compliance_search_review'),
    'D06': ('young_age', 'beginning_years', 'small_income', 'unique_normal_income', 'exception_review', 'origination_measurement', 'normal_year_assessment', 'new_operation_projection', 'experience_range_review'),
    'D07': ('natural_person_limit', 'control_votes', 'material_owner', 'active_producer', 'one_owner_method', 'entity_income', 'complete_owners', 'complex_structure_review', 'no_credit_denial'),
    'D08': ('assigned_independent_evaluator', 'successor_lineage', 'material_review', 'independent_clerical_review', 'valuation_date_independence', 'secured_real_estate_evaluation', 'stricter_legal_trigger', 'board_bank_approvals', 'escalate_appraisal', 'minimum_information_program'),
    'D09': ('default_exemption', 'independent_exception_support', 'qm_separate', 'historic_replay'),
    'D10': ('apor_product_date', 'property_area_units', 'rate_set_limit', 'consummation_principal', 'verified_sources'),
    'D11': ('notice_lead_days', 'shorter_review', 'outside_servicer_notice', 'other_notice_comparison', 'model_content_review'),
    'D12': ('fresh_determination', 'building_contents_allocations', 'disputed_policy_review', 'mandatory_acceptance'),
    'D13': ('reporter_scope', 'institution_year_job', 'quarterly_annual_review', 'no_partial_exemption', 'draft_only'),
    'D14': ('action_date_originator', 'independent_correction', 'source_reason_lineage', 'locked_amendment'),
    'D15': ('request_proceeds_screen', 'aggregate_credit_screen', 'borderline_review', 'part_time_approval', 'other_needs_cap', 'measure_evidence', 'repayment_source_verification', 'coverage_separation'),
    'D16': ('dated_base', 'internal_warning', 'separate_legal_limit', 'unique_portfolio', 'signed_finance_reconciliation', 'exclusion_review'),
    'D17': ('general_atr', 'documented_portfolio_qm', 'prepayment_penalty', 'dti_tolerance', 'residual_tolerance', 'tradeline_reconciliation', 'subject_dwelling_excluded', 'signed_ability_finding', 'nonpositive_residual_review', 'no_universal_cutoffs', 'positive_residual_insufficient'),
    'D18': ('residential_score_route', 'other_notice_route', 'report_score_use_separate', 'no_assumed_proxy', 'each_consumer_delivery'),
    'D19': ('creditor_open_days', 'holidays_closures', 'precise_calendar_separate', 'event_time_revision', 'no_automatic_reset'),
    'D20': ('comparison_identity', 'comparison_measure_event_version', 'distinct_states', 'no_unresolved_pass', 'auditor_independent', 'ybs_labels'),
    'D21': ('class_retention', 'committee_disposition_years', 'longest_legal_floor', 'holds_and_loan_life', 'no_automatic_purge', 'missing_trigger_review'),
    'D22': ('shared_cost_allocation', 'direct_cost_allocation', 'old_new_stock', 'cent_reconciliation', 'missing_holdings_review', 'zero_purchase_not_no_holdings'),
    'D23': ('inquiry_context', 'restricted_monitoring', 'voluntary_response', 'no_narrative_answers', 'lawful_marital_basis', 'marital_terms', 'uncertain_inquiry_review'),
    'D24': ('permitted_source', 'covered_person_scope', 'simulator_not_safe_harbor', 'own_method_not_relied_on', 'stale_or_unclear_review'),
    'D25': ('rule_date', 'guidance_adoption_date', 'date_scope_review', 'material_change_review', 'property_ltv_evidence'),
}

LENDER_REUSED = {
    ('D06', 'young_age'): ('policy.native.ybs_young_max_age', 'native-ybs-young-max-age'),
    ('D06', 'beginning_years'): ('policy.native.ybs_beginning_max_years', 'native-ybs-beginning-max-years'),
    ('D06', 'small_income'): ('policy.native.ybs_small_max_income', 'native-ybs-small-max-income'),
    ('D02', 'differential_rates'): ('policy.native.offers_differential_rates', 'native-offers-differential-rates'),
    ('D11', 'notice_lead_days'): ('policy.native.flood_notice_lead_days', 'native-flood-notice-lead-days'),
    ('D16', 'dated_base'): ('policy.native.lending_limit_base', 'native-lending-limit-base-feb-2027'),
    ('D16', 'internal_warning'): ('policy.native.internal_hold_limit_pct', 'native-internal-hold-limit-pct'),
    ('D22', 'shared_cost_allocation'): ('policy.native.eir_allocation_method', 'native-eir-allocation-method'),
}
LENDER_REUSED_META = {
    ('D06','young_age'): ('adoption','origination_date','year','P-5','2024-01-01','ongoing'),
    ('D06','beginning_years'): ('adoption','origination_date','year','P-5','2024-01-01','ongoing'),
    ('D06','small_income'): ('adoption','origination_date','USD','P-5','2024-01-01','ongoing'),
    ('D02','differential_rates'): ('policy','effective_date','none','P-4','2026-01-01','ongoing'),
    ('D11','notice_lead_days'): ('policy','consummation_date','day','OI-03b','2026-01-01','ongoing'),
    ('D16','dated_base'): ('policy','event_date','USD','P-3','2027-03-01','2027-04-01'),
    ('D16','internal_warning'): ('policy','effective_date','percent','P-9','2026-01-01','ongoing'),
    ('D22','shared_cost_allocation'): ('policy','effective_date','none','OI-06','2026-01-01','ongoing'),
}
LENDER_HISTORICAL_VALUES = {
    ('D06','young_age'): '35', ('D06','beginning_years'): '10', ('D06','small_income'): '350000.00',
    ('D02','differential_rates'): 'true', ('D11','notice_lead_days'): '10',
    ('D16','dated_base'): '200000000.00', ('D16','internal_warning'): '10',
    ('D22','shared_cost_allocation'): 'pro_rata_by_principal',
}
LENDER_REUSED_TYPES = {
    ('D06','young_age'): ('integer','le'), ('D06','beginning_years'): ('integer','le'),
    ('D06','small_income'): ('decimal','lt'), ('D02','differential_rates'): ('boolean',None),
    ('D11','notice_lead_days'): ('integer',None), ('D16','dated_base'): ('decimal',None),
    ('D16','internal_warning'): ('decimal',None), ('D22','shared_cost_allocation'): ('text',None),
}
LENDER_SELECTORS = {
    ('D04','withdrawal_suppression'): 'receipt_date', ('D04','cancel_queued_sends'): 'receipt_date',
    ('D04','affirmative_before_first_act'): 'receipt_date', ('D04','separate_receipt_effect'): 'receipt_date',
    ('D10','rate_set_limit'): 'rate_set_date', ('D10','consummation_principal'): 'consummation_date',
    ('D14','action_date_originator'): 'decision_date',
}
LENDER_UNITS = {
    ('D01','decision_target_days'): ('integer','day','le'), ('D01','outer_control_days'): ('integer','day','le'),
    ('D07','natural_person_limit'): ('integer','count','le'), ('D07','control_votes'): ('decimal','percent','gt'),
    ('D07','material_owner'): ('decimal','percent','ge'), ('D17','dti_tolerance'): ('decimal','percentage_point','le'),
    ('D17','residual_tolerance'): ('decimal','USD','le'), ('D21','committee_disposition_years'): ('integer','year','ge'),
}

# The original issue assignment is not evidence of resolution. These mappings
# identify the specific control most directly implicated by each frozen seed.
_LENDER_SEED_GROUPS = {
    ('D01','decision_target_days'): 'BRR-006 ECOA-015',
    ('D02','each_borrower_courtesy'): 'BRR-002 BRR-003 BRR-004 LOS-008',
    ('D02','formal_notice_separate'): 'BRR-017',
    ('D03','written_all_business_sizes'): 'ECOA-001',
    ('D03','independent_counteroffer_clock'): 'ECOA-014 ECOA-016 LOS-038',
    ('D03','combined_notice'): 'ECOA-019',
    ('D04','withdrawal_suppression'): 'AUDITOR-011 AUDITOR-015 ESIGN-003 ESIGN-004 LOS-012',
    ('D04','fresh_person_class_consent'): 'ESIGN-009 HPML-007 TRID-020',
    ('D05','each_peer_notice_concurrence'): 'TERR-003 TERR-004 TERR-008 LOS-017',
    ('D05','peer_search_scope'): 'TERR-010',
    ('D05','dated_charter'): 'TERR-014',
    ('D05','policy_authorization'): 'TERR-012',
    ('D06','young_age'): 'YBS-007',
    ('D06','small_income'): 'YBS-008',
    ('D06','unique_normal_income'): 'YBS-006 YBS-009 YBS-010 YBS-014 LOS-004 LOS-019',
    ('D07','one_owner_method'): 'YBS-003 YBS-005',
    ('D07','complete_owners'): 'YBS-004',
    ('D08','assigned_independent_evaluator'): 'CEV-001 CEV-009 LOS-009',
    ('D08','successor_lineage'): 'CEV-014 ECOA-026 HPML-010 HPML-011 LOS-007',
    ('D09','independent_exception_support'): 'HPML-003 HPML-004',
    ('D10','apor_product_date'): 'HPML-001',
    ('D10','verified_sources'): 'HPML-002 HPML-015 LOS-043',
    ('D11','outside_servicer_notice'): 'FZD-008 FZD-015',
    ('D11','model_content_review'): 'FZD-012',
    ('D12','building_contents_allocations'): 'FZD-001 LOS-013 LOS-046',
    ('D12','mandatory_acceptance'): 'FZD-004',
    ('D12','fresh_determination'): 'FZD-007 LOS-005',
    ('D13','reporter_scope'): 'HMDA-001 HMDA-005',
    ('D13','no_partial_exemption'): 'HMDA-007 HMDA-008',
    ('D13','quarterly_annual_review'): 'HMDA-009 LOS-014',
    ('D13','institution_year_job'): 'LOS-006',
    ('D14','independent_correction'): 'LOS-025',
    ('D15','request_proceeds_screen'): 'ELIG-004 ELIG-006 LOS-011',
    ('D15','other_needs_cap'): 'ELIG-012',
    ('D16','exclusion_review'): 'LLIM-004',
    ('D16','signed_finance_reconciliation'): 'LLIM-005',
    ('D16','unique_portfolio'): 'LOS-015 LOS-020 LOS-024',
    ('D17','general_atr'): 'ATR-012',
    ('D17','dti_tolerance'): 'ATR-018 LOS-058',
    ('D17','tradeline_reconciliation'): 'ATR-019 ATR-020 LOS-059',
    ('D17','subject_dwelling_excluded'): 'ATR-023 LOS-060',
    ('D17','documented_portfolio_qm'): 'LOS-061 LOS-062',
    ('D18','no_assumed_proxy'): 'FCRA-005 FCRA-011',
    ('D18','each_consumer_delivery'): 'FCRA-010 LOS-039 LOS-040 LOS-042',
    ('D19','event_time_revision'): 'TRID-002 TRID-003 LOS-045 LOS-053 LOS-054',
    ('D19','holidays_closures'): 'TRID-014',
    ('D20','comparison_measure_event_version'): 'AUDITOR-002 AUDITOR-006 AUDITOR-007 AUDITOR-008 AUDITOR-009 AUDITOR-010 AUDITOR-013 LOS-010',
    ('D20','ybs_labels'): 'YBS-011 YBS-012',
    ('D21','class_retention'): 'ATR-017',
    ('D22','old_new_stock'): 'BRR-010',
    ('D22','shared_cost_allocation'): 'BRR-013',
    ('D23','lawful_marital_basis'): 'AUDITOR-012 ECOA-017 VMI-008',
    ('D23','inquiry_context'): 'HMDA-014 VMI-005 LOS-018',
    ('D23','voluntary_response'): 'VMI-013',
    ('D24','simulator_not_safe_harbor'): 'MLA-005 LOS-030 LOS-031 LOS-044',
    ('D24','permitted_source'): 'MLA-016',
    ('D25','guidance_adoption_date'): 'HVCRE-009',
}
LENDER_SEED_CONTROLS = {
    seed: (decision, control) for (decision, control), seeds in _LENDER_SEED_GROUPS.items()
    for seed in seeds.split()
}


def lender_control_key(decision, control):
    if (decision, control) == ('D25', 'rule_date'):
        return 'hvcre.definition.conditions'
    return LENDER_REUSED.get((decision, control), (f'lender.{decision.lower()}.{control}', None))[0]


def validate_lender_controls(settings):
    """Check independent expected controls and ownership, including reused native rows."""
    from decimal import Decimal, InvalidOperation
    for decision, controls in LENDER_CONTROLS.items():
        for control in controls:
            key = lender_control_key(decision, control)
            setting = settings.get(key)
            if setting is None:
                raise ValueError(f'{decision}: missing {key}')
            if (decision, control) == ('D25', 'rule_date'):
                rows = [r for r in setting['rows'] if r.get('value', {}).get('origination_exclusion_before') == '2025-01-01']
                if setting['kind'] != 'law' or not rows:
                    raise ValueError('D25: legal rule boundary missing')
                continue
            reused = LENDER_REUSED.get((decision, control))
            row_id = reused[1] if reused else f'{decision.lower()}-{control.replace("_", "-")}'
            rows = [row for row in setting['rows'] if row['id'] == row_id]
            if len(rows) != 1:
                raise ValueError(f'{decision}: missing row {row_id}')
            row = rows[0]
            if row.get('owner') != 'fictional_lender' or decision not in row.get('decisions', []):
                raise ValueError(f'{decision}: missing or incorrect owner and decision on {key}')
            if row['status'] != 'known':
                raise ValueError(f'{decision}: required control is not known')
            if not reused:
                start = '2026-01-01' if (decision, control) == ('D25', 'guidance_adoption_date') else '2027-03-03'
                if row['start'] != start or row['end'] != 'ongoing' or row['predecessor']:
                    raise ValueError(f'{decision}: invalid prospective adoption window')
                expected_kind = ('synthetic' if decision == 'D07' else
                                 'adoption' if (decision, control) == ('D25', 'guidance_adoption_date') else 'policy')
                if setting['reference'] != decision or setting['kind'] != expected_kind:
                    raise ValueError(f'{decision}: incorrect source or basis')
                selector = LENDER_SELECTORS.get((decision, control),
                    'origination_date' if decision in ('D06','D07','D25') else 'event_date')
                expected_type, unit, operator = LENDER_UNITS.get((decision, control), ('text', 'none', None))
                if (setting['selector'], setting['type'], setting['unit'], setting.get('operator')) != (selector, expected_type, unit, operator):
                    raise ValueError(f'{decision}: incorrect selector, unit or operator for {control}')
                if setting['scope'] != f'lender_decision.{decision.lower()}.{control}' or set(setting['consumers']) != {'los', 'compliance'}:
                    raise ValueError(f'{decision}: incorrect scope or consumers for {control}')
            elif (setting['kind'], setting['selector'], setting['unit'], setting['reference'], row['start'], row['end']) != LENDER_REUSED_META[(decision, control)]:
                raise ValueError(f'{decision}: changed historical source, scope or selector')
            elif ((setting['type'], setting.get('operator')) != LENDER_REUSED_TYPES[(decision, control)] or
                  setting['scope'] != 'native_parameter.' + key.removeprefix('policy.native.')):
                raise ValueError(f'{decision}: changed historical type or scope')
            elif row['value'] != LENDER_HISTORICAL_VALUES[(decision, control)]:
                raise ValueError(f'{decision}: changed historical value')
    for decision, control, lower, upper in (
        ('D01', 'decision_target_days', '1', '30'),
        ('D01', 'outer_control_days', '1', '30'),
        ('D07', 'natural_person_limit', '1', '5'),
        ('D07', 'control_votes', '50', '100'),
        ('D07', 'material_owner', '10', '100'),
        ('D17', 'dti_tolerance', '0', '0.05'),
        ('D17', 'residual_tolerance', '0', '0.50'),
        ('D21', 'committee_disposition_years', '7', '100'),
    ):
        setting = settings[lender_control_key(decision, control)]
        try:
            value = Decimal(setting['rows'][0]['value'])
            if not Decimal(lower) <= value <= Decimal(upper):
                raise ValueError()
        except (InvalidOperation, ValueError, TypeError):
            raise ValueError(f'{decision}: unsafe {control}') from None
    required = {
        ('D04', 'withdrawal_suppression'): 'immediate on receipt',
        ('D04', 'cancel_queued_sends'): 'cancel each scoped queued electronic send',
        ('D04', 'affirmative_before_first_act'): 'Require recorded affirmative consent before the first covered electronic act.',
        ('D04', 'separate_receipt_effect'): 'Record withdrawal receipt and effect separately for each person and document class.',
        ('D05', 'silence_is_not_concurrence'): 'true',
        ('D05', 'compliance_search_review'): 'Compliance verifies the list search basis institution identity and event order; uncertain scope is reviewed.',
        ('D06', 'origination_measurement'): 'Use the actual origination date and retain booked classification.',
        ('D06', 'normal_year_assessment'): 'Require signed normal-year assessment using completed-year records available at origination.',
        ('D06', 'new_operation_projection'): 'Require a documented projection and independent approval for new or abnormal operations.',
        ('D06', 'experience_range_review'): 'Review an experience date range that crosses the eligibility boundary.',
        ('D07', 'complex_structure_review'): 'Refer trusts successors ambiguous control overlap and mixed structures for specialist review.',
        ('D07', 'no_credit_denial'): 'This routing screen does not deny credit or decide Part 613 eligibility.',
        ('D08', 'assigned_independent_evaluator'): 'assigned independent evaluator only',
        ('D08', 'minimum_information_program'): 'not offered',
        ('D08', 'valuation_date_independence'): 'Every evaluation has an effective value date and independence from origination approval and financial interest.',
        ('D08', 'secured_real_estate_evaluation'): 'Require at least the prescribed evaluation for new secured real estate.',
        ('D08', 'stricter_legal_trigger'): 'Preserve any stricter legal trigger.',
        ('D08', 'board_bank_approvals'): 'Board adoption and required bank approvals remain unverified unless proved.',
        ('D09', 'default_exemption'): 'no default claim',
        ('D12', 'mandatory_acceptance'): 'preserve mandatory acceptance rights',
        ('D14', 'independent_correction'): 'compliance specialist independently approves correction',
        ('D14', 'locked_amendment'): 'retain locked original and linked amendment proposal',
        ('D17', 'subject_dwelling_excluded'): 'exclude subject dwelling as repayment asset',
        ('D17', 'no_universal_cutoffs'): 'No universal hard DTI maximum or residual-income minimum for general ATR.',
        ('D17', 'positive_residual_insufficient'): 'A positive residual alone is insufficient.',
        ('D15', 'measure_evidence'): 'Record amounts denominators date and independent judgment for both measures.',
        ('D15', 'repayment_source_verification'): 'Verify the repayment source for other needs separately.',
        ('D15', 'coverage_separation'): 'Do not reuse this screen for Regulation Z or HMDA coverage.',
        ('D19', 'precise_calendar_separate'): 'precise business days and calendar days separate',
        ('D19', 'no_automatic_reset'): 'no restart from rounded aggregate alone',
        ('D20', 'no_unresolved_pass'): 'true',
        ('D20', 'auditor_independent'): 'auditor separate from regulatory vote',
        ('D21', 'no_automatic_purge'): 'true',
        ('D21', 'missing_trigger_review'): 'Escalate a missing trigger or unsupported period and retain the record.',
        ('D22', 'zero_purchase_not_no_holdings'): 'No new stock purchase does not establish no prior holdings or risk disclosure.',
        ('D23', 'restricted_monitoring'): 'only existing authorized route; log access',
        ('D23', 'voluntary_response'): 'true',
        ('D23', 'no_narrative_answers'): 'true',
        ('D23', 'inquiry_context'): 'written inquiry context channel presence refusal and source per applicant',
        ('D23', 'lawful_marital_basis'): 'document lawful basis before inquiry for individual unsecured credit',
        ('D23', 'marital_terms'): 'married unmarried separated',
        ('D23', 'uncertain_inquiry_review'): 'Escalate uncertain inquiries and disputed scope without inventing an answer.',
        ('D24', 'simulator_not_safe_harbor'): 'own fictional simulator is not a safe harbor',
        ('D24', 'own_method_not_relied_on'): 'Do not rely on the institution own method for the demonstration.',
        ('D25', 'guidance_adoption_date'): '2026-01-01',
    }
    for (decision, control), expected in required.items():
        row = settings[lender_control_key(decision, control)]['rows'][0]
        if row['value'] != expected:
            raise ValueError(f'{decision}: required safeguard {control} cannot be waived')
    # The text controls record mandatory evidence and workflow duties. They
    # are not free-text switches. A future changed decision must update this
    # independently reviewed expectation as well as the registry.
    mandatory = {}
    for decision, controls in LENDER_CONTROLS.items():
        for control in controls:
            key = lender_control_key(decision, control)
            if key.startswith('lender.') and settings[key]['type'] == 'text':
                mandatory[key] = settings[key]['rows'][0]['value']
    digest = hashlib.sha256(json.dumps(mandatory, sort_keys=True, separators=(',', ':'),
                                       ensure_ascii=False).encode()).hexdigest()
    if digest != 'c625aca6c5ce3ee2cad49777fe72ac4b88d40becc45458d201665b2b56a8800b':
        raise ValueError('required lender evidence or workflow control changed')
    return True


def render_lender_register(settings, policy_path):
    """Derive the readable register and preserve each source issue's first route."""
    validate_lender_controls(settings)
    with open(policy_path, newline='', encoding='utf-8') as stream:
        issues = [row for row in csv.DictReader(stream) if row['kind'] == 'lender_seed']
    if (len(issues) != 126 or len({row['id'] for row in issues}) != 126 or
            {row['id'] for row in issues} != set(LENDER_SEED_CONTROLS)):
        raise ValueError('the 126 assigned original issue rows are required')
    for row in issues:
        decision, control = LENDER_SEED_CONTROLS[row['id']]
        if (row['decision_id'] != decision or row['key'] != lender_control_key(decision, control) or
                row['key'] not in settings or not all(row[field] for field in ('native_path', 'reader', 'disposition', 'reason'))):
            raise ValueError(f"{row['id']}: invalid lender seed mapping")
    lines = ['# Demonstration lender decisions', '',
             'This register is derived from the lending registry and frozen issue assignments.',
             'A policy value is not evidence that an event happened. Native implementation and legal review remain open.', '']
    for decision, controls in LENDER_CONTROLS.items():
        lines.extend([f'## {decision}', '', '| Control | Setting | Value | Basis | Selector | Owner | Window | Prior | Consumers | Rationale | Review |',
                      '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |'])
        for control in controls:
            key = lender_control_key(decision, control)
            item = settings[key]
            reused = LENDER_REUSED.get((decision, control))
            if (decision, control) == ('D25', 'rule_date'):
                row = next(r for r in item['rows'] if r.get('value', {}).get('origination_exclusion_before') == '2025-01-01')
            elif reused:
                row = next(r for r in item['rows'] if r['id'] == reused[1])
            else:
                row = next(r for r in item['rows'] if r['id'] == f'{decision.lower()}-{control.replace("_", "-")}')
            val = json.dumps(row.get('value', 'unknown'), ensure_ascii=False, sort_keys=True).replace('|', '\\|')
            owner = row.get('owner', 'source rule')
            rationale = row['rationale'].replace('|', '\\|')
            review = row['review'].replace('|', '\\|')
            prior = row['predecessor'] or 'none recorded'
            basis = f"{item['kind']} ({item['reference']})"
            window = f"{row['start']} to {row['end']}"
            consumers = ', '.join(item['consumers'])
            lines.append(f"| {control} | `{key}` | {val} | {basis} | {item['selector']} | {owner} | "
                         f"{window} | {prior} | {consumers} | {rationale} | {review} |")
        lines.extend(['', '| Seed | First route | Direct control | Native heading |', '| --- | --- | --- | --- |'])
        for row in issues:
            if row['decision_id'] == decision:
                heading = row['reason'].replace('|', '\\|')
                lines.append(f"| {row['id']} | {row['disposition']} | `{row['key']}` | {heading} |")
        lines.append('')
    lines.extend(['The seed-to-decision association is a planning assignment. It does not close the issue.',
                  'Specific consumer proof, missing facts and legal review remain separate.', ''])
    return '\n'.join(lines)


def check_lender_register(settings, policy_path, document_path):
    """Reject a missing or stale readable register."""
    from pathlib import Path
    try:
        actual = Path(document_path).read_text(encoding='utf-8')
    except OSError as exc:
        raise ValueError('lender register is missing') from exc
    if actual != render_lender_register(settings, policy_path):
        raise ValueError('lender register is stale')




OUTSIDE_LIVE_SITES = frozenset({
    'cbf599c0b72a5f705f3a7803fbde9a59ce61b63091fdd0cc2f5c5f0e0c091f86',
    'c5f41169540478b8455073478cd84a6894cb9a5f143c4454de7a4bd7fbfbae37',
    'b63fb4f0b3f473764a548ff259b7908b3e408faa5ec1728ba2665884b12cc633',
    '9abf4c4e97e00d8e0534efafb0c4c8765d3513708d8e35068bbf538b8a56314e',
    '5e8f9a544febab1c086671bc8ab7cab97b1c472243285dc7bc8668da683b92d0',
    '0293da7f68e9aa3a4ca78dd9e504c6517dd1b8346d8e0d905d977bd619205607',
    'c475eeeeb4c28ede9aebfa84e57220dc70b736cbf3b6fbb0dc956e01b7744933',
    '806ad6ec97f1bf97ec922149df7c04fdccc646ba1b8d468397aae8297dcd50c1',
    '129a4c96889bd7c27c253794a3a4c25220b1b984577f93486d54aaf832147526',
    '3206700b7838a51b313112e3aa3dcd0bfe5dff326a6a9147852016dc1f866c73',
    '6e75d9a02c57ac58d10da511cab42088d4b6647cffe6cfac302c770069b2a6d5',
    '91ffa079f49f6006c8740eff2cbccb1819e2280658da6e2c782c01ba561b5283',
    '7ac78fd342ac76b42d99cba1a256397d1006c62bdb13738d41db07e6ee51208b',
    'eff09b47604005153cd337b663aa18ae7c91613ed6b751a02c4fe4405170763b',
    '6b0832d1737a0d4a3963f37ceb08cb1c5797025b80e5554d67f6bcfa1c59b0a7',
    'f80d1e5ccd7a0d732caa951e44b98b1dd71fff0e87f0fcb91424390ea99e402c',
    '58e5d2e0b46d52cf493ea18bd3cd71190344fbb9e39cbf4898b5a29048d9767d',
    '837138f3d0c78760c2eb01f90e61e9b31fa415315073a197331a0782894540fa',
    '260ec69d5de7c83c73e760042f5a5bba618efadd185a64650b741c152d9a1467',
    '221abf261152ee5bcd7fffa3c1a60a25287d3c7b09125cbf4fa874bfe06f19af',
    '9de689ec8337c62908015f7f77c361ffb1238783f4f3595de2d3c45b437345fb',
    '77e46104abac1f9042f434b8ba0eed826884c77de29d528dad6c1be3d2537cf9',
    'b8737db8f6e09c103d0d306e06e6ad56b1cac535a97ed0c46045cae0d51bab04',
    'ada2ae44ac9b6dcfd67a89b7c53764612f4463e6282e66e8eb45a7d9314a6e38',
    'b6116498906ce9541531964a32408933e8ef170e5b160c48d7643d7c144d18a5',
    '343873f1420a7a12a77ad25cae3d80e24d49a240375c1614070959a6617ae40b',
})


def _review_reason(kind):
    """Name the work needed before a broad census site can be disposed."""
    if kind == 'python_comparison':
        return 'Trace the operands, units, caller and legal source; distinguish a safeguard from a configurable threshold.'
    if kind == 'python_fallback':
        return 'Trace the missing input and fallback outcome; check whether review is required.'
    if kind == 'python_literal':
        return 'Inspect the literal at its locator and its enclosing reader; identify any rule, default or algorithm role.'
    if kind in {'structured_leaf', 'csv_cell', 'source_table_column'}:
        return 'Trace the field, source, date and reader; distinguish a setting, reference datum, schema or recorded fact.'
    if kind == 'text_line':
        return 'Review the exact text and its source; identify any duty, setting, explanation or conflicting interpretation.'
    return 'Inspect the exact site and owner; decide whether it affects a setting, reference, fact or safeguard.'


def embedded_rule_candidate(row):
    """Select the exact code-site boundary from the frozen census."""
    if row['kind'] not in {'python_literal', 'python_comparison', 'python_fallback'}:
        return False
    path = row['path']
    if row['repository'] == 'los':
        return bool(re.fullmatch(r'src/los/rules/ar[^/]*\.py', path) or
                    path.startswith('src/los/deadlines/'))
    if row['repository'] == 'compliance':
        return bool(re.fullmatch(r'compliance_mcp/[^/]+/rules\.py', path))
    return False


def reconcile(candidates_path, dispositions_path, settings, source_ids=None):
    """Return counts and unreviewed IDs; reject stale or incomplete dispositions.

    Callers must decide which candidates need regulatory review. This function
    reports every unreviewed site; it does not infer a disposition from a path,
    hash, classification, or inherited label.
    """
    with open(candidates_path, newline='', encoding='utf-8') as stream:
        candidates = list(csv.DictReader(stream))
    ids = [row['site_id'] for row in candidates]
    id_set = set(ids)
    candidates_by_id = {row['site_id']: row for row in candidates}
    if len(ids) != len(id_set):
        raise ValueError('duplicate candidate site')
    with open(dispositions_path, newline='', encoding='utf-8') as stream:
        rows = list(csv.DictReader(stream))
    seen = set()
    selected = {'mapped': [], 'not_regulatory': [], 'unresolved': [], 'policy_review': []}
    for row in rows:
        site = row['site_id']
        if site in seen or site not in id_set:
            raise ValueError('duplicate or unknown disposition site')
        seen.add(site)
        if row.get('value_sha256') != candidates_by_id[site]['value_sha256']:
            raise ValueError('stale candidate value digest')
        if row['disposition'] not in {'mapped', 'unresolved', 'not_regulatory', 'policy_review'}:
            raise ValueError('invalid disposition')
        selected[row['disposition']].append(site)
        if not row['reason'] or not row['reader']:
            raise ValueError('reason and reader are required')
        if not row.get('native_path'):
            raise ValueError('native path is required')
        if row['disposition'] == 'mapped' and row['key'] not in settings:
            raise ValueError('mapped site needs an existing key')
        if row['disposition'] == 'mapped':
            sources = row.get('source', '').split('; ')
            if not sources[0] or (source_ids is not None and any(x not in source_ids for x in sources)):
                raise ValueError('mapped site needs known source IDs')
            setting = settings[row['key']]
            references = {setting['reference']} | {r['reference'] for r in setting['rows'] if 'reference' in r}
            if not set(sources) <= references:
                raise ValueError('mapped source does not support the setting')
        if row['disposition'] != 'mapped' and row['key']:
            raise ValueError('only mapped sites may name a key')
    cohorts = {}
    for site in id_set - seen:
        row = candidates_by_id[site]
        name = (row['repository'], row['path'], row['kind'], row['classification'], row['owner'])
        if name not in cohorts:
            cohorts[name] = {'name': ':'.join(name),
                             'repository': row['repository'], 'path': row['path'],
                             'kind': row['kind'], 'classification': row['classification'],
                             'owner': row['owner'],
                             'reader': 'candidate owner ' + row['owner'] + '; exact reader unverified',
                             'reason': _review_reason(row['kind']), 'sites': []}
        cohorts[name]['sites'].append(site)
    ordered = [cohorts[name] for name in sorted(cohorts)]
    for cohort in ordered:
        cohort['sites'].sort()
    return {'candidate_count': len(ids), 'reviewed_count': len(seen),
            'unreviewed': sorted(id_set - seen),
            'selected': {key: sorted(value) for key, value in selected.items()},
            'review_cohorts': ordered}


def reconcile_policy(candidates_path, regulatory_path, policy_path, dispositions_path, settings):
    """Check every frozen ID and digest without treating pending review as exclusion."""
    def rows(path):
        with open(path, newline='', encoding='utf-8') as stream:
            return list(csv.DictReader(stream))

    candidates = rows(candidates_path)
    expected = {item['site_id']: item for item in candidates}
    if len(expected) != len(candidates):
        raise ValueError('duplicate candidate site')
    regulatory = {item['site_id']: item for item in rows(regulatory_path)}
    policy = {}
    for item in rows(policy_path):
        site = item['site_id']
        if not site:
            continue
        if site in policy or site not in expected:
            raise ValueError('duplicate or unknown policy site')
        if item['value_sha256'] != expected[site]['value_sha256']:
            raise ValueError('stale policy value digest')
        if not all(item.get(key) for key in ('reader', 'native_path', 'reason', 'test', 'disposition')):
            raise ValueError('policy site lacks reader, reason or test')
        if item['key'] and item['key'] not in settings:
            raise ValueError('policy site names unknown key')
        policy[site] = item
    seen = set()
    counts = {}
    for item in rows(dispositions_path):
        site = item['site_id']
        if site in seen or site not in expected:
            raise ValueError('duplicate or unknown census disposition')
        seen.add(site)
        if item['value_sha256'] != expected[site]['value_sha256']:
            raise ValueError('stale census disposition digest')
        candidate = expected[site]
        if not all(candidate.get(key) for key in ('repository', 'path', 'locator', 'kind', 'owner')):
            raise ValueError('census site lacks owner or exact native locator')
        disposition = item['disposition']
        if disposition == 'policy_record':
            if site not in policy or item['reference'] != policy[site]['key']:
                raise ValueError('policy record is not evidenced')
        elif disposition == 'regulatory_record':
            if site not in regulatory or item['reference'] != site:
                raise ValueError('regulatory record is not evidenced')
        elif disposition == 'review_required':
            if item['reference'] or site in policy or site in regulatory:
                raise ValueError('unexplained pending disposition')
        else:
            raise ValueError('unexplained exclusion or invalid disposition')
        counts[disposition] = counts.get(disposition, 0) + 1
    if seen != set(expected):
        raise ValueError('missing census disposition')
    return counts


def validate_policy_invariants(settings, policy_path, archive_root=None):
    """Keep native safeguards and the retained committee decision clock."""
    with open(policy_path, newline='', encoding='utf-8') as stream:
        evidence = list(csv.DictReader(stream))
    controls = {row['id']: row for row in evidence if row['kind'] == 'invariant'}
    for control in ('MI-2', 'IC-2', 'IC-7', 'DL-21'):
        row = controls.get(control)
        if not row or row['disposition'] != 'code_invariant' or not all(row.get(k) for k in ('native_path', 'reader', 'reason', 'test')):
            raise ValueError('required control proof is missing')
    for key in ('control.mi2', 'control.dual_control', 'control.legal_deadlines'):
        if key in settings:
            item = settings[key]
            if item['type'] != 'boolean' or any(row['status'] != 'known' or row['value'] != 'true' for row in item['rows']):
                raise ValueError('required control cannot be disabled')
    from foundation.catalog import DOMAINS
    expected_agents = settings.get('reference.audit.native_expected_agents')
    if expected_agents is None:
        raise ValueError('native expected-domain proof is missing')
    known = [row for row in expected_agents['rows'] if row['id'] == 'reference-audit-native_expected_agents-snapshot']
    if len(known) != 1 or known[0]['status'] != 'known':
        raise ValueError('native expected-domain snapshot is missing')
    agents = [item['value'] for item in known[0]['value']]
    if len(agents) != len(DOMAINS) or set(agents) != {domain.key for domain in DOMAINS}:
        raise ValueError('required auditor domains cannot be removed')
    key = 'deadline.dl_21.row_23'
    item = settings.get(key)
    if not item or item['kind'] != 'law':
        raise ValueError('committee decision legal clock is missing')
    retained = [row for row in item['rows'] if row['id'] == 'dl_21-row-23-snapshot']
    if len(retained) != 1 or retained[0].get('value', {}).get('clock') != '30 days':
        raise ValueError('committee decision legal clock cannot be waived')
    floors = [row for row in evidence if row['kind'] == 'law_floor']
    identifiers = [row['id'] for row in floors]
    evidence_values = sorted('|'.join((row['id'], row['reader'], row['value_sha256'])) for row in floors)
    expected = 'ce4bd5c41c83f24d786f642fe52a3397372d3df5751270cc544637e5351dea18'
    if len(set(identifiers)) != len(identifiers) or hashlib.sha256('\n'.join(evidence_values).encode()).hexdigest() != expected:
        raise ValueError('retained legal row proofs are missing or changed')
    for evidence_row in floors:
        setting_key, row_id = evidence_row['id'].split('|', 1)
        setting = settings.get(setting_key)
        if setting is None:
            raise ValueError('retained legal setting is missing')
        signature = '|'.join(setting[k] for k in ('kind', 'type', 'unit', 'selector', 'scope', 'reference'))
        matching = [row for row in setting['rows'] if row['id'] == row_id]
        if signature != evidence_row['reader'] or len(matching) != 1:
            raise ValueError('retained legal selection semantics changed')
        digest = hashlib.sha256(json.dumps(matching[0], sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()
        if digest != evidence_row['value_sha256']:
            raise ValueError('retained legal row changed')
    from decimal import Decimal
    from pathlib import Path
    import yaml
    root = Path(archive_root) if archive_root else Path(policy_path).resolve().parent.parent
    index = json.loads((root / 'authorities/index.json').read_text(encoding='utf-8'))
    def pack(source_id):
        record = next((item for item in index['records'] if item.get('source', {}).get('id') == source_id), None)
        if record is None:
            raise ValueError('native source record is missing')
        raw = (root / 'authorities/objects' / record['sha256']).read_bytes()
        if hashlib.sha256(raw).hexdigest() != record['sha256']:
            raise ValueError('native source digest changed')
        return yaml.safe_load(raw)
    atr = pack('pack-atr-thresholds')
    for key, field, row_id in (
        ('reference.atr.native_dti_agreement_tolerance_points', 'dti_agreement_tolerance_points', 'policy-atr-dti-agreement-tolerance-points'),
        ('reference.atr.native_residual_agreement_tolerance_dollars', 'residual_agreement_tolerance_dollars', 'policy-atr-residual-agreement-tolerance-dollars'),
    ):
        setting = settings.get(key)
        matching = [] if setting is None else [row for row in setting['rows'] if row['id'] == row_id]
        if (setting is None or setting['kind'] != 'reference_data' or setting['reference'] != 'pack-atr-thresholds'
                or len(matching) != 1 or matching[0]['status'] != 'known'
                or matching[0]['start'] != '2026-12-09' or matching[0]['end'] != '2026-12-10'
                or Decimal(matching[0]['value']) != Decimal(str(atr[field]))):
            raise ValueError('native ATR snapshot differs from its source')
    thresholds = pack('pack-auditor-thresholds')
    if agents != thresholds['expected_agents']:
        raise ValueError('native auditor agent snapshot differs from its source')
    audit = pack('pack-auditor-audit-policy')
    lender = audit['related_facts']['lender_kind']
    expected_lender = {(f'related_facts.lender_kind.{case}.{branch}.{i}', str(value))
                       for case, branches in lender.items() if case.endswith(('.lender_kind', '.lender_is_system_institution'))
                       for branch, values in branches.items() for i, value in enumerate(values)}
    expected_regz = {(f'related_facts.regulation_z_coverage.covered_classifications.{i}', str(value))
                     for i, value in enumerate(audit['related_facts']['regulation_z_coverage']['covered_classifications'])}
    for key, expected in (('reference.audit.native_lender_kind', expected_lender),
                          ('reference.audit.native_regz_categories', expected_regz)):
        setting = settings.get(key)
        snapshot = [] if setting is None else [row for row in setting['rows'] if row['id'] == key.replace('.', '-') + '-snapshot']
        if (setting is None or setting['kind'] != 'reference_data' or setting['reference'] != 'pack-auditor-audit-policy'
                or len(snapshot) != 1 or snapshot[0]['status'] != 'known'
                or {(item['field'], item['value']) for item in snapshot[0]['value']} != expected
                or len(snapshot[0]['value']) != len(expected)):
            raise ValueError('native auditor comparison snapshot differs from its source')
    mixed = (
        ('reference.fzd.native_notice_lead_days', 'pack-fzd-thresholds', lambda raw: str(raw['notice_days_before_transaction'])),
        ('reference.hvcre.native_implementation_date', 'pack-hvcre-policy', lambda raw: str(raw['implementation_date'])),
        ('reference.trid.native_creditor_open_weekdays', 'pack-trid-thresholds', lambda raw: [{'day': day} for day in raw['records'][0]['default_creditor_open_days']]),
    )
    for key, source_id, extract in mixed:
        setting = settings.get(key)
        row_id = key.replace('.', '-') + '-snapshot'
        matching = [] if setting is None else [row for row in setting['rows'] if row['id'] == row_id]
        if (setting is None or setting['kind'] != 'reference_data' or setting['reference'] != source_id
                or len(matching) != 1 or matching[0]['status'] != 'known'
                or matching[0]['start'] != '2026-12-13' or matching[0]['end'] != '2026-12-14'
                or matching[0]['value'] != extract(pack(source_id))):
            raise ValueError('mixed native pack snapshot differs from its source')


def require_single_editable_registry(root, *, sealed_native=False):
    """Reject additional editable YAML outside plans and immutable archives."""
    import os
    from pathlib import Path
    path = Path(root)
    config = path / 'config'
    registry = config / 'lending.yaml'
    if config.is_symlink() or registry.is_symlink() or not registry.is_file():
        raise ValueError('the lending registry must be a real file')
    ignored = {'plans', 'authorities', '.github', '.git', '.venv', 'venv', 'node_modules',
               '__pycache__', '.pytest_cache', '.mypy_cache', '.ruff_cache', '.cache'}
    files = set()
    for directory, names, filenames in os.walk(path, followlinks=False):
        here = Path(directory)
        names[:] = [name for name in names if name not in ignored and not (here / name / 'pyvenv.cfg').is_file()]
        if sealed_native and here == path:
            names[:] = [name for name in names if name != 'native']
        for name in filenames:
            item = here / name
            if item.is_file() and item.suffix.lower() in {'.yaml', '.yml'}:
                files.add(item.relative_to(path).as_posix())
    if files != {'config/lending.yaml'}:
        raise ValueError('exactly one editable lending YAML is required')


def validate_reader_sources(settings):
    """Keep the four newly sourced reader snapshots and their legal scope intact."""
    import hashlib
    import json
    names = {'atr.qm.portfolio.maximum_term_months', 'atr.qm.small_creditor.transfer_count',
             'atr.qm.small_creditor.higher_priced_spread', 'llim.transition.pre_effective_commitment'}
    fields = ('key', 'kind', 'type', 'unit', 'selector', 'scope', 'reference', 'operator', 'rows')
    if not names <= set(settings):
        raise ValueError('reader legal source snapshot is missing')
    selected = [{key: settings[name].get(key) for key in fields} for name in sorted(names)]
    digest = hashlib.sha256(json.dumps(selected, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()
    if digest != '3f5b6c1f4add8189e28dccd0e191bb1b2d4139a633ea658ba1d4a1d5ed2dd684':
        raise ValueError('reader legal source snapshot changed')


def validate_reader_boundaries(candidates_path, policy_path, dispositions_path):
    """Reject omissions and drift in the independently inventoried native reader inputs.

    The 205 entries cover 113 LOS parameter values, ten annual values, one
    symbolic deadline, 45 pack aliases, and 36 field leads. The 45 pack-file
    cohorts account for 8,711 frozen fields. A file being loaded does not
    prove that each field is used. The field leads still need a call-graph
    trace. The remaining 114,188 sites stay in 4,954 review cohorts. Actor
    identity, original flood note and term, effective periods, and future
    consumer projections need separate evidence. A hold is not a legal pass.
    """
    import csv
    import hashlib
    import json
    from collections import defaultdict

    def read(path):
        with open(path, newline='', encoding='utf-8') as stream:
            return list(csv.DictReader(stream))

    candidates = {r['site_id']: r for r in read(candidates_path)}
    ledger = {r['site_id']: r for r in read(dispositions_path)}
    policy_rows = read(policy_path)
    boundaries = [r for r in policy_rows if r['kind'] == 'reader_boundary']
    policy_sites = {r['site_id']: r for r in policy_rows if r['site_id']}
    from pathlib import Path
    regulatory = {r['site_id']: r for r in read(Path(candidates_path).parent / 'regulatory.csv')}
    ids = set()
    for row in boundaries:
        try:
            group, site = row['id'].split(':', 1)
        except ValueError:
            raise ValueError('reader boundary lacks group and site') from None
        if group not in {'pack_alias', 'pack_field_lead', 'los_parameter', 'los_annual', 'los_symbolic_deadline'}:
            raise ValueError('unknown reader boundary group')
        if row['id'] in ids or site not in candidates or site not in ledger:
            raise ValueError('duplicate or missing reader site')
        ids.add(row['id'])
        if row['value_sha256'] != candidates[site]['value_sha256'] or row['value_sha256'] != ledger[site]['value_sha256']:
            raise ValueError('stale reader value digest')
        if not all(row.get(k) for k in ('native_path', 'reader', 'disposition', 'reason', 'test')):
            raise ValueError('unbound reader or unexplained exclusion')
        if ledger[site]['disposition'] not in {'policy_record', 'regulatory_record', 'review_required'}:
            raise ValueError('unsupported reader exclusion')
        status = ledger[site]['disposition']
        record = policy_sites.get(site) if status == 'policy_record' else regulatory.get(site) if status == 'regulatory_record' else None
        if status != 'review_required' and record is None:
            raise ValueError('reader site has no underlying disposition')
        expected_key = record['key'] if record else ''
        if row['key'] != expected_key:
            raise ValueError('reader target does not match its disposition')
    frozen = sorted(tuple(r[k] for k in ('id', 'value_sha256', 'native_path', 'reader', 'disposition', 'reason', 'test', 'key'))
                    for r in boundaries)
    digest = hashlib.sha256(json.dumps(frozen, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()
    if digest != '57822ff7b53c6dd83b5bd6bef10ca11242857da6b6e1e5110859a5e975f99dbd':
        raise ValueError('native reader inventory is incomplete or changed')
    pack_files = [r for r in policy_rows if r['kind'] == 'reader_pack_file']
    file_sites = defaultdict(list)
    for site, row in candidates.items():
        if row['repository'] == 'compliance':
            file_sites[row['path']].append((site, row['value_sha256']))
    for row in pack_files:
        sites = sorted(file_sites[row['native_path']])
        digest = hashlib.sha256(json.dumps(sites, separators=(',', ':')).encode()).hexdigest()
        if not sites or row['value_sha256'] != digest:
            raise ValueError('pack field cohort is missing or stale')
    packed = sorted(tuple(r[k] for k in ('id', 'value_sha256', 'native_path', 'reader', 'disposition', 'reason', 'test'))
                    for r in pack_files)
    digest = hashlib.sha256(json.dumps(packed, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()
    if digest != '8487328aa4a6b38e395725b7cfb4907e8ac55474e274cb7fef097466d0925930':
        raise ValueError('pack field cohort inventory is incomplete or changed')
    # Review cohorts account for every remaining held site without classifying
    # its meaning. The native path and owner are copied from the frozen census.
    pending = {site for site, row in ledger.items() if row['disposition'] == 'review_required'}
    groups = defaultdict(list)
    for site in pending:
        row = candidates[site]
        group = (row['repository'], row['path'], row['kind'], row['owner'])
        groups[group].append((site, row['value_sha256']))
    cohorts = [r for r in policy_rows if r['kind'] == 'reader_review_cohort']
    by_id = {r['id']: r for r in cohorts}
    if len(cohorts) != len(by_id) or len(by_id) != len(groups):
        raise ValueError('reader review cohort is missing or duplicated')
    for (repo, path, kind, owner), sites in groups.items():
        group = (repo, path, kind, owner)
        identity = hashlib.sha256(json.dumps(group, separators=(',', ':')).encode()).hexdigest()
        expected_digest = hashlib.sha256(json.dumps(sorted(sites), separators=(',', ':')).encode()).hexdigest()
        row = by_id.get(identity)
        expected_reason = (f'{len(sites)} {kind} sites owned by {owner}. Per-site setting role, consumer, source '
                           'and event evidence remain unverified; hold for review.')
        if (not row or row['value_sha256'] != expected_digest or row['native_path'] != repo + '/' + path
                or row['reader'] != owner + '; exact reader remains unverified'
                or row['disposition'] != 'review_required' or row['reason'] != expected_reason
                or row['test'] != 'reader-review-cohort-integrity'):
            raise ValueError('reader review cohort is stale or unexplained')
    return len(boundaries)


def load_policy_registry(root, source_ids, decision_ids, *, sealed_native=False):
    """Load the sole release input after policy and census integrity checks."""
    from pathlib import Path
    from foundation.settings import load_registry
    root = Path(root)
    require_single_editable_registry(root, sealed_native=sealed_native)
    registry = load_registry(root / 'config/lending.yaml', source_ids, decision_ids)
    validate_policy_invariants(registry.settings, root / 'inventory/policy.csv')
    validate_lender_controls(registry.settings)
    validate_reader_sources(registry.settings)
    reconcile_policy(root / 'inventory/candidates.csv', root / 'inventory/regulatory.csv',
                     root / 'inventory/policy.csv', root / 'inventory/dispositions.csv', registry.settings)
    validate_reader_boundaries(root / 'inventory/candidates.csv', root / 'inventory/policy.csv',
                               root / 'inventory/dispositions.csv')
    render_lender_register(registry.settings, root / 'inventory/policy.csv')
    return registry
