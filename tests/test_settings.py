import copy
from decimal import Decimal
import tempfile
from pathlib import Path
import unittest

import yaml

from foundation.settings import RegistryError, convert_rate, event_local_date, inclusive_end_to_exclusive, load_registry


def row(ident, start, end, value, predecessor=''):
    return dict(id=ident, start=start, end=end, status='known', value=value,
                rationale='Synthetic test', review='reviewed', predecessor=predecessor)


def setting(key='limit', kind='law', reference='SRC-1'):
    return dict(key=key, kind=kind, type='decimal', unit='USD', selector='event_date',
                scope='loan', reference=reference, consumers=['los', 'review'], tests=['T-1'],
                operator='le', minimum='0', rows=[row('r1', '2026-01-01', '2027-01-01', '350000.00')])


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'lending.yaml'
        self.data = {'version': '1', 'settings': [setting()]}

    def load(self, data=None):
        self.path.write_text(yaml.safe_dump(self.data if data is None else data, sort_keys=False), encoding='utf-8')
        return load_registry(self.path, {'SRC-1', 'SRC-2'}, {'D01', 'D02'})

    def test_decimal_boundaries_and_amendment(self):
        item = self.data['settings'][0]
        item['rows'].insert(0, row('r2', '2027-01-01', '2028-01-01', '400000.00', 'r1'))
        registry = self.load()
        value = Decimal(registry.lookup('limit', 'event_date', '2026-12-31', 'loan')['value'])
        self.assertEqual([v <= value for v in (Decimal('349999.99'), Decimal('350000.00'), Decimal('350000.01'))], [True, True, False])
        self.assertEqual(registry.lookup('limit', 'event_date', '2027-01-01', 'loan')['row'], 'r2')
        self.assertEqual(registry.lookup('limit', 'event_date', '2028-01-01', 'loan')['status'], 'review_required')
        self.assertEqual(registry.lookup('limit', 'recorded_date', '2026-12-31', 'loan')['status'], 'review_required')

    def test_time_and_units(self):
        self.assertEqual(inclusive_end_to_exclusive('2024-02-29'), '2024-03-01')
        self.assertEqual(inclusive_end_to_exclusive('2026-12-31'), '2027-01-01')
        self.assertEqual(event_local_date('2027-01-01T00:30:00Z', 'America/Denver'), '2026-12-31')
        with self.assertRaises(RegistryError): event_local_date('2027-01-01T00:30:00', 'UTC')
        self.assertEqual(convert_rate('250', 'basis_point', 'percentage_point'), Decimal('2.50'))
        with self.assertRaises(RegistryError): convert_rate('1', 'percent', 'USD')
        with self.assertRaises(RegistryError): convert_rate('1', 'percent', 'percentage_point')
        long_value = '123456789012345678901234567890.12345678901234567890'
        self.assertEqual(str(convert_rate(long_value, 'percentage_point', 'basis_point')), '12345678901234567890123456789012.345678901234567890')
        self.assertEqual(convert_rate(str(convert_rate(long_value, 'percentage_point', 'basis_point')), 'basis_point', 'percentage_point'), Decimal(long_value))

    def test_dated_references_ongoing_and_distinct_clocks(self):
        item = self.data['settings'][0]
        item['selector'] = 'rate_set_date'
        item['rows'].append(row('r2', '2027-01-01', 'ongoing', '400000', 'r1'))
        item['rows'][1]['reference'] = 'SRC-2'
        registry = self.load()
        self.assertEqual(registry.lookup('limit', 'rate_set_date', '2026-12-31', 'loan')['reference'], 'SRC-1')
        self.assertEqual(registry.lookup('limit', 'rate_set_date', '2027-01-01', 'loan')['reference'], 'SRC-2')
        self.assertEqual(registry.lookup('limit', 'rate_set_date', '9999-12-31', 'loan')['value'], '400000')
        self.assertEqual(registry.lookup('limit', 'consummation_date', '2027-01-01', 'loan')['status'], 'review_required')
        item['rows'][1]['reference'] = 'D02'
        with self.assertRaisesRegex(RegistryError, '/settings/0/rows/1/reference'): self.load()
        del item['rows'][1]['end']
        with self.assertRaisesRegex(RegistryError, '/settings/0/rows/1'): self.load()

    def test_fhfa_reference_data_dates_and_source_overrides(self):
        item = setting('hpml.fhfa.national_one_unit', 'reference_data')
        item.update(selector='rate_set_date', scope='conforming_limit_national_one_unit')
        item['rows'][0].update(id='fhfa-2026', value='832750')
        item['rows'].append(row('fhfa-2027', '2027-01-01', '2028-01-01', '855400', 'fhfa-2026'))
        item['rows'][1]['reference'] = 'SRC-2'
        item['rows'].append(dict(id='fhfa-2028', start='2028-01-01', end='2029-01-01',
                                 status='unknown', rationale='Source not established',
                                 review='review required', predecessor='fhfa-2027'))
        registry = self.load({'version': '1', 'settings': [item]})
        lookup = lambda day: registry.lookup(item['key'], 'rate_set_date', day, item['scope'])
        self.assertEqual((lookup('2026-12-31')['value'], lookup('2026-12-31')['reference']), ('832750', 'SRC-1'))
        self.assertEqual((lookup('2027-01-01')['value'], lookup('2027-01-01')['reference']), ('855400', 'SRC-2'))
        self.assertEqual(lookup('2027-01-01')['kind'], 'reference_data')
        self.assertEqual(lookup('2028-01-01')['status'], 'review_required')
        self.assertEqual(lookup('2029-01-01')['status'], 'review_required')
        self.assertEqual(registry.lookup(item['key'], 'consummation_date', '2027-01-01', item['scope'])['status'], 'review_required')

    def test_reference_data_source_validation_and_legal_floor(self):
        item = setting('hpml.fhfa.national_one_unit', 'reference_data')
        data = {'version': '1', 'settings': [item]}
        for bad in ('missing', 'D01'):
            item['reference'] = bad
            with self.subTest(reference=bad), self.assertRaisesRegex(RegistryError, '/settings/0/reference'):
                self.load(data)
        item['reference'] = 'SRC-1'
        for bad in ('missing', 'D02'):
            item['rows'][0]['reference'] = bad
            with self.subTest(row_reference=bad), self.assertRaisesRegex(RegistryError, '/settings/0/rows/0/reference'):
                self.load(data)
        item['rows'][0]['reference'] = 'SRC-2'
        policy = setting('policy.limit', 'policy', 'D01')
        policy.update(floor=item['key'], restriction='maximum')
        policy['rows'][0]['id'] = 'policy-row'
        data['settings'].append(policy)
        with self.assertRaisesRegex(RegistryError, 'law or official interpretation'): self.load(data)

    def test_content_addressed_county_reference(self):
        item = setting('hpml.fhfa.county_limits', 'reference_data')
        item.update(type='object', unit='none', selector='rate_set_date', scope='conforming_limit_county')
        item.pop('operator'); item.pop('minimum')
        table = {'sha256': 'a' * 64, 'format': 'xlsx', 'sheet': 'first',
                 'area_keys': 'state FIPS and county FIPS',
                 'unit_columns': 'one, two, three and four units',
                 'unsupported': 'unknown area, unit count or product'}
        item['rows'][0]['value'] = table
        result = self.load({'version': '1', 'settings': [item]}).lookup(
            item['key'], 'rate_set_date', '2026-06-01', item['scope'])
        self.assertEqual(result['status'], 'known')
        self.assertEqual(result['kind'], 'reference_data')
        self.assertEqual(result['reference'], 'SRC-1')
        self.assertEqual(result['value'], table)

    def test_predecessor_chronology_and_advisory_floor(self):
        item = self.data['settings'][0]
        item['rows'].append(row('future', '2027-01-01', 'ongoing', '1'))
        item['rows'][0]['predecessor'] = 'future'
        with self.assertRaisesRegex(RegistryError, 'predecessor must end'): self.load()
        item['rows'][0]['predecessor'] = ''
        item['kind'] = 'guidance'
        policy = setting('policy.limit', 'policy', 'D01')
        policy.update(floor='limit', restriction='maximum')
        policy['rows'][0]['id'] = 'policy'
        self.data['settings'].append(policy)
        with self.assertRaisesRegex(RegistryError, 'law or official interpretation'): self.load()

    def test_dated_decision_reference_and_gap(self):
        item = setting('policy.limit', 'policy', 'D01')
        item['rows'].append(row('p2', '2028-01-01', 'ongoing', '2', 'r1'))
        item['rows'][1]['reference'] = 'D02'
        registry = self.load({'version': '1', 'settings': [item]})
        self.assertEqual(registry.lookup('policy.limit', 'event_date', '2027-07-01', 'loan')['status'], 'review_required')
        self.assertEqual(registry.lookup('policy.limit', 'event_date', '2028-01-01', 'loan')['reference'], 'D02')
        item['rows'][1]['reference'] = 'SRC-2'
        with self.assertRaisesRegex(RegistryError, '/settings/0/rows/1/reference'):
            self.load({'version': '1', 'settings': [item]})

    def test_returned_values_and_projections_are_isolated(self):
        item = self.data['settings'][0]
        item.update(type='object', unit='none'); item.pop('operator'); item.pop('minimum')
        item['rows'][0]['value'] = {'nested': ['original']}
        registry = self.load()
        registry.lookup('limit', 'event_date', '2026-01-01', 'loan')['value']['nested'].append('changed')
        registry.data['settings'][0]['rows'][0]['value']['nested'].append('changed')
        registry.settings['limit']['rows'][0]['value']['nested'].append('changed')
        self.assertEqual(registry.lookup('limit', 'event_date', '2026-01-01', 'loan')['value'], {'nested': ['original']})

    def test_native_units_and_selectors(self):
        for unit in ('month', 'count', 'ratio'):
            for selector in ('application_date', 'receipt_date', 'decision_date', 'rate_set_date', 'consummation_date', 'origination_date', 'settlement_date', 'booking_date'):
                item = setting(); item.update(unit=unit, selector=selector)
                with self.subTest(unit=unit, selector=selector):
                    self.assertEqual(self.load({'version': '1', 'settings': [item]}).lookup('limit', selector, '2026-01-01', 'loan')['status'], 'known')

    def test_policy_floor_and_gap(self):
        policy = setting('policy.limit', 'policy', 'D01')
        policy.update(floor='limit', restriction='maximum')
        policy['rows'] = [row('p1', '2026-06-01', '2027-06-01', '300000.00')]
        self.data['settings'].append(policy)
        registry = self.load()
        self.assertEqual(registry.lookup('policy.limit', 'event_date', '2026-06-01', 'loan')['kind'], 'policy')
        self.assertEqual(registry.lookup('policy.limit', 'event_date', '2027-01-01', 'loan')['status'], 'review_required')
        policy['rows'][0]['value'] = '350000.01'
        with self.assertRaisesRegex(RegistryError, 'policy row p1 weakens legal row r1'): self.load()

    def test_unknown_and_required_control(self):
        item = self.data['settings'][0]
        item['rows'][0].update(status='unknown')
        del item['rows'][0]['value']
        self.assertEqual(self.load().lookup('limit', 'event_date', '2026-02-01', 'loan')['status'], 'review_required')
        control = setting('control.mi2', 'policy', 'D01')
        control.update(type='boolean', unit='none')
        del control['operator']; del control['minimum']
        control['rows'][0].update(id='control', value='false')
        self.data['settings'].append(control)
        with self.assertRaisesRegex(RegistryError, 'required control'): self.load()

    def test_required_duty_and_unresolved_floor(self):
        legal = setting('duty')
        legal.update(type='boolean', unit='none'); legal.pop('operator'); legal.pop('minimum')
        legal['rows'][0].update(id='legal', value='true')
        policy = copy.deepcopy(legal)
        policy.update(key='policy.duty', kind='policy', reference='D01', floor='duty', restriction='required')
        policy['rows'][0].update(id='policy', value='false')
        self.data['settings'] = [legal, policy]
        with self.assertRaisesRegex(RegistryError, 'weakens legal row legal'): self.load()
        policy['rows'][0]['value'] = 'true'
        legal['rows'][0]['status'] = 'unknown'; del legal['rows'][0]['value']
        self.assertEqual(self.load().lookup('policy.duty', 'event_date', '2026-02-01', 'loan')['status'], 'review_required')

    def test_validation_locators(self):
        variants = []
        x = copy.deepcopy(self.data); x['settings'][0]['extra'] = 'x'; variants.append((x, '/settings/0'))
        x = copy.deepcopy(self.data); x['settings'][0]['reference'] = 'missing'; variants.append((x, '/settings/0/reference'))
        x = copy.deepcopy(self.data); x['settings'][0]['rows'][0]['value'] = '1e3'; variants.append((x, '/settings/0/rows/0/value'))
        x = copy.deepcopy(self.data); x['settings'][0]['rows'].append(row('r2', '2026-12-31', '2028-01-01', '1')); variants.append((x, 'overlapping'))
        x = copy.deepcopy(self.data); x['settings'][0]['rows'][0]['predecessor'] = 'r1'; variants.append((x, 'cycle'))
        x = copy.deepcopy(self.data); x['settings'][0]['rows'][0]['start'] = '2025-02-29'; variants.append((x, '/start'))
        x = copy.deepcopy(self.data); x['settings'][0]['unit'] = 'meters'; variants.append((x, '/settings/0/unit'))
        for data, message in variants:
            with self.subTest(message=message), self.assertRaisesRegex(RegistryError, message): self.load(data)

    def test_strict_yaml(self):
        for text in ('version: "1"\nversion: "1"\nsettings: []\n',
                     'version: 1\nsettings: []\n',
                     'version: "1"\nsettings: !!python/object:builtins.object {}\n',
                     'version: "1"\nsettings: &x []\nother: *x\n',
                     'version: "1"\nsettings: []\n<<: {}\n'):
            self.path.write_text(text, encoding='utf-8')
            with self.subTest(text=text), self.assertRaisesRegex(RegistryError, 'line'): load_registry(self.path, set(), set())

    def test_structured_values_and_choice(self):
        for typ, value in [('calendar', ['2024-02-29', '2026-07-04']),
                           ('table', [{'upper': '250000.00', 'rate': '1.5'}]),
                           ('object', {'roles': ['officer', 'examiner']}), ('choice', 'observed')]:
            item = setting(); item.update(type=typ, unit='none'); item.pop('operator'); item.pop('minimum')
            if typ == 'choice': item['choices'] = ['legal', 'observed']
            item['rows'][0]['value'] = value
            with self.subTest(typ=typ): self.assertEqual(self.load({'version': '1', 'settings': [item]}).lookup('limit', 'event_date', '2026-02-01', 'loan')['value'], value)
        item['rows'][0]['value'] = 'unsupported'
        with self.assertRaisesRegex(RegistryError, 'unsupported choice'): self.load({'version': '1', 'settings': [item]})


if __name__ == '__main__':
    unittest.main()
