from decimal import Decimal
from collections import Counter
import csv
import json
import hashlib
import re
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

import yaml

from foundation.reconcile import OUTSIDE_LIVE_SITES, embedded_rule_candidate, reconcile
from foundation.settings import convert_rate, load_registry, RegistryError


ROOT = Path(__file__).resolve().parents[1]


class RegulatoryTests(unittest.TestCase):
    def setUp(self):
        index = json.loads((ROOT / 'authorities/index.json').read_text())
        sources = {x['request_id'] for x in index['requests'] if x['status'] == 'acquired'}
        sources.update(x['source']['id'] for x in index['records'] if x.get('source', {}).get('id'))
        self.sources = sources
        decisions = set(json.loads((ROOT / 'inventory/baseline.json').read_text())['decision_hashes'])
        self.assertEqual(len(decisions), 35)
        decisions.update(f'D{i:02d}' for i in range(1, 26))
        self.decisions = decisions
        self.registry = load_registry(ROOT / 'config/lending.yaml', sources, decisions)

    def test_policy_hook_uses_independent_decision_inventory(self):
        data = self.registry.data
        data['settings'].append({'key': 'test.policy.hook', 'kind': 'policy', 'type': 'integer',
                                 'unit': 'count', 'selector': 'event_date', 'scope': 'test',
                                 'reference': 'D01', 'consumers': ['test'], 'tests': ['hook'],
                                 'rows': [{'id': 'hook', 'start': '2026-01-01', 'end': '2027-01-01',
                                           'status': 'known', 'value': '1', 'rationale': 'Synthetic',
                                           'review': 'test', 'predecessor': ''}]})
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'lending.yaml'
            path.write_text(yaml.safe_dump(data, sort_keys=False), encoding='utf-8')
            self.assertIn('test.policy.hook', load_registry(path, self.sources, self.decisions).settings)
            data['settings'][-1]['reference'] = 'D99'
            path.write_text(yaml.safe_dump(data, sort_keys=False), encoding='utf-8')
            with self.assertRaises(RegistryError):
                load_registry(path, self.sources, self.decisions)

    def test_appraisal_threshold_and_clock(self):
        key = 'hpml.appraisal.small_loan_exemption'
        for date, amount, source in [('2026-12-31', '34200', 'hpml-2026'),
                                     ('2027-01-01', '35500', 'hpml-2027')]:
            row = self.registry.lookup(key, 'consummation_date', date, 'hpml_appraisal')
            self.assertEqual((row['value'], row['reference']), (amount, source))
            threshold = Decimal(row['value'])
            self.assertEqual([x <= threshold for x in
                              (threshold - Decimal('.01'), threshold, threshold + Decimal('.01'))],
                             [True, True, False])
        self.assertEqual(self.registry.lookup(key, 'rate_set_date', '2027-01-01', 'hpml_appraisal')['status'], 'review_required')
        self.assertEqual(self.registry.lookup(key, 'consummation_date', '2028-01-01', 'hpml_appraisal')['status'], 'review_required')
        self.assertEqual(self.registry.lookup(key, 'consummation_date', '2014-12-31', 'hpml_appraisal')['status'], 'review_required')
        source = ROOT / 'authorities/objects/ad2dff0ec6b16d06e22f9215b5b2f507b30e87624de5e6d4d4818a06ab6981af'
        for annual in yaml.safe_load(source.read_bytes())['records']:
            actual = self.registry.lookup(key, 'consummation_date', str(annual['year']) + '-12-31', 'hpml_appraisal')
            self.assertEqual(Decimal(actual['value']), Decimal(annual['threshold_amount']))

    def test_small_creditor_asset_source_and_risk_weight(self):
        raw = (ROOT / 'authorities/objects/1cb0c0e53e1d2d5b3a77f9b4f9c06e6a864ffbf1829b050e88f612148fa8d748').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), '1cb0c0e53e1d2d5b3a77f9b4f9c06e6a864ffbf1829b050e88f612148fa8d748')
        for text in (b'$2,717,000,000', b'$2,785,000,000', b'before April 1, 2026', b'December 31, 2025'):
            self.assertIn(text, raw)
        key = 'atr.qm.small_creditor.asset_threshold'
        lookup = lambda d: self.registry.lookup(key, 'consummation_date', d, 'small_creditor_asset_test')
        self.assertEqual(lookup('2025-12-31')['value'], '2717000000')
        self.assertEqual(lookup('2026-01-01')['status'], 'review_required')
        self.assertEqual(lookup('2026-01-06')['status'], 'review_required')
        self.assertEqual(lookup('2026-01-07')['value'], '2785000000')
        self.assertFalse(Decimal('2785000000') < Decimal(lookup('2026-01-07')['value']))
        rule = (ROOT / 'authorities/objects/bde7d8dc505b8974b73327eccf92772fd1881073ec2a380fa7b2585f11463d61').read_bytes().replace(b'\x00', b'')
        self.assertIn(b'assign a 150-percent risk weight to an HVCRE', rule)
        weight = self.registry.lookup('hvcre.exposure.risk_weight', 'event_date', '2025-01-01', 'fca_hvcre_exposure')
        self.assertEqual((weight['value'], weight['reference']), ('150', 'fr-89-25117'))
        self.assertEqual(self.registry.lookup('hvcre.exposure.risk_weight', 'event_date', '2026-01-01', 'fca_hvcre_exposure')['status'], 'review_required')

    def test_qm_annual_values_and_rate_units(self):
        key = 'atr.qm.annual_amounts'
        for date, high, fee in [('2026-12-31', '137958', '4139'),
                                ('2027-01-01', '143215', '4296')]:
            row = self.registry.lookup(key, 'consummation_date', date, 'qm')
            self.assertEqual((row['value']['high'], row['value']['middle_fee']), (high, fee))
        self.assertEqual(self.registry.lookup(key, 'consummation_date', '2028-01-01', 'qm')['status'], 'review_required')
        self.assertEqual(convert_rate('350', 'basis_point', 'percentage_point'), Decimal('3.5'))
        with self.assertRaises(RegistryError):
            convert_rate('3.5', 'percent', 'percentage_point')

    def test_all_qm_annual_fields_match_pinned_pack(self):
        raw = (ROOT / 'authorities/objects/8262bfc7046abb4cf4ef843d3d49a6d24c6cc8a8830aea2b836cc2925a636a84').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), '8262bfc7046abb4cf4ef843d3d49a6d24c6cc8a8830aea2b836cc2925a636a84')
        for native in yaml.safe_load(raw)['records']:
            actual = self.registry.lookup('atr.qm.annual_amounts', 'consummation_date', native['effective_start'], 'qm')['value']
            fees = native['points_and_fees']
            for key, native_key in [('high', 'three_percent_minimum_loan_amount'), ('middle', 'middle_dollar_limit_minimum_loan_amount'),
                                    ('middle_fee', 'middle_dollar_limit'), ('five_percent', 'five_percent_minimum_loan_amount'),
                                    ('low', 'low_dollar_limit_minimum_loan_amount'), ('low_fee', 'low_dollar_limit')]:
                self.assertEqual(Decimal(actual[key]), Decimal(fees[native_key]), (native['id'], key))
            self.assertEqual(Decimal(actual['high']), Decimal(native['rate_spread']['high_tier_loan_amount']))
            self.assertEqual(Decimal(actual['middle']), Decimal(native['rate_spread']['low_tier_loan_amount']))

    def test_archived_sources_and_crosswalk(self):
        requests = {row['request_id']: row for row in json.loads(
            (ROOT / 'authorities/index.json').read_text())['requests']}
        for ident, text in [('hpml-2026', '$34,200'), ('hpml-2027', '$35,500'),
                            ('atr-qm-2027', '$143,215')]:
            record = requests[ident]
            self.assertEqual(record['status'], 'acquired')
            raw = (ROOT / 'authorities/objects' / record['sha256']).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), record['sha256'])
            self.assertIn(text.encode(), raw)
        result = reconcile(ROOT / 'inventory/candidates.csv', ROOT / 'inventory/regulatory.csv',
                           self.registry.settings, self.sources)
        self.assertGreaterEqual(result['reviewed_count'], 2)
        self.assertEqual(result['candidate_count'], result['reviewed_count'] + len(result['unreviewed']))
        partitions = [site for group in result['selected'].values() for site in group]
        partitions.extend(site for cohort in result['review_cohorts'] for site in cohort['sites'])
        self.assertEqual(len(partitions), result['candidate_count'])
        self.assertEqual(len(set(partitions)), result['candidate_count'])
        self.assertTrue(all(c['name'] and c['owner'] and c['reader'] and c['path'] and c['reason']
                            for c in result['review_cohorts']))
        self.assertEqual(len({c['name'] for c in result['review_cohorts']}), len(result['review_cohorts']))
        self.assertTrue(any(c['path'] == 'src/los/services/atr.py' for c in result['review_cohorts']))
        with tempfile.TemporaryDirectory() as directory:
            bad = Path(directory) / 'bad.csv'
            bad.write_text('site_id,disposition,key,reader,reason\nmissing,mapped,x,r,reason\n')
            with self.assertRaises(ValueError):
                reconcile(ROOT / 'inventory/candidates.csv', bad, self.registry.settings)

    def test_reconciliation_rejects_stale_value_and_wrong_source(self):
        with tempfile.TemporaryDirectory() as directory:
            candidate_path = Path(directory) / 'candidates.csv'
            disposition_path = Path(directory) / 'dispositions.csv'
            def write(path, fields, rows):
                with path.open('w', newline='', encoding='utf-8') as stream:
                    writer = csv.DictWriter(stream, fieldnames=fields)
                    writer.writeheader()
                    writer.writerows(rows)
            fields = ['site_id', 'value_sha256', 'disposition', 'key', 'reader', 'reason', 'native_path', 'source']
            candidate = {'site_id': 'site', 'value_sha256': 'digest'}
            row = {'site_id': 'site', 'value_sha256': 'digest', 'disposition': 'mapped',
                   'key': 'hpml.appraisal.small_loan_exemption', 'reader': 'reader',
                   'reason': 'annual amount', 'native_path': 'path', 'source': 'hpml-2026'}
            write(candidate_path, ['site_id', 'value_sha256'], [candidate])
            write(disposition_path, fields, [row])
            self.assertEqual(reconcile(candidate_path, disposition_path, self.registry.settings, self.sources)['reviewed_count'], 1)
            row['value_sha256'] = 'stale'
            write(disposition_path, fields, [row])
            with self.assertRaisesRegex(ValueError, 'stale candidate'):
                reconcile(candidate_path, disposition_path, self.registry.settings, self.sources)
            row['value_sha256'] = 'digest'
            row['source'] = 'atr-qm-2027'
            write(disposition_path, fields, [row])
            with self.assertRaisesRegex(ValueError, 'does not support'):
                reconcile(candidate_path, disposition_path, self.registry.settings, self.sources)

    def test_seed_inventory_coverage_and_census_identity(self):
        def read(path):
            with path.open(newline='', encoding='utf-8') as stream:
                return list(csv.DictReader(stream))
        seeds = read(ROOT / 'plans/archive/rdd-foundation/reference/baseline.csv')
        compliance_paths = {x['path'] for x in seeds if x['kind'] == 'compliance-value'}
        los_seeds = [x for x in seeds if x['kind'] == 'los-value' and x['scope_or_source_type'] == 'regulatory']
        self.assertEqual((len(compliance_paths), len(los_seeds)), (26, 63))
        census = read(ROOT / 'inventory/candidates.csv')
        by_id = {x['site_id']: x for x in census}
        rows = read(ROOT / 'inventory/regulatory.csv')
        by_site = {x['site_id']: x for x in rows}
        expected = {x['site_id'] for x in census if x['repository'] == 'compliance' and x['path'] in compliance_paths}
        self.assertEqual(len(expected), 533)
        self.assertTrue(expected <= by_site.keys())
        expected_los = Counter((x['path'], x['key']) for x in los_seeds)
        actual_los = Counter()
        for row in rows:
            match = re.match(r'Native ([^;]+);', row['reason'])
            candidate = by_id[row['site_id']]
            if match and candidate['repository'] == 'los' and candidate['path'].startswith('data/reference/parameters/'):
                actual_los[(candidate['path'], match.group(1))] += 1
        self.assertEqual(actual_los, expected_los)
        for row in rows:
            candidate = by_id[row['site_id']]
            self.assertTrue(row['native_path'].startswith(candidate['repository'] + '/' + candidate['path'] + ':'))
            if row['disposition'] == 'mapped':
                self.assertTrue(row['source'])
                self.assertIn(self.registry.settings[row['key']]['kind'],
                              {'law', 'interpretation', 'guidance', 'reference_data'})
        annual = [x for x in census if x['repository'] == 'los' and x['path'] == 'data/reference/annual_tables.csv']
        self.assertEqual(len(annual), 55)
        self.assertTrue({x['site_id'] for x in annual} <= by_site.keys())
        deadlines = [x for x in census if x['repository'] == 'los' and x['path'].startswith('data/reference/deadline_rules/')]
        self.assertEqual(len(deadlines), 649)
        self.assertTrue({x['site_id'] for x in deadlines} <= by_site.keys())
        code_sites = {
            ('los', 'src/los/rules/ar05_hpml.py', loc)
            for loc in ('L83:C7', 'L212:C7', 'L220:C7', 'L222:C7', 'L224:C7')
        } | {
            ('compliance', 'compliance_mcp/hpml/rules.py', loc)
            for loc in ('L29:C21', 'L29:C33', 'L29:C44', 'L29:C57')
        }
        selected = {x['site_id'] for x in census if (x['repository'], x['path'], x['locator']) in code_sites}
        self.assertEqual(len(selected), 9)
        self.assertTrue(selected <= by_site.keys())
        embedded = {x['site_id'] for x in census if embedded_rule_candidate(x)}
        self.assertEqual(len(embedded), 26847)
        self.assertTrue(embedded <= by_site.keys())
        self.assertEqual(len(OUTSIDE_LIVE_SITES), 26)
        self.assertTrue(OUTSIDE_LIVE_SITES <= by_site.keys())
        self.assertEqual(sum('AST role:' in by_site[site]['reason'] for site in embedded), 9374)
        null_check = by_site['953dcf45881343917f9bd14a84f4196b6bb322a887d1ba170eefef7a754c6221']
        self.assertEqual(null_check['disposition'], 'unresolved')
        self.assertIn('null_presence_comparison', null_check['reason'])
        self.assertIn('not settle regulatory meaning', null_check['reason'])
        for site, key in {
            'dab4460515fbac1469c2c463ac11ad1f339134413ba323d2594c301be47bc287': 'llim.borrower.maximum_fraction',
            '4909fcec3151fc3833521f6495abbc52c7241d19e2babb98c571570c6393acb5': 'fzd.small_loan.original_principal',
            '930aab3da41a083faf88ee8e9170dbc68097c40086bf31db77405eb134f01a16': 'hvcre.appendix_a.ltv_limits',
            'b999e97f21d11a3d1522bb141de596c1498e11e4e09841a8985175714f0248e9': 'atr.qm.points_fees_tiers',
            'b10f62586dd85da12b9a733a7470494224a57b71c8242ac5f832e9ffcde62069': 'trid.loan_estimate_timing',
            '08b568a277c4deeb748c74a4e0f85c3a1fd635201c0c327904b29c31513444f4': 'ecoa.action_notice_timing',
        }.items():
            self.assertEqual((by_site[site]['disposition'], by_site[site]['key']), ('mapped', key))
        self.assertEqual(by_site['35989b925033a321a1de92ff18a13cc7ed82d4c70f8c97abeba64f9c48482b75']['disposition'], 'policy_review')
        self.assertEqual(by_site['ca10c65c790000eef0c26b1a22bfddedcb30aafa05920ee5de1826af380ac501']['disposition'], 'unresolved')
        for site, key in {
            '8d896374f1d291e9710f5c03ecc5ec566ef4e4646dbb113ab991dc142942f4a2': 'mla.mapr.maximum',
            '075b50dbe7201d1cbec1844fe7049f194fdd604266683a1cf0c3331672eca5e3': 'vmi.dwelling.maximum_units',
            '57112d2b890088302fffb1cf2fb08f90b9eb2f049c1812b82e9342bd8df649bd': 'fcra.information_request.timing',
            'c7c9e5549202c2881f458cec9168c3a4d9452fd94ee8f50c031b2317c5159bf9': 'respa.counseling_list.maximum_age',
            'd66bc6cf47186d824643bd384ecd5e783fe87bdcd679fe460708d10ab9b7d0c9': 'esign.prior_consent.exception',
            '233c2fd6ab1913bbc5e81ef0b8b5bb72f63a6659b3251d79b2da4f3aa799eec6': 'elig.processing_marketing.ownership',
            'b52a68a19ef57fba375aefb70c69c065dd9282a80d85d32ec946eebaed45354e': 'cev.fca.appraisal_thresholds',
        }.items():
            self.assertEqual((by_site[site]['disposition'], by_site[site]['key']), ('mapped', key))
        for locator, raw, selected_key in [('row:3:column:4', '855400.00', 'hpml.fhfa.national_one_unit'),
                                           ('row:4:column:4', '34200.00', 'hpml.appraisal.small_loan_exemption'),
                                           ('row:5:column:4', '35500.00', 'hpml.appraisal.small_loan_exemption')]:
            site = next(x for x in annual if x['locator'] == locator)
            digest = hashlib.sha256(json.dumps(raw, separators=(',', ':')).encode()).hexdigest()
            self.assertEqual(site['value_sha256'], digest)
            self.assertEqual(by_site[site['site_id']]['key'], selected_key)
        holidays = [x for x in census if x['repository'] == 'los' and x['path'] == 'data/reference/holidays.csv']
        self.assertEqual(len(holidays), 102)
        self.assertTrue({x['site_id'] for x in holidays} <= by_site.keys())
        legal_cells = [x for x in holidays if x['locator'].endswith(':column:1') and x['locator'] != 'row:1:column:1']
        legal_digests = set()
        for year in ('2026', '2027', '2028'):
            dates = self.registry.lookup('trid.precise.legal_holidays', 'event_date', year + '-01-01', 'trid_precise_business_day')['value']
            legal_digests.update(hashlib.sha256(json.dumps(d, separators=(',', ':')).encode()).hexdigest() for d in dates)
        self.assertEqual({x['value_sha256'] for x in legal_cells}, legal_digests)
        self.assertTrue(all(by_site[x['site_id']]['key'] == 'trid.precise.legal_holidays' for x in legal_cells))

    def test_acquired_fca_guidance_is_not_an_adoption(self):
        guidance = self.registry.lookup('ybs.fca.small_income_guidance', 'origination_date', '2024-06-01', 'ybs_small')
        self.assertEqual((guidance['kind'], guidance['reference']), ('guidance', 'ybs-bl-040'))
        self.assertEqual(guidance['value']['operator'], 'lt')
        self.assertTrue(Decimal('349999.99') < Decimal(guidance['value']['amount_usd']))
        self.assertFalse(Decimal('350000') < Decimal(guidance['value']['amount_usd']))
        memo = self.registry.lookup('hvcre.fca.implementation_guidance', 'origination_date', '2026-01-01', 'hvcre_fca_implementation')
        self.assertEqual((memo['kind'], memo['reference']), ('guidance', 'hvcre-memo'))
        self.assertIn('footnote 1', memo['value']['material_change'])
        definition = self.registry.lookup('hvcre.definition.conditions', 'event_date', '2026-10-07', 'hvcre_definition')['value']
        self.assertEqual(definition['origination_exclusion_before'], '2025-01-01')
        self.assertTrue(Decimal('499999.99') < Decimal(definition['small_loan_usd']))
        self.assertFalse(Decimal('500000') < Decimal(definition['small_loan_usd']))

    def test_points_fee_tier_boundaries(self):
        for date in ('2026-12-31', '2027-01-01'):
            amounts = self.registry.lookup('atr.qm.annual_amounts', 'consummation_date', date, 'qm')['value']
            tiers = self.registry.lookup('atr.qm.points_fees_tiers', 'consummation_date', date, 'qm')['value']

            def select(amount):
                def bound(name):
                    return Decimal('0') if name == 'zero' else Decimal(amounts[name])
                matches = [tier for tier in tiers if amount >= bound(tier['minimum']) and
                           (tier['maximum'] == 'none' or amount < bound(tier['maximum']))]
                self.assertEqual(len(matches), 1)
                return matches[0]

            self.assertEqual(select(Decimal(amounts['high']))['limit'], '3')
            self.assertEqual(select(Decimal(amounts['high']) - Decimal('.01'))['limit'], 'middle_fee')
            self.assertEqual(select(Decimal(amounts['middle']))['limit'], 'middle_fee')
            self.assertEqual(select(Decimal(amounts['middle']) - Decimal('.01'))['limit'], '5')
            self.assertEqual(select(Decimal(amounts['five_percent']))['limit'], '5')
            self.assertEqual(select(Decimal(amounts['five_percent']) - Decimal('.01'))['limit'], 'low_fee')
            self.assertEqual(select(Decimal(amounts['low']))['limit'], 'low_fee')
            self.assertEqual(select(Decimal(amounts['low']) - Decimal('.01'))['limit'], '8')

    def test_general_qm_rate_spread_tiers(self):
        amounts = self.registry.lookup('atr.qm.annual_amounts', 'consummation_date', '2027-01-01', 'qm')['value']
        tiers = self.registry.lookup('atr.qm.rate_spread_tiers', 'consummation_date', '2027-01-01', 'general_qm')['value']
        def select(lien, property_type, amount):
            def bound(name):
                return Decimal('0') if name == 'zero' else Decimal(amounts[name])
            selected = [r for r in tiers if r['lien'] == lien and r['property'] in (property_type, 'any') and
                        amount >= bound(r['minimum']) and (r['maximum'] == 'none' or amount < bound(r['maximum']))]
            self.assertEqual(len(selected), 1)
            return Decimal(selected[0]['threshold_percentage_points'])
        self.assertEqual(select('first', 'other', Decimal('143215')), Decimal('2.25'))
        self.assertEqual(select('first', 'other', Decimal('143214.99')), Decimal('3.5'))
        self.assertEqual(select('first', 'other', Decimal('85928.99')), Decimal('6.5'))
        self.assertEqual(select('first', 'manufactured_home', Decimal('100000')), Decimal('6.5'))
        self.assertEqual(select('subordinate', 'other', Decimal('85929')), Decimal('3.5'))
        self.assertFalse(Decimal('3.49') >= select('subordinate', 'other', Decimal('85929')))
        self.assertTrue(Decimal('3.5') >= select('subordinate', 'other', Decimal('85929')))

    def test_precise_calendar_does_not_substitute_observed_closure(self):
        key = 'trid.precise.legal_holidays'
        days = self.registry.lookup(key, 'event_date', '2026-07-03', 'trid_precise_business_day')['value']
        self.assertIn('2026-07-04', days)
        self.assertNotIn('2026-07-03', days)
        holiday_source = (ROOT / 'authorities/objects/6909183aef19c2e16b1540ff3058f3a1bbb2c5ca13f249dee494f059604ea28f').read_bytes()
        self.assertEqual(hashlib.sha256(holiday_source).hexdigest(), '6909183aef19c2e16b1540ff3058f3a1bbb2c5ca13f249dee494f059604ea28f')
        self.assertIn(b'Juneteenth National Independence Day, June 19', holiday_source)
        self.assertIn(b'Independence Day, July 4', holiday_source)
        self.assertEqual(self.registry.lookup(key, 'event_date', '2029-01-01', 'trid_precise_business_day')['status'], 'review_required')

    def test_limit_flood_and_hvcre_snapshot_boundaries(self):
        limit = self.registry.lookup('llim.borrower.maximum_fraction', 'event_date', '2026-12-07', 'fca_lending_limit')
        effective = self.registry.lookup('llim.borrower.maximum_fraction', 'event_date', '2012-07-01', 'fca_lending_limit')
        self.assertEqual(effective['value'], '15')
        self.assertEqual(self.registry.lookup('llim.borrower.maximum_fraction', 'event_date', '2012-07-02', 'fca_lending_limit')['status'], 'review_required')
        cap = Decimal('200000000') * Decimal(limit['value']) / 100
        self.assertEqual(cap, Decimal('30000000'))
        self.assertTrue(Decimal('30000000') <= cap)
        self.assertFalse(Decimal('30000000.01') <= cap)
        principal = self.registry.lookup('fzd.small_loan.original_principal', 'origination_date', '2026-12-10', 'fca_flood_exception')
        term = self.registry.lookup('fzd.small_loan.original_term', 'origination_date', '2026-12-10', 'fca_flood_exception')
        def exempt(amount, years):
            return amount <= Decimal(principal['value']) and years <= Decimal(term['value'])
        self.assertTrue(exempt(Decimal('5000'), Decimal('1')))
        self.assertFalse(exempt(Decimal('5000.01'), Decimal('1')))
        self.assertFalse(exempt(Decimal('5000'), Decimal('1.01')))
        ltv = self.registry.lookup('hvcre.appendix_a.ltv_limits', 'origination_date', '2026-12-10', 'hvcre_ltv')['value']
        self.assertEqual({x['category']: x['percent'] for x in ltv}['raw_land'], '65')
        self.assertEqual({x['category']: x['percent'] for x in ltv}['one_to_four_family_residential_construction'], '85')
        self.assertEqual(self.registry.lookup('hvcre.appendix_a.ltv_limits', 'origination_date', '2027-01-01', 'hvcre_ltv')['status'], 'review_required')
        nfip = self.registry.lookup('fzd.nfip.regular_program_maxima', 'event_date', '2026-12-10', 'nfip_regular_program')['value']
        maximum = {(x['property'], x['coverage']): x.get('maximum_usd') for x in nfip}
        self.assertEqual(maximum[('single_family', 'building')], '250000')
        self.assertEqual(maximum[('residential', 'contents')], '100000')
        self.assertNotIn(('single_family', 'emergency_program'), maximum)

    def test_fhfa_selection_and_unsupported_period(self):
        key = 'hpml.fhfa.national_one_unit'
        derived = self.registry.lookup(key, 'rate_set_date', '2025-12-31', 'conforming_limit_national_one_unit')
        self.assertEqual(derived['value'], str(832750 - 26250))
        self.assertEqual(derived['reference'], 'fhfa-national-2026')
        old = self.registry.lookup(key, 'rate_set_date', '2026-12-31', 'conforming_limit_national_one_unit')
        new = self.registry.lookup(key, 'rate_set_date', '2027-01-01', 'conforming_limit_national_one_unit')
        self.assertEqual((old['value'], new['value']), ('832750', '855400'))
        county = self.registry.lookup('hpml.fhfa.county_limits', 'rate_set_date', '2027-01-01', 'conforming_limit_county')
        self.assertEqual(county['value']['sha256'], 'e51647a55f183588a8c6848daf6e25affb0b36f9d9695ebe9efad51573e5398c')
        self.assertEqual(self.registry.lookup(key, 'consummation_date', '2027-01-01', 'conforming_limit_national_one_unit')['status'], 'review_required')
        spread = self.registry.lookup('hpml.rate_spread_thresholds', 'rate_set_date', '2026-10-07', 'hpml')['value']
        principal = Decimal('840000')
        self.assertGreater(principal, Decimal(old['value']))
        self.assertLess(principal, Decimal(new['value']))
        self.assertEqual(spread['first_lien_above_limit'], '2.5')
        appraisal = self.registry.lookup('hpml.appraisal.small_loan_exemption', 'consummation_date', '2027-01-01', 'hpml_appraisal')
        self.assertEqual(appraisal['value'], '35500')
        uncertain = self.registry.lookup('hpml.rate_spread_thresholds', 'rate_set_date', '2027-02-01', 'hpml')
        self.assertEqual(uncertain['status'], 'review_required')
        index = json.loads((ROOT / 'authorities/index.json').read_text())
        request = next(x for x in index['requests'] if x['request_id'] == 'apor-2027-02')
        self.assertEqual(request['status'], 'unsupported')

    def test_2026_fhfa_county_reference_is_available(self):
        index = json.loads((ROOT / 'authorities/index.json').read_text())
        requests = {r['request_id']: r for r in index['requests']}
        self.assertTrue('fhfa-county-2026' in requests, '2026 area and unit workbook must be archived')
        record = requests['fhfa-county-2026']
        self.assertEqual(record['status'], 'acquired')
        raw = (ROOT / 'authorities/objects' / record['sha256']).read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), record['sha256'])
        selected = self.registry.lookup('hpml.fhfa.county_limits', 'rate_set_date', '2026-12-31', 'conforming_limit_county')
        self.assertEqual(selected['status'], 'known')
        self.assertEqual(selected['reference'], 'fhfa-county-2026')
        self.assertEqual(selected['value']['sha256'], record['sha256'])
        ns = {'x': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
        with zipfile.ZipFile(ROOT / 'authorities/objects' / record['sha256']) as book:
            shared = ET.fromstring(book.read('xl/sharedStrings.xml'))
            strings = [''.join(node.itertext()) for node in shared.findall('x:si', ns)]
            sheet = ET.fromstring(book.read('xl/worksheets/sheet1.xml'))
        areas = {}
        for row in sheet.findall('.//x:row', ns):
            cells = {}
            for cell in row.findall('x:c', ns):
                value = cell.findtext('x:v', namespaces=ns)
                if value is not None:
                    cells[cell.get('r').rstrip('0123456789')] = strings[int(value)] if cell.get('t') == 's' else value
            if {'A', 'B', 'F', 'G', 'H', 'I'} <= cells.keys():
                areas[(cells['A'], cells['B'])] = cells
        autauga, aleutians = areas[('01', '001')], areas[('02', '013')]
        self.assertEqual(Decimal(autauga['F']), Decimal('832750'))
        self.assertEqual(Decimal(autauga['I']), Decimal('1601750'))
        self.assertEqual(Decimal(aleutians['F']), Decimal('1249125'))
        self.assertEqual(Decimal(aleutians['I']), Decimal('2402625'))

    def test_fhfa_county_unit_data_from_pinned_workbook(self):
        digest = 'e51647a55f183588a8c6848daf6e25affb0b36f9d9695ebe9efad51573e5398c'
        raw = (ROOT / 'authorities/objects' / digest).read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), digest)
        ns = {'x': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
        with zipfile.ZipFile(ROOT / 'authorities/objects' / digest) as book:
            strings = ET.fromstring(book.read('xl/sharedStrings.xml'))
            texts = [''.join(node.itertext()) for node in strings.findall('x:si', ns)]
            sheet = ET.fromstring(book.read('xl/worksheets/sheet1.xml'))
        def cells(number):
            row = sheet.find(".//x:row[@r='%s']" % number, ns)
            result = {}
            for cell in row.findall('x:c', ns):
                value = cell.findtext('x:v', namespaces=ns)
                result[cell.get('r').rstrip('0123456789')] = texts[int(value)] if cell.get('t') == 's' else value
            return result
        alabama, alaska = cells(3), cells(70)
        self.assertEqual((alabama['A'], alabama['B'], alabama['C']), ('01', '001', 'AUTAUGA COUNTY'))
        self.assertEqual((alaska['A'], alaska['B'], alaska['C']), ('02', '013', 'ALEUTIANS EAST BOROUGH'))
        self.assertEqual([alabama[c] for c in 'FGHI'], ['855400', '1095250', '1323900', '1645350'])
        self.assertEqual([alaska[c] for c in 'FGHI'], ['1283100', '1642875', '1985850', '2468025'])

    def test_hmda_native_tables_and_filing_guide_versions(self):
        def read_pack(digest):
            raw = (ROOT / 'authorities/objects' / digest).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), digest)
            return yaml.safe_load(raw)
        native = read_pack('2642e37f42c5d116ea95d27e4e49e3092d417eac7403034d570ddc23b5eb2f51')
        actual = self.registry.lookup('hmda.lar.native_item_table', 'review_date', '2026-10-09', 'hmda_engineering_pack')['value']
        self.assertEqual(len(actual), 38)
        for original, recorded in zip(native['items'], actual):
            self.assertEqual(recorded, {k: str(v).lower() if isinstance(v, bool) else str(v) for k, v in original.items()})
        appendix = read_pack('7b496104709aafe6d9ff1dfe24fa939bb615f9d756fa09e5318f2b01bc6bf7f1')
        recorded = self.registry.lookup('hmda.appendix_b.native_categories', 'review_date', '2026-10-09', 'hmda_engineering_pack')['value']
        for key in ('ethnicity_aggregate', 'ethnicity_subcategories', 'race_aggregate', 'race_subcategories', 'sex'):
            self.assertEqual(recorded[key], appendix[key])
        for key in ('max_ethnicity_entries', 'max_race_entries'):
            self.assertEqual(recorded[key], str(appendix[key]))
        for year in ('2026', '2027'):
            guide = self.registry.lookup('hmda.fig.overview_by_reporting_year', 'event_date', year + '-12-31', 'hmda_reporting_year')
            raw = (ROOT / 'authorities/objects' / guide['value']['sha256']).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), guide['value']['sha256'])
            self.assertIn(year.encode(), raw)
        self.assertEqual(self.registry.lookup('hmda.fig.overview_by_reporting_year', 'event_date', '2028-01-01', 'hmda_reporting_year')['status'], 'review_required')

    def test_other_domain_thresholds_and_source_scope(self):
        def lookup(key, selector, date, scope):
            result = self.registry.lookup(key, selector, date, scope)
            self.assertEqual(result['status'], 'known', key)
            return result['value']
        cap = Decimal(lookup('mla.mapr.maximum', 'event_date', '2026-12-07', 'mla_covered_credit'))
        self.assertTrue(Decimal('36') <= cap)
        self.assertFalse(Decimal('36.01') <= cap)
        safe = lookup('mla.covered_borrower.safe_harbor_timing', 'event_date', '2026-12-07', 'mla_covered_borrower_check')
        self.assertEqual((safe['before_initiation_or_application_days'], safe['firm_offer_response_days']), ('30', '60'))
        units = int(lookup('vmi.dwelling.maximum_units', 'application_date', '2026-10-07', 'regulation_b_monitoring_dwelling'))
        self.assertTrue(1 <= 4 <= units)
        self.assertFalse(1 <= 5 <= units)
        ownership = lookup('elig.processing_marketing.ownership', 'event_date', '2026-12-07', 'fca_processing_marketing')
        self.assertFalse(Decimal('50') > Decimal(ownership['majority_percent']))
        self.assertTrue(Decimal('50.01') > Decimal(ownership['majority_percent']))
        self.assertTrue(Decimal('25') >= Decimal(ownership['minority_min_percent']))
        self.assertTrue(Decimal('20') >= Decimal(ownership['minority_throughput_percent']))
        self.assertFalse(Decimal('19.99') >= Decimal(ownership['minority_throughput_percent']))
        appraisal = lookup('cev.fca.appraisal_thresholds', 'event_date', '2026-12-07', 'fca_real_estate_appraisal')
        self.assertFalse(Decimal('250000') > Decimal(appraisal['licensed_above_usd']))
        self.assertTrue(Decimal('250000.01') > Decimal(appraisal['licensed_above_usd']))
        self.assertFalse(Decimal('1000000') > Decimal(appraisal['certified_above_usd']))
        self.assertTrue(Decimal('1000000.01') > Decimal(appraisal['certified_above_usd']))
        fcra = lookup('fcra.information_request.timing', 'event_date', '2025-01-06', 'fcra_information_requests')
        self.assertEqual((fcra['third_party_request_days'], fcra['affiliate_request_days'], fcra['affiliate_disclosure_days']), ('60', '60', '30'))
        self.assertNotEqual(fcra['third_party_start'], fcra['affiliate_start'])
        self.assertEqual(fcra['third_party_disclosure'], 'reasonable_period')
        escrow = lookup('respa.initial_escrow_statement.timing', 'event_date', '2026-12-07', 'respa_initial_escrow')
        self.assertEqual(escrow['days'], '45')
        self.assertNotEqual(escrow['loan_condition_account_trigger'], escrow['later_account_trigger'])
        self.assertEqual(lookup('respa.counseling_list.maximum_age', 'event_date', '2026-12-07', 'respa_counseling_list'), '30')
        esign = lookup('esign.prior_consent.exception', 'event_date', '2025-01-06', 'esign_prior_consent')
        self.assertEqual((esign['before'], esign['operator']), ('2000-10-01', 'lt'))
        self.assertIn('permitted by applicable law', esign['condition'])
        self.assertEqual(self.registry.lookup('fcra.information_request.timing', 'event_date', '2026-01-01', 'fcra_information_requests')['status'], 'review_required')
        pricing = lookup('fcra.risk_pricing.notice_timing', 'event_date', '2026-12-07', 'risk_based_pricing_notice')
        self.assertEqual((pricing['earliest'], pricing['closed_end_latest'], pricing['open_end_latest']),
                         ('approval_communicated', 'before_consummation', 'before_first_transaction'))
        recipients = lookup('fcra.multiple_consumers.notice', 'event_date', '2026-12-07', 'risk_pricing_multiple_consumers')
        self.assertEqual(recipients['score_exception_notice'], 'separate_notice_each_consumer')
        self.assertEqual(recipients['score_content'], 'recipient_score_only')
        territory = lookup('terr.chartered_territory.conditions', 'event_date', '2026-12-07', 'fca_chartered_territory')
        self.assertIn('notice', territory['headquarters_and_operations_inside_partial_outside'])
        self.assertIn('concurrence', territory['headquarters_outside_partial_inside'])

    def test_hvcre_technical_correction_and_effective_window(self):
        key = 'hvcre.appendix_a.ltv_limits'
        self.assertEqual(self.registry.lookup(key, 'origination_date', '2026-02-24', 'hvcre_ltv')['status'], 'review_required')
        row = self.registry.lookup(key, 'origination_date', '2026-02-25', 'hvcre_ltv')
        self.assertEqual(row['reference'], 'hvcre-ltv-correction-2026')
        self.assertEqual({x['category']: x['percent'] for x in row['value']}['raw_land'], '65')
        self.assertEqual({x['category']: x['percent'] for x in row['value']}['land_development'], '75')
        enhancement = self.registry.lookup('hvcre.appendix_a.credit_enhancement', 'origination_date', '2026-12-10', 'hvcre_owner_occupied_home_equity')['value']
        self.assertEqual((enhancement['base_ltv_percent'], enhancement['government_guarantee_ltv_percent']), ('85', '97'))
        self.assertIn('above 85 percent', enhancement['private_mortgage_insurance'])

    def test_other_regulatory_boundaries_and_denominators(self):
        def get(key, date, scope):
            result = self.registry.lookup(key, 'event_date', date, scope)
            self.assertEqual(result['status'], 'known', key)
            return result['value']
        revenue = Decimal(get('ecoa.business_notice.revenue_boundary', '2026-10-07', 'ecoa_business_notice'))
        self.assertTrue(Decimal('1000000') <= revenue)
        self.assertFalse(Decimal('1000000.01') <= revenue)
        minimum = Decimal(get('hmda.excluded.small_amount', '2026-10-07', 'hmda_transaction'))
        self.assertTrue(Decimal('499.99') < minimum)
        self.assertFalse(Decimal('500') < minimum)
        institution = get('hmda.institution.origination_thresholds', '2026-10-07', 'hmda_institution')
        self.assertEqual((institution['closed_end_count'], institution['open_end_count'], institution['period']),
                         ('25', '200', 'each_of_two_preceding_calendar_years'))
        self.assertEqual(get('trid.estimated_charges.aggregate_tolerance', '2026-10-07', 'trid_aggregate_charges'), '10')
        attribution = get('llim.related_borrower.attribution', '2026-12-07', 'fca_related_borrower')
        self.assertEqual((attribution['stock_percent'], attribution['voting_percent'], attribution['receipts_percent']), ('50', '25', '50'))
        self.assertIn('debt service', attribution['receipts_condition'])
        self.assertIn('control conditions', attribution['voting_condition'])
        rural = int(get('elig.rural_area.population', '2026-12-07', 'fca_rural_area'))
        self.assertTrue(2500 <= rural)
        self.assertFalse(2501 <= rural)
        services = Decimal(get('elig.farm_related_service.income_share', '2026-12-07', 'fca_farm_related_service'))
        self.assertFalse(Decimal('50') > services)
        self.assertTrue(Decimal('50.01') > services)
        direct = get('elig.processing_marketing.direct_extension', '2026-12-07', 'fca_processing_marketing_extension')
        self.assertEqual((direct['entity_throughput_percent'], direct['borrower_output_percent'], direct['operator']), ('20', '50', 'ge'))
        population = int(get('hmda.tract.county_population', '2026-10-07', 'hmda_property_census_tract'))
        self.assertFalse(30000 > population)
        self.assertTrue(30001 > population)
        changed = Decimal(get('trid.revision.aggregate_changed_circumstance', '2026-10-07', 'trid_aggregate_changed_circumstance'))
        self.assertFalse(Decimal('10') > changed)
        self.assertTrue(Decimal('10.01') > changed)
        construction = get('trid.revision.construction_delay', '2026-10-07', 'trid_new_construction_revision')
        self.assertEqual((construction['expected_settlement_after_original_days'], construction['revision_before_consummation_days']), ('60', '60'))
        order = int(get('mla.active_duty.order_period', '2026-12-07', 'mla_active_duty_order'))
        self.assertFalse(30 > order)
        self.assertTrue(31 > order)
        reasons = int(get('ecoa.business_notice.reasons_request_days', '2026-10-07', 'ecoa_large_business_reason_request'))
        self.assertTrue(60 <= reasons)
        self.assertFalse(61 <= reasons)
        receipt = self.registry.lookup('trid.presumed_receipt.after_mailing', 'event_date', '2026-12-10', 'trid_presumed_receipt')
        self.assertEqual(receipt['value'], '3')

    def test_source_backed_pack_methods_remain_distinct(self):
        def get(key, scope, date='2026-12-07'):
            return self.registry.lookup(key, 'event_date', date, scope)['value']
        proxy = get('fcra.proxy.recalculation_timing', 'fcra_credit_score_proxy')
        self.assertEqual((proxy['recalculation_years'], proxy['external_cutoff_first_use_years']), ('2', '1'))
        self.assertIn('insufficient', proxy['extension'])
        tiers = get('fcra.tiered_pricing.thresholds', 'fcra_tiered_pricing')
        self.assertEqual((tiers['one_top_tier_maximum_tiers'], tiers['minimum_top_tiers_for_five_or_more']), ('4', '2'))
        self.assertEqual((tiers['top_group_min_percent'], tiers['top_group_max_percent']), ('30', '40'))
        factors = get('fcra.credit_score.maximum_key_factors', 'fcra_risk_notice_score_factors')
        self.assertEqual((factors['ordinary_maximum'], factors['maximum_with_enquiries']), ('4', '5'))
        options = get('ecoa.notice.conditional_options', 'ecoa_notice_options', '2026-10-07')
        self.assertEqual((options['small_volume_max_applications'], options['no_inquiry_days']), ('150', '30'))
        self.assertIn('inquiry contemplated', options['condition'])
        coverage = get('respa.temporary_and_vacant.coverage', 'respa_temporary_vacant')
        self.assertEqual((coverage['construction_operator'], coverage['vacant_land_operator']), ('ge', 'le'))
        fractions = get('respa.escrow.calculation_fractions', 'respa_escrow_calculation')
        self.assertEqual((fractions['maximum_cushion_denominator'], fractions['monthly_annual_payment_denominator']), ('6', '12'))
        installments = get('mla.consumer_credit.installments', 'mla_consumer_credit')
        self.assertEqual((installments['installments'], installments['installments_operator'], installments['alternative']), ('4', 'gt', 'finance_charge'))
        self.assertEqual(get('brr.independent_evaluators.minimum_count', 'fca_credit_review_evaluation'), '3')
        self.assertEqual(get('cev.fca.income_capacity_threshold', 'fca_income_capacity_evaluation'), '250000')
        flood = self.registry.lookup('fzd.force_placement.notice_period', 'event_date', '2026-10-07', 'fca_flood_force_placement')
        self.assertEqual(flood['value'], '45')
        hmda = self.registry.lookup('hmda.partial_exemption.origination_threshold', 'event_date', '2026-10-07', 'hmda_partial_exemption')
        self.assertTrue(499 < int(hmda['value']))
        self.assertFalse(500 < int(hmda['value']))

    def test_resale_days_and_increase_are_separate_boundaries(self):
        rows = self.registry.lookup('hpml.resale_appraisal_conditions', 'event_date', '2026-10-07', 'hpml_resale_appraisal')['value']
        def threshold(days):
            return next((Decimal(x['increase_percent']) for x in rows if int(x['days_min']) <= days <= int(x['days_max'])), None)
        self.assertEqual([threshold(x) for x in (90, 91, 180, 181)], [Decimal('10'), Decimal('20'), Decimal('20'), None])
        for days in (90, 91):
            limit = threshold(days)
            self.assertFalse(limit > limit)
            self.assertTrue(limit + Decimal('.01') > limit)

    def test_ecoa_notice_and_waived_no_closing_are_distinct(self):
        row = self.registry.lookup('ecoa.valuation_copy_requirements', 'event_date', '2026-12-10', 'ecoa_first_lien_dwelling')['value']
        self.assertEqual(row['notice_business_days'], '3')
        self.assertEqual(row['waived_no_closing_days'], '30')
        self.assertIn('whichever is earlier', row['delivery'])
        self.assertIn('waiver', row)
        self.assertNotIn('all withdrawn applications', row['waived_no_closing_trigger'])
        timing = self.registry.lookup('ecoa.action_notice_timing', 'event_date', '2026-10-07', 'ecoa_action_notice')['value']
        self.assertEqual((timing['completed_application_days'], timing['counteroffer_days']), ('30', '90'))
        self.assertEqual(timing['completed_application_trigger'], 'receipt_of_completed_application')
        self.assertEqual(timing['counteroffer_condition'], 'not_expressly_accepted_or_used')
        trid = self.registry.lookup('trid.loan_estimate_timing', 'event_date', '2026-10-07', 'trid_loan_estimate')['value']
        self.assertEqual((trid['application_notice_business_days'], trid['before_consummation_business_days']), ('3', '7'))
        self.assertNotEqual(trid['application_calendar'], trid['before_consummation_calendar'])
        self.assertEqual(trid['act'], 'deliver_or_place_in_mail')

    def test_reviewed_deadline_rows_and_hmda_annual_source(self):
        expected = {
            'dl_04.row_4', 'dl_04_receipt.row_5', 'dl_05.row_6', 'dl_06.row_7',
            'dl_07a.row_8', 'dl_07b.row_9', 'dl_09.row_4', 'dl_09a.row_5',
            'dl_09a.row_6', 'dl_11.row_8', 'dl_15.row_16', 'dl_16.row_17',
            'dl_16_waiting.row_18', 'dl_16_not_closed.row_19', 'dl_18.row_20',
            'dl_19.row_21', 'dl_20.row_22', 'dl_21.row_23', 'dl_22.row_24',
            'dl_23.row_25', 'dl_31.row_26',
        }
        self.assertTrue({'deadline.' + x for x in expected} <= self.registry.settings.keys())
        def value(key, date):
            return self.registry.lookup('deadline.' + key, 'event_date', date, 'native_deadline')['value']
        self.assertEqual(value('dl_20.row_22', '2026-12-07')['legal_event'], 'before committee meeting')
        self.assertEqual(value('dl_21.row_23', '2026-12-07')['legal_event'], 'after the meeting')
        self.assertEqual(value('dl_31.row_26', '2026-10-07')['legal_event'], 'end of calendar quarter of final action')
        self.assertIn('later determination', value('dl_15.row_16', '2026-10-07')['legal_event'])
        with (ROOT / 'inventory/regulatory.csv').open(newline='', encoding='utf-8') as stream:
            dl32 = [r for r in csv.DictReader(stream) if 'Deadline DL-32: days =' in r['reason']]
        self.assertTrue(dl32)
        self.assertTrue(all(r['disposition'] == 'unresolved' for r in dl32))
        self.assertTrue(all(r['source'] == 'hmda-1003-5' for r in dl32))
        annual = self.registry.lookup('hmda.annual_reporting', 'event_date', '2026-12-10', 'hmda_annual_reporting')
        self.assertEqual((annual['reference'], annual['value']['month_day'], annual['value']['weekend']),
                         ('hmda-1003-5', '03-01', 'next_monday'))
