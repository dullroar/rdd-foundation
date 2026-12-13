from decimal import Decimal
import json
import hashlib
from pathlib import Path
import tempfile
import unittest

from foundation.reconcile import reconcile
from foundation.settings import convert_rate, load_registry, RegistryError


ROOT = Path(__file__).resolve().parents[1]


class RegulatoryTests(unittest.TestCase):
    def setUp(self):
        self.registry = load_registry(ROOT / 'config/lending.yaml',
                                      {'hpml-2026', 'hpml-2027', 'atr-qm-2027',
                                       'ecfr-12-cfr-1026-supplement-i-2026-12-10',
                                       'ecfr-12-cfr-1026-35-2026-10-07',
                                       'ecfr-12-cfr-614-4353-2026-12-07',
                                       'ecfr-12-cfr-614-4932-2026-12-10',
                                       'ecfr-12-cfr-628-appendix-a-2026-12-10',
                                       'fhfa-national-2026', 'fhfa-national-2027',
                                       'fhfa-county-2027', 'nfip-61-6'}, set())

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
                           self.registry.settings.keys())
        self.assertGreaterEqual(result['reviewed_count'], 2)
        self.assertGreater(len(result['unreviewed']), 0)
        with tempfile.TemporaryDirectory() as directory:
            bad = Path(directory) / 'bad.csv'
            bad.write_text('site_id,disposition,key,reader,reason\nmissing,mapped,x,r,reason\n')
            with self.assertRaises(ValueError):
                reconcile(ROOT / 'inventory/candidates.csv', bad, self.registry.settings.keys())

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
        self.assertEqual(self.registry.lookup('hpml.fhfa.county_limits', 'rate_set_date', '2026-12-31', 'conforming_limit_county')['status'], 'review_required')
        self.assertEqual(self.registry.lookup(key, 'consummation_date', '2027-01-01', 'conforming_limit_national_one_unit')['status'], 'review_required')
