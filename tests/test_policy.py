"""Offline checks for the shared policy inventory and its safeguards."""

from copy import deepcopy
from decimal import Decimal
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml

from foundation.reconcile import load_policy_registry, reconcile_policy, require_single_editable_registry, validate_policy_invariants
from foundation.settings import load_registry, RegistryError


ROOT = Path(__file__).resolve().parents[1]


class PolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        index = json.loads((ROOT / 'authorities/index.json').read_text())
        cls.sources = {item['request_id'] for item in index['requests'] if item['status'] == 'acquired'}
        cls.sources.update(item['source']['id'] for item in index['records'] if item.get('source', {}).get('id'))
        cls.decisions = set(json.loads((ROOT / 'inventory/baseline.json').read_text())['decision_hashes'])
        cls.decisions.update(f'D{i:02d}' for i in range(1, 26))
        cls.registry = load_policy_registry(ROOT, cls.sources, cls.decisions)
        with (ROOT / 'inventory/policy.csv').open(newline='', encoding='utf-8') as stream:
            cls.policy = list(csv.DictReader(stream))

    def load_copy(self, data):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'lending.yaml'
            path.write_text(yaml.safe_dump(data, sort_keys=False), encoding='utf-8')
            return load_registry(path, self.sources, self.decisions)

    def test_native_decisions_have_explicit_dispositions(self):
        native = {item['id'] for item in self.policy if item['kind'] == 'native_decision'}
        baseline = set(json.loads((ROOT / 'inventory/baseline.json').read_text())['decision_hashes'])
        self.assertEqual(native, baseline)
        for name in ('lending_limit_base', 'scorecard_max_amount', 'flood_notice_lead_days', 'retention_policy_years_after_payoff'):
            row = next(item for item in self.policy if item['kind'] == 'native_parameter' and item['id'] == name)
            self.assertTrue(row['reader'] and row['reason'] and row['test'])
            self.assertIn(row['key'], self.registry.settings)
        unbound = next(item for item in self.policy if item['id'] == 'stock_requirement_cap')
        self.assertEqual(unbound['disposition'], 'unbound')
        self.assertIn('No demonstrated parameter read', unbound['reason'])

    def test_census_ids_and_digests_are_accounted(self):
        counts = reconcile_policy(ROOT / 'inventory/candidates.csv', ROOT / 'inventory/regulatory.csv',
                                  ROOT / 'inventory/policy.csv', ROOT / 'inventory/dispositions.csv',
                                  self.registry.settings)
        self.assertEqual(sum(counts.values()), 146528)
        self.assertGreater(counts['review_required'], 0)
        self.assertGreater(counts['regulatory_record'], 0)
        self.assertGreater(counts['policy_record'], 0)

    def test_structural_site_evidence_is_scoped(self):
        structural = [row for row in self.policy if row['kind'] == 'structural_site']
        self.assertGreater(len(structural), 3000)
        self.assertEqual({row['disposition'] for row in structural},
                         {'csv_header_structure', 'immutable_source_column', 'json_schema_structure'})
        for row in structural:
            self.assertIn('File SHA256: ', row['reason'])
            self.assertIn('locator: ', row['reason'])
            self.assertFalse(row['key'])
        source = next(row for row in structural if 'YieldTableAdjustable.CSV' in row['native_path'])
        self.assertIn('not selection of rows', source['reason'])
        schema = next(row for row in structural if row['disposition'] == 'json_schema_structure')
        self.assertIn('does not authorize weakening', schema['reason'])

    def test_trid_legal_bindings_keep_separate_clocks(self):
        expected = {'records.0.cd_business_days_before_consummation': 'deadline.dl_05.row_6',
                    'records.0.refund_calendar_days_after_consummation': 'deadline.dl_07a.row_8'}
        for field, key in expected.items():
            row = next(r for r in self.policy if r['kind'] == 'pack_site' and r['id'] == field)
            self.assertEqual(row['key'], key)
            self.assertEqual(row['disposition'], 'native_binding_review')
            self.assertIn('inclusive due day', row['reason'])
            self.assertEqual(self.registry.lookup(key, 'event_date', '2026-10-07', 'native_deadline')['status'], 'known')
            self.assertEqual(self.registry.lookup(key, 'event_date', '2026-10-08', 'native_deadline')['status'], 'review_required')
        cd = next(r for r in self.policy if r['kind'] == 'pack_site' and r['id'] == 'records.0.cd_business_days_before_consummation')
        self.assertIn('deadline.dl_06.row_7', cd['reason'])
        self.assertIn('qualifying correction', cd['reason'])
        cure = self.registry.settings['deadline.dl_07a.row_8']['rows'][0]['value']
        self.assertIn('Refund excess', cure['condition'])
        self.assertIn('correction', cure['condition'])

    def test_census_rejects_stale_or_unexplained_exclusion(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def write(name, fields, records):
                path = root / name
                with path.open('w', newline='', encoding='utf-8') as stream:
                    writer = csv.DictWriter(stream, fieldnames=fields)
                    writer.writeheader()
                    writer.writerows(records)
                return path
            candidate = {'site_id': 'sample', 'value_sha256': 'abc', 'repository': 'los', 'path': 'reader.py',
                         'locator': 'L1:C0', 'kind': 'python_literal', 'owner': 'reader'}
            candidates = write('candidates.csv', list(candidate), [candidate])
            regulatory = write('regulatory.csv', ['site_id'], [])
            policy = write('policy.csv', ['site_id'], [])
            item = {'site_id': 'sample', 'value_sha256': 'abc', 'disposition': 'review_required', 'reference': ''}
            dispositions = write('dispositions.csv', list(item), [item])
            self.assertEqual(reconcile_policy(candidates, regulatory, policy, dispositions, {}), {'review_required': 1})
            for key, value in (('value_sha256', 'changed'), ('disposition', 'not_regulatory')):
                altered = dict(item, **{key: value})
                write('dispositions.csv', list(item), [altered])
                with self.subTest(key=key), self.assertRaises(ValueError):
                    reconcile_policy(candidates, regulatory, policy, dispositions, {})

    def test_temporal_scope_and_unknowns(self):
        base = 'policy.native.lending_limit_base'
        get = lambda day: self.registry.lookup(base, 'event_date', day, 'native_parameter.lending_limit_base')
        self.assertEqual(get('2027-02-28')['status'], 'review_required')
        self.assertEqual(get('2027-03-03')['value'], '200000000.00')
        self.assertEqual(get('2027-04-01')['status'], 'review_required')
        key = 'policy.native.hpml_small_creditor_escrow_exempt'
        self.assertEqual(self.registry.lookup(key, 'consummation_date', '2026-12-31', 'native_parameter.hpml_small_creditor_escrow_exempt')['value'], 'true')
        self.assertEqual(self.registry.lookup(key, 'consummation_date', '2027-01-01', 'native_parameter.hpml_small_creditor_escrow_exempt')['status'], 'review_required')
        self.assertEqual(self.registry.lookup(base, 'review_date', '2027-03-03', 'native_parameter.lending_limit_base')['status'], 'review_required')

    def test_native_tables_are_dated_snapshots_not_grants(self):
        territory = self.registry.lookup('policy.native.chartered_territory', 'effective_date', '2026-12-13', 'native_parameter.chartered_territory')
        self.assertEqual(len(territory['value']), 25)
        self.assertEqual(self.registry.lookup('policy.native.chartered_territory', 'effective_date', '2026-12-14', 'native_parameter.chartered_territory')['status'], 'review_required')
        roles = self.registry.lookup('policy.native.role_catalog', 'recorded_date', '2026-12-13', 'native_role_catalog')
        self.assertIn('examiner', {row['role'] for row in roles['value']})
        self.assertEqual(next(row for row in roles['value'] if row['role'] == 'examiner')['read_only'], 'Y')
        self.assertEqual(self.registry.lookup('policy.native.role_catalog', 'recorded_date', '2026-12-14', 'native_role_catalog')['status'], 'review_required')
        delegation = next(row for row in self.policy if row['id'] == 'delegations')
        self.assertEqual(delegation['disposition'], 'partial')
        self.assertIn('actor-scoped', delegation['reason'])
        tiers = self.registry.lookup('policy.native.role_wide_delegations', 'recorded_date', '2026-12-13', 'native_role_wide_delegation_snapshot')['value']
        self.assertEqual([(r['delegation_id'], r['max_exposure'], r['weakest_risk_rating']) for r in tiers],
                         [('DEL-LO', '250000.00', '6'), ('DEL-UW', '1000000.00', '8')])
        self.assertTrue(all(r['actor_scope'] == 'role_wide' and r['can_approve_exceptions'] == 'false' for r in tiers))
        anchors = self.registry.lookup('policy.native.retention_class_anchors', 'recorded_date', '2026-12-13', 'native_policy_retention_class_snapshot')['value']
        self.assertEqual({r['record_type']: r['runtime_anchor'] for r in anchors},
                         {'credit_review_file': 'committee_decision_made', 'appraisal_exemption': 'loan_ownership_ended', 'origination_snapshot': 'loan_ownership_ended'})
        closures = self.registry.lookup('policy.native.office_closures', 'recorded_date', '2026-12-13', 'native_office_closure_snapshot')
        self.assertEqual(closures['value'], [])
        self.assertEqual(self.registry.lookup('policy.native.office_closures', 'recorded_date', '2026-12-14', 'native_office_closure_snapshot')['status'], 'review_required')

    def test_historical_auditor_and_atr_values_match_archived_pack(self):
        index = json.loads((ROOT / 'authorities/index.json').read_text())
        def source(source_id):
            record = next(item for item in index['records'] if item.get('source', {}).get('id') == source_id)
            raw = (ROOT / 'authorities/objects' / record['sha256']).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), record['sha256'])
            return yaml.safe_load(raw)
        for source_id, path in (('pack-auditor-audit-policy', 'compliance_mcp/auditor/pack/audit-policy.yaml:'),
                                ('institution-ybs-pilot-policy', 'compliance_mcp/ybs/pack/entity_policy.yaml:'),
                                ('pack-trid-calendar', 'compliance_mcp/trid/pack/calendar.yaml:')):
            source(source_id)
            replay = [r for r in self.policy if r['kind'] == 'pack_site' and r['native_path'].startswith(path) and r['disposition'] == 'immutable_reference']
            self.assertTrue(replay)
            self.assertTrue(all(source_id in r['reason'] and 'not an institution adoption' in r['reason'] for r in replay))
        atr = source('pack-atr-thresholds')
        ybs = source('institution-ybs-pilot-thresholds')['records'][0]
        for native, key, operator in (('young_age_limit', 'policy.native.ybs_young_max_age', 'le'),
                                      ('beginning_years_limit', 'policy.native.ybs_beginning_max_years', 'le'),
                                      ('small_farmer_income_limit', 'policy.native.ybs_small_max_income', 'lt')):
            setting = self.registry.settings[key]
            self.assertEqual(Decimal(setting['rows'][0]['value']), Decimal(str(ybs[native])))
            self.assertEqual(setting['operator'], operator)
        for field, key in (('dti_agreement_tolerance_points', 'reference.atr.native_dti_agreement_tolerance_points'),
                           ('residual_agreement_tolerance_dollars', 'reference.atr.native_residual_agreement_tolerance_dollars')):
            row = self.registry.lookup(key, 'review_date', '2026-12-09', 'native_pack_atr_reconciliation')
            self.assertEqual(Decimal(row['value']), Decimal(str(atr[field])))
            self.assertEqual(self.registry.lookup(key, 'review_date', '2026-12-10', 'native_pack_atr_reconciliation')['status'], 'review_required')
        for key, source_id, scope in (
            ('reference.audit.native_expected_agents', 'pack-auditor-thresholds', 'native_expected_agents'),
            ('reference.audit.native_lender_kind', 'pack-auditor-audit-policy', 'native_auditor_lender_kind'),
            ('reference.audit.native_regz_categories', 'pack-auditor-audit-policy', 'native_auditor_regz_categories'),
        ):
            native = source(source_id)
            result = self.registry.lookup(key, 'recorded_date', '2026-12-13', scope)
            for entry in result['value']:
                value = native
                parts = entry['field'].split('.')
                while parts:
                    if isinstance(value, list):
                        value = value[int(parts.pop(0))]
                    else:
                        size = next(i for i in range(len(parts), 0, -1) if '.'.join(parts[:i]) in value)
                        value = value['.'.join(parts[:size])]
                        del parts[:size]
                self.assertEqual(str(value), entry['value'])
            self.assertEqual(self.registry.lookup(key, 'recorded_date', '2026-12-14', scope)['status'], 'review_required')
        altered = deepcopy(self.registry.settings)
        altered['reference.audit.native_expected_agents']['rows'][0]['value'].pop()
        with self.assertRaises(ValueError):
            validate_policy_invariants(altered, ROOT / 'inventory/policy.csv')
        altered = deepcopy(self.registry.settings)
        altered['reference.atr.native_dti_agreement_tolerance_points']['rows'][0]['value'] = '0.06'
        with self.assertRaises(ValueError):
            validate_policy_invariants(altered, ROOT / 'inventory/policy.csv')

    def test_mixed_pack_and_ybs_native_boundaries(self):
        cases = (
            ('reference.fzd.native_notice_lead_days', 'native_pack_fzd_notice', '10'),
            ('reference.hvcre.native_implementation_date', 'native_pack_hvcre_implementation', '2026-01-01'),
            ('reference.trid.native_creditor_open_weekdays', 'native_pack_trid_creditor_days', [{'day': d} for d in ('mon', 'tue', 'wed', 'thu', 'fri')]),
        )
        for key, scope, value in cases:
            with self.subTest(key=key):
                self.assertEqual(self.registry.lookup(key, 'recorded_date', '2026-12-13', scope)['value'], value)
                self.assertEqual(self.registry.lookup(key, 'recorded_date', '2026-12-14', scope)['status'], 'review_required')
        for name, expected, operator in (('ybs_young_max_age', '35', 'le'), ('ybs_beginning_max_years', '10', 'le'), ('ybs_small_max_income', '350000.00', 'lt')):
            key = 'policy.native.' + name
            self.assertEqual(self.registry.lookup(key, 'origination_date', '2024-01-01', 'native_parameter.' + name)['value'], expected)
            self.assertEqual(self.registry.settings[key]['operator'], operator)
            self.assertEqual(self.registry.lookup(key, 'origination_date', '2023-12-31', 'native_parameter.' + name)['status'], 'review_required')
        self.assertEqual(self.registry.lookup('policy.native.flood_notice_lead_days', 'consummation_date', '2027-03-03', 'native_parameter.flood_notice_lead_days')['value'], '10')

    def test_independent_policy_mutations(self):
        choices = [
            ('policy.native.scorecard_max_amount', 'review_date', 'native_parameter.scorecard_max_amount', '2027-03-03', '250000.00', '200000.00'),
            ('policy.native.flood_notice_lead_days', 'consummation_date', 'native_parameter.flood_notice_lead_days', '2027-03-03', '10', '9'),
            ('policy.native.deadline_warning_lead_days', 'review_date', 'native_parameter.deadline_warning_lead_days', '2027-03-03', '5', '3'),
        ]
        for key, selector, scope, day, old, new in choices:
            with self.subTest(key=key):
                data = self.registry.data
                item = next(x for x in data['settings'] if x['key'] == key)
                item['rows'][0]['value'] = new
                changed = self.load_copy(data)
                self.assertEqual(self.registry.lookup(key, selector, day, scope)['value'], old)
                self.assertEqual(changed.lookup(key, selector, day, scope)['value'], new)
                other = changed.lookup('fzd.force_placement.notice_period', 'event_date', '2026-10-07', 'fca_flood_force_placement')
                self.assertEqual(other['value'], '45')
                self.assertEqual(changed.settings['fzd.force_placement.notice_period']['kind'], 'law')

    def test_scorecard_mutation_reaches_native_reader_when_pin_is_available(self):
        pin = os.environ.get('RDD_LOS_BASE')
        if not pin:
            self.skipTest('RDD_LOS_BASE is required for the optional pinned native replay')
        key = 'policy.native.scorecard_max_amount'
        original = self.registry.lookup(key, 'review_date', '2027-03-03', 'native_parameter.scorecard_max_amount')['value']
        data = self.registry.data
        next(x for x in data['settings'] if x['key'] == key)['rows'][0]['value'] = '200000.00'
        changed = self.load_copy(data).lookup(key, 'review_date', '2027-03-03', 'native_parameter.scorecard_max_amount')['value']
        code = (
            'import json,sys\nfrom decimal import Decimal\nfrom datetime import date\n'
            'from types import SimpleNamespace\nfrom los.services.scorecard import Borrower,read_limits,recommend\n'
            'class Params:\n'
            ' def __init__(self,amount): self.values={"scorecard_enabled":True,"scorecard_max_amount":Decimal(amount),"scorecard_approve_min_score":720,"scorecard_refer_min_score":660}\n'
            ' def get(self,name,day):\n'
            '  assert day == date(2027,3,3)\n'
            '  return (self.values[name], 1) if name in self.values else None\n'
            'class Clock:\n def today(self): return date(2027,3,3)\n'
            'vals=json.load(sys.stdin)\n'
            'print(json.dumps([recommend(Decimal("225000"),[Borrower("synthetic",True,730)],'
            'read_limits(SimpleNamespace(params=Params(v),clock=Clock()))).result for v in vals]))\n'
        )
        env = dict(os.environ, PYTHONPATH=str(Path(pin) / 'src'))
        run = subprocess.run([sys.executable, '-c', code], input=json.dumps([original, changed]),
                             text=True, capture_output=True, cwd=pin, env=env, check=True)
        self.assertEqual(json.loads(run.stdout), ['approve', 'not_scored'])

    def test_required_controls_and_legal_clock_cannot_be_disabled(self):
        validate_policy_invariants(self.registry.settings, ROOT / 'inventory/policy.csv')
        for key in ('control.mi2', 'control.dual_control'):
            data = self.registry.data
            template = deepcopy(next(x for x in data['settings'] if x['key'] == 'policy.native.scorecard_enabled'))
            template['key'] = key
            template['rows'][0]['id'] = key.replace('.', '-')
            template['rows'][0]['value'] = 'false'
            data['settings'].append(template)
            with self.subTest(key=key), self.assertRaises(RegistryError):
                self.load_copy(data)
        altered = deepcopy(self.registry.settings)
        altered['deadline.dl_21.row_23']['rows'][0]['value']['clock'] = '300 days'
        with self.assertRaises(ValueError):
            validate_policy_invariants(altered, ROOT / 'inventory/policy.csv')
        with tempfile.TemporaryDirectory() as directory:
            proof = Path(directory) / 'policy.csv'
            with proof.open('w', newline='', encoding='utf-8') as stream:
                writer = csv.DictWriter(stream, fieldnames=self.policy[0].keys())
                writer.writeheader()
                writer.writerows(row for row in self.policy if row['id'] != 'MI-2')
            with self.assertRaises(ValueError):
                validate_policy_invariants(self.registry.settings, proof)
        altered = deepcopy(self.registry.settings)
        target = altered['deadline.dl_19.row_21']['rows'][0]
        target['value']['clock'] = '300 days'
        digest = hashlib.sha256(json.dumps(target, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            proof = Path(directory) / 'policy.csv'
            with proof.open('w', newline='', encoding='utf-8') as stream:
                writer = csv.DictWriter(stream, fieldnames=self.policy[0].keys())
                writer.writeheader()
                for row in self.policy:
                    row = dict(row)
                    if row['kind'] == 'law_floor' and row['id'] == 'deadline.dl_19.row_21|dl_19-row-21-snapshot':
                        row['value_sha256'] = digest
                    writer.writerow(row)
            with self.assertRaises(ValueError):
                validate_policy_invariants(altered, proof, ROOT)

    def test_reject_second_yaml_ingress(self):
        require_single_editable_registry(ROOT)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'config').mkdir()
            (root / 'config/lending.yaml').write_text('version: "1"\n', encoding='utf-8')
            (root / 'other').mkdir()
            (root / 'other/overrides.yaml').write_text('settings: []\n', encoding='utf-8')
            with self.assertRaises(ValueError):
                require_single_editable_registry(root)
            (root / 'other/overrides.yaml').unlink()
            (root / 'config/lending.yaml').unlink()
            (root / 'config/lending.yaml').symlink_to(root / 'original')
            (root / 'original').write_text('version: "1"\n', encoding='utf-8')
            with self.assertRaises(ValueError):
                require_single_editable_registry(root)


if __name__ == '__main__':
    unittest.main()
