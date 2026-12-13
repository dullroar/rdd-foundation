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

from foundation.reconcile import embedded_rule_candidate, reconcile
from foundation.settings import convert_rate, load_registry, RegistryError


ROOT = Path(__file__).resolve().parents[1]


class RegulatoryTests(unittest.TestCase):
    def setUp(self):
        index = json.loads((ROOT / 'authorities/index.json').read_text())
        sources = {x['request_id'] for x in index['requests'] if x['status'] == 'acquired'}
        sources.update(x['source']['id'] for x in index['records'] if x.get('source', {}).get('id'))
        self.sources = sources
        self.registry = load_registry(ROOT / 'config/lending.yaml', sources, set())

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
        seeds = read(ROOT / 'plans/rdd-foundation/reference/baseline.csv')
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
        self.assertEqual(self.registry.lookup(key, 'event_date', '2029-01-01', 'trid_precise_business_day')['status'], 'review_required')

    def test_limit_flood_and_hvcre_snapshot_boundaries(self):
        limit = self.registry.lookup('llim.borrower.maximum_fraction', 'event_date', '2026-12-07', 'fca_lending_limit')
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
        self.assertGreater(Decimal(autauga['I']), Decimal(autauga['F']))
        self.assertGreater(Decimal(aleutians['F']), Decimal(autauga['F']))
        self.assertGreater(Decimal(aleutians['I']), Decimal(aleutians['F']))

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

    def test_reviewed_deadline_rows_and_missing_hmda_source(self):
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
