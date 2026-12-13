"""Check the frozen reader boundary and actual native selection semantics."""

import csv
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import yaml

from foundation.census import _digest, _row, _structured_rows
from foundation.reconcile import load_policy_registry, validate_reader_boundaries, validate_reader_sources

ROOT = Path(__file__).resolve().parents[1]


def rows(path):
    with path.open(newline='', encoding='utf-8') as stream:
        reader = csv.DictReader(stream)
        return reader.fieldnames, list(reader)


def write(path, fields, values):
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(values)


class ReaderCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        index = json.loads((ROOT / 'authorities/index.json').read_text())
        sources = {r['request_id'] for r in index['requests'] if r['status'] == 'acquired'}
        sources.update(r['source']['id'] for r in index['records'] if r.get('source', {}).get('id'))
        decisions = set(json.loads((ROOT / 'inventory/baseline.json').read_text())['decision_hashes'])
        decisions.update(f'D{i:02d}' for i in range(1, 26))
        cls.registry = load_policy_registry(ROOT, sources, decisions)
        cls.fields, cls.policy = rows(ROOT / 'inventory/policy.csv')

    def test_inventory_rejects_omissions_and_bad_reader_evidence(self):
        candidates = ROOT / 'inventory/candidates.csv'
        ledger = ROOT / 'inventory/dispositions.csv'
        self.assertEqual(validate_reader_boundaries(candidates, ROOT / 'inventory/policy.csv', ledger), 205)
        for group in ('los_parameter:', 'pack_alias:', 'los_symbolic_deadline:'):
            altered = deepcopy(self.policy)
            item = next(row for row in altered if row['kind'] == 'reader_boundary' and row['id'].startswith(group))
            altered.remove(item)
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / 'policy.csv'
                write(path, self.fields, altered)
                with self.assertRaisesRegex(ValueError, 'incomplete or changed'):
                    validate_reader_boundaries(candidates, path, ledger)
        for field, value, message in [('reader', '', 'unbound reader'),
                                      ('value_sha256', '0' * 64, 'stale reader')]:
            altered = deepcopy(self.policy)
            item = next(row for row in altered if row['kind'] == 'reader_boundary')
            item[field] = value
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / 'policy.csv'
                write(path, self.fields, altered)
                with self.assertRaisesRegex(ValueError, message):
                    validate_reader_boundaries(candidates, path, ledger)
        altered = deepcopy(self.policy)
        item = next(row for row in altered if row['kind'] == 'reader_boundary' and row['key'])
        item['key'] = ''
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'policy.csv'
            write(path, self.fields, altered)
            with self.assertRaisesRegex(ValueError, 'target does not match'):
                validate_reader_boundaries(candidates, path, ledger)
        lf, altered_ledger = rows(ledger)
        item = next(row for row in self.policy if row['kind'] == 'reader_boundary')
        site = item['id'].split(':', 1)[1]
        next(row for row in altered_ledger if row['site_id'] == site)['disposition'] = 'excluded'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'dispositions.csv'
            write(path, lf, altered_ledger)
            with self.assertRaisesRegex(ValueError, 'unsupported reader exclusion'):
                validate_reader_boundaries(candidates, ROOT / 'inventory/policy.csv', path)
        altered = deepcopy(self.policy)
        altered.remove(next(row for row in altered if row['kind'] == 'reader_review_cohort'))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'policy.csv'
            write(path, self.fields, altered)
            with self.assertRaisesRegex(ValueError, 'review cohort is missing'):
                validate_reader_boundaries(candidates, path, ledger)
        altered = deepcopy(self.policy)
        altered.remove(next(row for row in altered if row['kind'] == 'reader_pack_file'))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'policy.csv'
            write(path, self.fields, altered)
            with self.assertRaisesRegex(ValueError, 'pack field cohort inventory'):
                validate_reader_boundaries(candidates, path, ledger)
        cf, candidate_rows = rows(candidates)
        pack_path = next(r['native_path'] for r in self.policy if r['kind'] == 'reader_pack_file')
        boundary_sites = {r['id'].split(':', 1)[1] for r in self.policy if r['kind'] == 'reader_boundary'}
        missing = next(r for r in candidate_rows if r['repository'] == 'compliance'
                       and r['path'] == pack_path and r['site_id'] not in boundary_sites)
        candidate_rows.remove(missing)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'candidates.csv'
            write(path, cf, candidate_rows)
            # The guard reads the paired regulatory inventory from the same directory.
            (Path(directory) / 'regulatory.csv').write_bytes((ROOT / 'inventory/regulatory.csv').read_bytes())
            with self.assertRaisesRegex(ValueError, 'pack field cohort is missing or stale'):
                validate_reader_boundaries(path, ROOT / 'inventory/policy.csv', ledger)

    def test_reader_sources_are_dated_and_protected(self):
        validate_reader_sources(self.registry.settings)
        for key, date, value in (
            ('atr.qm.portfolio.maximum_term_months', '2026-12-07', '360'),
            ('atr.qm.small_creditor.transfer_count', '2026-10-07', '2000'),
            ('atr.qm.small_creditor.higher_priced_spread', '2026-12-07', '3.5'),
            ('llim.transition.pre_effective_commitment', '2026-12-10', '2012-07-01'),
        ):
            setting = self.registry.settings[key]
            found = self.registry.lookup(key, setting['selector'], date, setting['scope'])
            self.assertEqual(found['status'], 'known')
            self.assertEqual(found['value'], value)
            self.assertEqual(self.registry.lookup(key, setting['selector'], '2027-01-01', setting['scope'])['status'], 'review_required')
        damaged = deepcopy(self.registry.settings)
        damaged['atr.qm.portfolio.maximum_term_months']['rows'][0]['value'] = '480'
        with self.assertRaisesRegex(ValueError, 'snapshot changed'):
            validate_reader_sources(damaged)

    def test_actual_los_dynamic_and_dated_readers(self):
        pin = os.environ.get('RDD_LOS_BASE')
        if not pin:
            self.skipTest('RDD_LOS_BASE is required for native reader replay')
        code = r'''
from datetime import date
import sqlite3
from types import SimpleNamespace
from los.deadlines.engine import _count
from los.errors import FactError
from los.params import Params
conn = sqlite3.connect(':memory:')
conn.row_factory = sqlite3.Row
conn.execute('CREATE TABLE parameter (parameter TEXT, parameter_version_id INTEGER, value TEXT, type TEXT, effective_from TEXT, effective_to TEXT)')
conn.execute("INSERT INTO parameter VALUES ('regime_c_notice_days', 1, '30', 'Int', '2026-01-01', '2026-12-31')")
conn.execute("INSERT INTO parameter VALUES ('regime_c_notice_days', 2, '20', 'Int', '2027-01-01', NULL)")
params = Params(conn)
rule = SimpleNamespace(spec_id='DL-12', days='regime_c_notice_days')
runtime = SimpleNamespace(params=params)
assert _count(runtime, rule, date(2026, 12, 31)) == 30
assert _count(runtime, rule, date(2027, 1, 1)) == 20
try:
    _count(runtime, rule, date(2025, 12, 31))
except FactError:
    pass
else:
    raise AssertionError('missing effective parameter must fail')
'''
        env = dict(os.environ, PYTHONPATH=str(Path(pin) / 'src'))
        subprocess.run([sys.executable, '-c', code], env=env, check=True, timeout=30)

    def test_frozen_native_inputs_match_complete_enumerable_boundary(self):
        los, compliance = os.environ.get('RDD_LOS_BASE'), os.environ.get('RDD_COMPLIANCE_BASE')
        if not los or not compliance:
            self.skipTest('RDD_LOS_BASE and RDD_COMPLIANCE_BASE are required for frozen input enumeration')
        for path, expected in ((los, 'a6524b643334cd856f5235e09a86f9e7f846d0db'),
                               (compliance, '2878a0cb6e3abfe352712c4ed22a962b335e15ef')):
            actual = subprocess.check_output(['git', '-C', path, 'rev-parse', 'HEAD'], text=True).strip()
            self.assertEqual(actual, expected)
        native = set()
        targets = set()
        for path in sorted((Path(los) / 'data/reference/parameters').glob('*.csv')):
            with path.open(newline='', encoding='utf-8') as stream:
                for line, row in enumerate(csv.DictReader(stream), 2):
                    record = _row('los', path.relative_to(los).as_posix(), f'row:{line}:column:3', 'csv_cell', row['value'])
                    native.add((record['site_id'], record['value_sha256']))
        bound = {(r['id'].split(':', 1)[1], r['value_sha256']) for r in self.policy
                 if r['kind'] == 'reader_boundary' and r['id'].startswith('los_parameter:')}
        self.assertEqual(native, bound)
        native = set()
        for path in sorted((Path(compliance) / 'compliance_mcp').glob('*/pack/manifest.yaml')):
            manifest = yaml.safe_load(path.read_text(encoding='utf-8'))
            relative = path.relative_to(compliance).as_posix()
            manifest_rows = {r['locator']: r for r in _structured_rows('compliance', relative, manifest)}
            for alias in manifest['files']:
                if alias in {'input_schema', 'decision_record_schema'}:
                    continue
                locator = '$/k' + _digest('files')[:16] + '/k' + _digest(alias)[:16]
                row = manifest_rows[locator]
                native.add((row['site_id'], row['value_sha256']))
                targets.add((path.parent / manifest['files'][alias]).relative_to(compliance).as_posix())
        bound = {(r['id'].split(':', 1)[1], r['value_sha256']) for r in self.policy
                 if r['kind'] == 'reader_boundary' and r['id'].startswith('pack_alias:')}
        self.assertEqual(native, bound)
        pack_files = {r['native_path']: r for r in self.policy if r['kind'] == 'reader_pack_file'}
        self.assertEqual(targets, set(pack_files))
        _, candidates = rows(ROOT / 'inventory/candidates.csv')
        by_path = {}
        for row in candidates:
            if row['repository'] == 'compliance' and row['path'] in targets:
                by_path.setdefault(row['path'], set()).add((row['site_id'], row['value_sha256']))
        for path in targets:
            raw = (Path(compliance) / path).read_bytes()
            self.assertIn(hashlib.sha256(raw).hexdigest(), pack_files[path]['reason'])
            native_rows = _structured_rows('compliance', path, yaml.safe_load(raw))
            self.assertEqual({(r['site_id'], r['value_sha256']) for r in native_rows}, by_path[path])

    def test_native_trid_pack_default_mutation(self):
        pin = os.environ.get('RDD_COMPLIANCE_BASE')
        if not pin:
            self.skipTest('RDD_COMPLIANCE_BASE is required for native pack replay')
        code = r'''
import hashlib
from pathlib import Path
import shutil
import tempfile
import yaml
import compliance_common.pack as pack
import compliance_mcp.trid.rules as rules
case = dict(closed_end=True, secured_by_real_property_or_cooperative_unit=True,
    consumer_purpose=True, consumer_natural_person=True, cd_changes_requiring_new_waiting_period=[],
    application_received_date='2026-05-07', consummation_date='2026-06-12',
    loan_estimate=dict(delivery_date='2026-05-12', delivery_method='in_person'),
    closing_disclosure=dict(delivery_date='2026-06-08', delivery_method='in_person'),
    charges=[dict(id='orig', category='zero_tolerance', disclosed_amount=1000, actual_amount=1000)])
def outcomes(result):
    return {r['rule_id']: r['outcome'] for r in result['rule_results']}
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    target = root / 'compliance_mcp/trid/pack'
    target.parent.mkdir(parents=True)
    shutil.copytree(rules.PACK_DIR, target)
    rules.PACK_DIR = target
    pack.REPO_ROOT = root
    before = outcomes(rules.evaluate_trid(case))
    threshold_path = target / 'thresholds.yaml'
    data = yaml.safe_load(threshold_path.read_text())
    data['records'][0]['default_creditor_open_days'].append('sat')
    threshold_path.write_text(yaml.safe_dump(data, sort_keys=False))
    manifest_path = target / 'manifest.yaml'
    manifest = yaml.safe_load(manifest_path.read_text())
    source = next(x for x in manifest['sources'] if x['id'] == 'pack-trid-thresholds')
    source['sha256'] = hashlib.sha256(threshold_path.read_bytes()).hexdigest()
    manifest_path.write_text(yaml.safe_dump(manifest, sort_keys=False))
    after = outcomes(rules.evaluate_trid(case))
    assert before['TRID-LE-3DAY'] == 'satisfied'
    assert after['TRID-LE-3DAY'] == 'not_satisfied'
    assert before['TRID-LE-7DAY'] == after['TRID-LE-7DAY']
    assert before['TRID-CD-3DAY'] == after['TRID-CD-3DAY']
'''
        env = dict(os.environ, PYTHONPATH=pin)
        subprocess.run([sys.executable, '-c', code], env=env, check=True, timeout=30)


if __name__ == '__main__':
    unittest.main()
