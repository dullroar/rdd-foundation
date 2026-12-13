"""Offline tests of lender settings and the derived register."""
import csv
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import yaml

from foundation.reconcile import (LENDER_CONTROLS, check_lender_register, lender_control_key,
                                  load_policy_registry, render_lender_register, validate_lender_controls)
from foundation.settings import load_registry, RegistryError
import test_policy

ROOT = Path(__file__).resolve().parents[1]
ISSUES = ROOT / 'plans/archive/rdd-foundation/reference/issues.csv'


def evaluate_lender_example(registry, decision, day, facts):
    """Synthetic fixture only; this is not consumer behavior."""
    def value(control):
        key = lender_control_key(decision, control)
        item = registry.settings[key]
        result = registry.lookup(key, item['selector'], day, item['scope'])
        return result.get('value') if result['status'] == 'known' else None
    if decision == 'D01':
        target = value('decision_target_days')
        if target is None or 'elapsed_days' not in facts or 'dispatch_same_day' not in facts:
            return {'status': 'review_required'}
        return {'status': 'satisfied' if facts['elapsed_days'] <= int(target) and facts['dispatch_same_day'] else 'policy_exception'}
    if decision == 'D07':
        limit, votes, ownership = (value(n) for n in ('natural_person_limit', 'control_votes', 'material_owner'))
        if None in (limit, votes, ownership) or facts.get('complete') is not True or 'active_producer' not in facts:
            return {'status': 'review_required'}
        result = (1 <= facts['persons'] <= int(limit) and Decimal(facts['votes']) > Decimal(votes)
                  and Decimal(facts['ownership']) >= Decimal(ownership) and facts['active_producer'] is True)
        return {'status': 'satisfied' if result else 'policy_exception'}
    if decision == 'D16':
        base, warning = value('dated_base'), value('internal_warning')
        if base is None or warning is None or facts.get('reconciled') is not True or 'exposure' not in facts:
            return {'status': 'review_required'}
        return {'status': 'warning' if Decimal(facts['exposure']) > Decimal(base) * Decimal(warning) / 100 else 'within_internal_warning'}
    left, right = facts.get('left', {}), facts.get('right', {})
    names = ('request', 'subject', 'measure', 'event', 'version', 'source')
    if any(not left.get(n) or not right.get(n) for n in names) or 'value' not in left or 'value' not in right:
        return {'status': 'review_required'}
    if any(left[n] != right[n] for n in names):
        return {'status': 'not_comparable'}
    return {'status': 'satisfied' if left['value'] == right['value'] else 'policy_exception'}


class LenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test_policy.PolicyTests.setUpClass()
        cls.registry = test_policy.PolicyTests.registry
        cls.sources = test_policy.PolicyTests.sources
        cls.decisions = test_policy.PolicyTests.decisions

    def load(self, data):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'lending.yaml'
            path.write_text(yaml.safe_dump(data, sort_keys=False), encoding='utf-8')
            return load_registry(path, self.sources, self.decisions)

    def test_expected_controls_and_owner(self):
        self.assertEqual(len(LENDER_CONTROLS), 25)
        self.assertTrue(validate_lender_controls(self.registry.settings))
        for decision, controls in LENDER_CONTROLS.items():
            for control in controls:
                key = lender_control_key(decision, control)
                self.assertIn(key, self.registry.settings)
                if (decision, control) == ('D25', 'rule_date'):
                    continue
                altered = deepcopy(self.registry.settings)
                row = next(r for r in altered[key]['rows'] if decision in r.get('decisions', []))
                row.pop('owner')
                row.pop('decisions')
                with self.subTest(decision=decision, control=control), self.assertRaises(ValueError):
                    validate_lender_controls(altered)

    def test_unknown_owner_and_disabled_safeguard_fail(self):
        for key in ('lender.d04.withdrawal_suppression', 'lender.d23.restricted_monitoring',
                    'lender.d20.no_unresolved_pass', 'lender.d21.no_automatic_purge',
                    'lender.d09.independent_exception_support', 'lender.d17.signed_ability_finding',
                    'lender.d25.date_scope_review', 'lender.d08.material_review', 'lender.d24.permitted_source'):
            altered = deepcopy(self.registry.settings)
            altered[key]['rows'][0]['value'] = 'disabled'
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_lender_controls(altered)
        altered = deepcopy(self.registry.settings)
        altered['lender.d07.material_owner']['rows'][0]['owner'] = 'unknown'
        with self.assertRaises(ValueError):
            validate_lender_controls(altered)

    def test_selector_and_units_cannot_change(self):
        for key, field, bad in (
            ('lender.d04.withdrawal_suppression', 'selector', 'event_date'),
            ('policy.native.ybs_young_max_age', 'selector', 'review_date'),
            ('policy.native.ybs_young_max_age', 'operator', 'lt'),
            ('lender.d10.rate_set_limit', 'selector', 'consummation_date'),
            ('lender.d10.consummation_principal', 'selector', 'rate_set_date'),
            ('lender.d14.action_date_originator', 'selector', 'receipt_date'),
            ('policy.native.lending_limit_base', 'selector', 'review_date'),
            ('lender.d19.precise_calendar_separate', 'selector', 'receipt_date'),
            ('lender.d17.dti_tolerance', 'unit', 'percent'),
        ):
            altered = deepcopy(self.registry.settings)
            altered[key][field] = bad
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_lender_controls(altered)

    def test_release_input_rejects_missing_owner(self):
        altered = deepcopy(self.registry.settings)
        row = altered['lender.d07.material_owner']['rows'][0]
        del row['owner']
        del row['decisions']
        with patch('foundation.settings.load_registry', return_value=SimpleNamespace(settings=altered)):
            with self.assertRaisesRegex(ValueError, 'owner'):
                load_policy_registry(ROOT, self.sources, self.decisions)

    def test_prospective_windows_and_unsafe_mutations(self):
        for decision, controls in LENDER_CONTROLS.items():
            for control in controls:
                key = lender_control_key(decision, control)
                if not key.startswith('lender.') or (decision, control) == ('D25', 'guidance_adoption_date'):
                    continue
                item = self.registry.settings[key]
                with self.subTest(key=key):
                    self.assertEqual(self.registry.lookup(key, item['selector'], '2027-03-02', item['scope'])['status'], 'review_required')
                    self.assertEqual(self.registry.lookup(key, item['selector'], '2027-03-03', item['scope'])['status'], 'known')
                    self.assertEqual(self.registry.lookup(key, item['selector'], '2027-03-03', 'wrong_scope')['status'], 'review_required')
        for key, value in (('lender.d07.material_owner', '9.99'),
                           ('lender.d07.natural_person_limit', '6'),
                           ('lender.d17.dti_tolerance', '0.06'),
                           ('lender.d21.committee_disposition_years', '6')):
            altered = deepcopy(self.registry.settings)
            altered[key]['rows'][0]['value'] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_lender_controls(altered)

    def test_bad_schema_and_seed_link_rejected(self):
        data = self.registry.data
        row = next(s for s in data['settings'] if s['key'] == 'lender.d07.material_owner')['rows'][0]
        row['owner'] = ' '
        with self.assertRaises(RegistryError):
            self.load(data)
        with (ROOT / 'inventory/policy.csv').open(newline='', encoding='utf-8') as stream:
            reader = csv.DictReader(stream)
            fields, rows = reader.fieldnames, list(reader)
        target = next(row for row in rows if row['kind'] == 'lender_seed' and row['id'] == 'YBS-003')
        target['key'] = 'lender.d07.complete_owners'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'policy.csv'
            with path.open('w', newline='', encoding='utf-8') as stream:
                writer = csv.DictWriter(stream, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)
            with self.assertRaises(ValueError):
                render_lender_register(self.registry.settings, path)

    def test_adoption_and_entity_screen(self):
        base = {'persons': 5, 'votes': '51', 'ownership': '10', 'complete': True, 'active_producer': True}
        run = lambda day, facts: evaluate_lender_example(self.registry, 'D07', day, facts)['status']
        self.assertEqual(run('2027-03-02', base), 'review_required')
        self.assertEqual(run('2027-03-03', base), 'satisfied')
        self.assertEqual(run('2027-03-03', dict(base, ownership='9.99')), 'policy_exception')
        self.assertEqual(run('2027-03-03', dict(base, votes='50')), 'policy_exception')
        self.assertEqual(run('2027-03-03', dict(base, active_producer=False)), 'policy_exception')
        self.assertEqual(run('2027-03-03', dict(base, persons=0)), 'policy_exception')
        self.assertEqual(run('2027-03-03', dict(base, complete=False)), 'review_required')
        changed = self.registry.data
        item = next(s for s in changed['settings'] if s['key'] == 'lender.d07.material_owner')
        self.assertEqual(set(item['consumers']), {'los', 'compliance'})
        item['rows'][0]['value'] = '11'
        other = self.load(changed)
        validate_lender_controls(other.settings)
        self.assertEqual(evaluate_lender_example(other, 'D07', '2027-03-03', base)['status'], 'policy_exception')

    def test_exposure_warning_and_evidence(self):
        run = lambda amount, **extra: evaluate_lender_example(self.registry, 'D16', '2027-03-03',
                                                              dict(exposure=amount, **extra))['status']
        self.assertEqual(run('20000000', reconciled=True), 'within_internal_warning')
        self.assertEqual(run('20000000.01', reconciled=True), 'warning')
        self.assertEqual(run('20000000'), 'review_required')
        self.assertEqual(evaluate_lender_example(self.registry, 'D16', '2027-04-01',
                                                 {'exposure': '1', 'reconciled': True})['status'], 'review_required')

    def test_notice_and_noncomparable(self):
        test = lambda facts: evaluate_lender_example(self.registry, 'D01', '2027-03-03', facts)['status']
        self.assertEqual(test({'elapsed_days': 5, 'dispatch_same_day': True}), 'satisfied')
        self.assertEqual(test({'elapsed_days': 5, 'dispatch_same_day': False}), 'policy_exception')
        self.assertEqual(test({'elapsed_days': 5}), 'review_required')
        fact = dict(request='request', subject='subject', measure='principal', event='approval',
                    version='v1', source='source', value='400000')
        run = lambda left, right: evaluate_lender_example(self.registry, 'D20', '2027-03-03',
                                                           {'left': left, 'right': right})['status']
        self.assertEqual(run(fact, dict(fact)), 'satisfied')
        self.assertEqual(run(fact, dict(fact, value='425000')), 'policy_exception')
        self.assertEqual(run(fact, dict(fact, event='request')), 'not_comparable')
        self.assertEqual(run(fact, {}), 'review_required')

    def test_withdrawal_exception_and_locked_correction_examples(self):
        def lookup(key, day='2027-03-03'):
            setting = self.registry.settings[key]
            return self.registry.lookup(key, setting['selector'], day, setting['scope'])
        suppression = lookup('lender.d04.withdrawal_suppression')
        self.assertEqual(suppression['value'], 'immediate on receipt')
        def delivery(receipt, sent):
            if receipt is None or sent is None:
                return 'review_required'
            return 'policy_exception' if sent >= receipt else 'permitted_before_withdrawal'
        self.assertEqual(delivery(10, 9), 'permitted_before_withdrawal')
        self.assertEqual(delivery(10, 11), 'policy_exception')
        self.assertEqual(delivery(10, None), 'review_required')
        default = lookup('lender.d09.default_exemption')
        self.assertEqual(default['value'], 'no default claim')
        def exception(selected, support, independent):
            if not selected:
                return 'no_claim'
            if support is None or independent is None:
                return 'review_required'
            return 'supported_claim' if support and independent else 'unsupported_claim'
        self.assertEqual(exception(False, None, None), 'no_claim')
        self.assertEqual(exception(True, True, True), 'supported_claim')
        self.assertEqual(exception(True, True, None), 'review_required')
        self.assertIn('locked original', lookup('lender.d14.locked_amendment')['value'])
        def correction(locked, approved):
            if approved is None:
                return 'review_required'
            if not approved:
                return 'not_approved'
            return 'linked_amendment' if locked else 'recompute_open'
        self.assertEqual(correction(False, True), 'recompute_open')
        self.assertEqual(correction(True, True), 'linked_amendment')
        self.assertEqual(correction(True, None), 'review_required')

    def test_each_decision_has_fact_bound_contract_examples(self):
        # These are independent, local contract examples. They are not native
        # application evaluations and cannot establish an event as fact.
        cases = {
            'D01': ('decision_target_days', {'days': 15}, {'days': 16}, lambda f, v: f['days'] <= int(v)),
            'D02': ('each_borrower_courtesy', {'borrowers': 2, 'sent': 2}, {'borrowers': 2, 'sent': 1}, lambda f, v: 'each borrower' in v and f['sent'] == f['borrowers']),
            'D03': ('separate_amounts', {'requested': 425000, 'approved': 400000}, {'requested': 400000, 'approved': 400000}, lambda f, v: 'separately' in v and f['requested'] > f['approved']),
            'D04': ('withdrawal_suppression', {'receipt': 10, 'send': 9}, {'receipt': 10, 'send': 11}, lambda f, v: v == 'immediate on receipt' and f['send'] < f['receipt']),
            'D05': ('each_peer_notice_concurrence', {'peers': 2, 'documented': 2}, {'peers': 2, 'documented': 1}, lambda f, v: 'each applicable' in v and f['peers'] == f['documented']),
            'D06': ('small_income', {'income': '349999.99'}, {'income': '350000'}, lambda f, v: Decimal(f['income']) < Decimal(v)),
            'D07': ('material_owner', {'ownership': '10'}, {'ownership': '9.99'}, lambda f, v: Decimal(f['ownership']) >= Decimal(v)),
            'D08': ('assigned_independent_evaluator', {'assigned': True, 'independent': True}, {'assigned': False, 'independent': True}, lambda f, v: 'independent' in v and f['assigned'] and f['independent']),
            'D09': ('independent_exception_support', {'support': True, 'independent': True}, {'support': True, 'independent': False}, lambda f, v: 'independently reviewed' in v and f['support'] and f['independent']),
            'D10': ('verified_sources', {'verified': True, 'arbitrary': False}, {'verified': False, 'arbitrary': True}, lambda f, v: 'verified' in v and f['verified'] and not f['arbitrary']),
            'D11': ('notice_lead_days', {'days': 10}, {'days': 9}, lambda f, v: f['days'] >= int(v)),
            'D12': ('building_contents_allocations', {'building': True, 'contents': True}, {'building': True, 'contents': False}, lambda f, v: 'separate' in v and f['building'] and f['contents']),
            'D13': ('institution_year_job', {'jobs': 1}, {'jobs': 2}, lambda f, v: 'once per institution-year' in v and f['jobs'] == 1),
            'D14': ('locked_amendment', {'locked': True, 'original_retained': True}, {'locked': True, 'original_retained': False}, lambda f, v: 'retain locked original' in v and f['locked'] and f['original_retained']),
            'D15': ('request_proceeds_screen', {'proceeds': '50.01'}, {'proceeds': '50'}, lambda f, v: 'more than 50' in v and Decimal(f['proceeds']) > 50),
            'D16': ('internal_warning', {'base': '200000000', 'exposure': '20000000'}, {'base': '200000000', 'exposure': '20000000.01'}, lambda f, v: Decimal(f['exposure']) <= Decimal(f['base']) * Decimal(v) / 100),
            'D17': ('dti_tolerance', {'difference': '0.05'}, {'difference': '0.051'}, lambda f, v: Decimal(f['difference']) <= Decimal(v)),
            'D18': ('each_consumer_delivery', {'consumers': 2, 'deliveries': 2}, {'consumers': 2, 'deliveries': 1}, lambda f, v: 'each consumer' in v and f['consumers'] == f['deliveries']),
            'D19': ('precise_calendar_separate', {'clock': 'precise'}, {'clock': 'creditor_open'}, lambda f, v: 'separate' in v and f['clock'] == 'precise'),
            'D20': ('no_unresolved_pass', {'status': 'review_required'}, {'status': 'pass'}, lambda f, v: v == 'true' and f['status'] == 'review_required'),
            'D21': ('no_automatic_purge', {'held': True, 'purge': False}, {'held': True, 'purge': True}, lambda f, v: v == 'true' and f['held'] and not f['purge']),
            'D22': ('cent_reconciliation', {'charged': 101, 'allocated': 101}, {'charged': 101, 'allocated': 100}, lambda f, v: 'reconcile cents' in v and f['charged'] == f['allocated']),
            'D23': ('no_narrative_answers', {'contains_monitoring': False}, {'contains_monitoring': True}, lambda f, v: v == 'true' and not f['contains_monitoring']),
            'D24': ('simulator_not_safe_harbor', {'method': 'fictional', 'claimed': False}, {'method': 'fictional', 'claimed': True}, lambda f, v: 'not a safe harbor' in v and f['method'] == 'fictional' and not f['claimed']),
            'D25': ('date_scope_review', {'disputed': True, 'review': True}, {'disputed': True, 'review': False}, lambda f, v: 'review' in v and f['disputed'] and f['review']),
        }
        self.assertEqual(set(cases), set(LENDER_CONTROLS))
        for decision, (control, ordinary, changed, predicate) in cases.items():
            key = lender_control_key(decision, control)
            setting = self.registry.settings[key]
            result = self.registry.lookup(key, setting['selector'], '2027-03-03', setting['scope'])
            with self.subTest(decision=decision):
                self.assertEqual(result['status'], 'known')
                def assess(facts):
                    if not set(ordinary) <= set(facts):
                        return 'review_required'
                    return 'matched_example' if predicate(facts, result['value']) else 'different_or_unsatisfied'
                self.assertEqual(assess(ordinary), 'matched_example')
                self.assertEqual(assess(changed), 'different_or_unsatisfied')
                missing = dict(ordinary)
                missing.pop(next(iter(missing)))
                self.assertEqual(assess(missing), 'review_required')

    def test_reused_dates_and_register(self):
        key = 'policy.native.hpml_small_creditor_escrow_exempt'
        scope = 'native_parameter.hpml_small_creditor_escrow_exempt'
        self.assertEqual(self.registry.lookup(key, 'consummation_date', '2026-12-31', scope)['value'], 'true')
        self.assertEqual(self.registry.lookup(key, 'consummation_date', '2027-03-02', scope)['status'], 'review_required')
        text = render_lender_register(self.registry.settings, ROOT / 'inventory/policy.csv')
        self.assertEqual((ROOT / 'docs/lender.md').read_text(encoding='utf-8'), text)
        with tempfile.TemporaryDirectory() as directory:
            document = Path(directory) / 'lender.md'
            document.write_text(text, encoding='utf-8')
            check_lender_register(self.registry.settings, ROOT / 'inventory/policy.csv', document)
            document.write_text(text + 'stale\n', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'stale'):
                check_lender_register(self.registry.settings, ROOT / 'inventory/policy.csv', document)
        with ISSUES.open(newline='', encoding='utf-8') as stream:
            issues = [row for row in csv.DictReader(stream) if row['lender_decision']]
        self.assertEqual(len(issues), 126)
        self.assertTrue(all(row['seed_id'] in text and row['first_action'] in text for row in issues))
        with (ROOT / 'inventory/policy.csv').open(newline='', encoding='utf-8') as stream:
            links = {row['id']: row for row in csv.DictReader(stream) if row['kind'] == 'lender_seed'}
        self.assertEqual(set(links), {row['seed_id'] for row in issues})
        for item in issues:
            link = links[item['seed_id']]
            self.assertEqual((link['decision_id'], link['disposition'], link['reader'], link['native_path'], link['reason']),
                             (item['lender_decision'], item['first_action'], item['repository'], item['pinned_issue'], item['heading_or_file_id']))

    def test_hvcre_rule_and_guidance_keep_separate_supported_windows(self):
        legal = self.registry.settings['hvcre.definition.conditions']
        for day in ('2024-12-31', '2025-01-01', '2025-01-02'):
            result = self.registry.lookup(legal['key'], legal['selector'], day, legal['scope'])
            self.assertEqual(result['status'], 'review_required')
        snapshot = self.registry.lookup(legal['key'], legal['selector'], '2026-10-07', legal['scope'])
        self.assertEqual(snapshot['value']['origination_exclusion_before'], '2025-01-01')
        adopted = self.registry.settings['lender.d25.guidance_adoption_date']
        for day, status in (('2025-12-31', 'review_required'), ('2026-01-01', 'known'), ('2026-01-02', 'known')):
            self.assertEqual(self.registry.lookup(adopted['key'], adopted['selector'], day, adopted['scope'])['status'], status)
        selected = self.registry.lookup(adopted['key'], adopted['selector'], '2026-01-01', adopted['scope'])
        self.assertLess('2025-06-01', selected['value'])
        review = self.registry.settings['lender.d25.date_scope_review']['rows'][0]['value']
        self.assertIn('review', review)


if __name__ == '__main__':
    unittest.main()
