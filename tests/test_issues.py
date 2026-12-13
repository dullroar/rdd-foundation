"""Frozen issue identities and evidence-backed disposition checks."""
import csv
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from foundation.issues import PINS, SEED_SHA256, read_seed, validate_ledger, validate_results, verify_native_issue_files

ROOT = Path(__file__).resolve().parents[1]


class Registry:
    def __init__(self, settings):
        self.settings = settings


class IssueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seed = read_seed(ROOT / 'inventory/issues.csv')
        cls.schema = json.loads((ROOT / 'contracts/issue-disposition.json').read_text())
        with (ROOT / 'inventory/policy.csv').open(newline='', encoding='utf-8') as stream:
            cls.links = {r['id']: r for r in csv.DictReader(stream) if r['kind'] == 'lender_seed'}
        cls.settings = {}
        for link in cls.links.values():
            setting = cls.settings.setdefault(link['key'], {'rows': []})
            setting['rows'].append({'id': 'row-' + link['decision_id'], 'decisions': [link['decision_id']]})

    def document(self, repo='reg-driven-los-poc'):
        records = []
        for seed in self.seed:
            if seed['repository'] != repo:
                continue
            link = self.links.get(seed['seed_id'])
            records.append({'id': seed['seed_id'], 'kind': 'seed', 'seed_id': seed['seed_id'],
                            'repository': repo, 'domain': 'unresolved', 'native_identity': seed['heading_or_file_id'],
                            'locator': seed['pinned_issue'], 'owner': 'domain lead', 'reading': 'review required',
                            'planned_route': seed['first_action'], 'status': seed['baseline_status'],
                            'native_status': seed['baseline_status'], 'native_revision': PINS[repo],
                            'decision_ids': [seed['lender_decision']] if link else [], 'authority_refs': [],
                            'configuration_keys': [link['key']] if link else [], 'evidence_refs': [],
                            'residual_gap': 'native work not yet verified', 'scope': 'original issue',
                            'lender_choice_implemented': False})
        return {'version': '1', 'repository': repo, 'baseline_sha256': SEED_SHA256, 'records': records}

    def check(self, doc, evidence=None):
        return validate_results(doc, self.seed, self.schema, self.settings, self.links, evidence)

    def test_frozen_seed_and_links(self):
        self.assertEqual(len(self.seed), 386)
        self.assertEqual(len(self.links), 126)
        self.assertEqual(sum(r['first_action'] == 'Decision' for r in self.seed), 85)
        self.assertEqual(len(validate_ledger(ROOT, Registry(self.settings))), 386)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'issues.csv'
            path.write_bytes((ROOT / 'inventory/issues.csv').read_bytes() + b'\n')
            with self.assertRaisesRegex(ValueError, 'digest'):
                read_seed(path)

    def test_each_repo_requires_every_seed(self):
        self.assertEqual(self.check(self.document())['baseline_count'], 63)
        self.assertEqual(self.check(self.document('compliance_poc'))['baseline_count'], 323)
        for change in ('missing', 'duplicate', 'stale', 'empty_owner', 'extra_field'):
            doc = self.document()
            if change == 'missing': doc['records'].pop()
            if change == 'duplicate': doc['records'].append(deepcopy(doc['records'][0]))
            if change == 'stale': doc['records'][0]['locator'] += '-changed'
            if change == 'empty_owner': doc['records'][0]['owner'] = ' '
            if change == 'extra_field': doc['records'][0]['extra'] = 'forged'
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.check(doc)
        with self.assertRaisesRegex(ValueError, 'frozen seed rows'):
            validate_results(self.document(), self.seed[:-1], self.schema, self.settings, self.links)
        with self.assertRaisesRegex(ValueError, 'untrusted issue result schema'):
            validate_results(self.document(), self.seed, {}, self.settings, self.links)

    def test_missing_duplicate_and_stale_decision_links(self):
        with (ROOT / 'inventory/policy.csv').open(newline='', encoding='utf-8') as stream:
            reader = csv.DictReader(stream); fields = reader.fieldnames; original = list(reader)
        for change in ('missing', 'duplicate', 'wrong_decision', 'wrong_key'):
            rows = deepcopy(original)
            target = next(r for r in rows if r['kind'] == 'lender_seed')
            if change == 'missing': rows.remove(target)
            if change == 'duplicate': rows.append(deepcopy(target))
            if change == 'wrong_decision': target['decision_id'] = 'D99'
            if change == 'wrong_key': target['key'] = 'nonexistent.key'
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / 'inventory').mkdir(); (root / 'contracts').mkdir()
                (root / 'inventory/issues.csv').write_bytes((ROOT / 'inventory/issues.csv').read_bytes())
                (root / 'contracts/issue-disposition.json').write_bytes((ROOT / 'contracts/issue-disposition.json').read_bytes())
                with (root / 'inventory/policy.csv').open('w', newline='', encoding='utf-8') as stream:
                    writer = csv.DictWriter(stream, fieldnames=fields); writer.writeheader(); writer.writerows(rows)
                with self.subTest(change=change), self.assertRaises(ValueError):
                    validate_ledger(root, Registry(self.settings))

    def test_children_and_new_delta_do_not_change_denominator(self):
        doc = self.document()
        for name in ('child-a', 'child-b'):
            row = deepcopy(doc['records'][0]); row.update(id=name, kind='child')
            doc['records'].append(row)
        delta = deepcopy(doc['records'][0]); delta.update(id='new-delta', kind='delta', seed_id=None, planned_route='delta')
        doc['records'].append(delta)
        self.assertEqual(self.check(doc), {'baseline_count': 63, 'children': 2, 'deltas': 1})
        doc['records'][-2]['seed_id'] = 'no-such-parent'
        with self.assertRaisesRegex(ValueError, 'orphan'):
            self.check(doc)
        doc['records'][-2]['seed_id'] = 'child-a'
        with self.assertRaisesRegex(ValueError, 'orphan'):
            self.check(doc)

    def test_closure_and_scope_require_verified_evidence(self):
        doc = self.document(); row = next(r for r in doc['records'] if r['planned_route'] != 'Authority')
        row.update(status='resolved', native_status='closed', native_revision='1' * 40, evidence_refs=['status', 'test'])
        with self.assertRaisesRegex(ValueError, 'verified'):
            self.check(doc)
        def evidence(kind):
            return {'record_id': row['id'], 'repository': row['repository'], 'revision': row['native_revision'],
                    'scope': row['scope'], 'verified': True, 'kind': kind, 'locator': 'test or source',
                    'sha256': 'a' * 64, 'native_status': row['native_status'], 'result': 'passed'}
        proof = {'status': evidence('native_status'), 'test': evidence('regression')}
        self.assertEqual(self.check(doc, proof)['baseline_count'], 63)
        row['native_revision'] = PINS[row['repository']]
        with self.assertRaises(ValueError): self.check(doc, proof)
        row.update(status='out_of_scope', native_status='unknown', native_revision='1' * 40, evidence_refs=['boundary'])
        with self.assertRaises(ValueError): self.check(doc)
        self.check(doc, {'boundary': evidence('boundary')})

    def test_open_child_and_unverified_lender_choice_block_claims(self):
        doc = self.document(); row = next(r for r in doc['records'] if r['decision_ids'] and r['planned_route'] != 'Authority')
        row.update(lender_choice_implemented=True, evidence_refs=['mutation'], native_revision='1' * 40)
        with self.assertRaisesRegex(ValueError, 'verified'): self.check(doc)
        proof = {'mutation': {'record_id': row['id'], 'repository': row['repository'], 'revision': row['native_revision'],
                              'scope': row['scope'], 'verified': True, 'kind': 'reader_mutation',
                              'locator': 'test', 'sha256': 'a' * 64, 'result': 'passed',
                              'decision_id': row['decision_ids'][0], 'key': row['configuration_keys'][0],
                              'row_id': 'row-' + row['decision_ids'][0]}}
        self.check(doc, proof)
        proof['mutation']['key'] = 'wrong.key'
        with self.assertRaisesRegex(ValueError, 'mutation'): self.check(doc, proof)
        proof['mutation']['key'] = row['configuration_keys'][0]
        proof['mutation']['row_id'] = 'wrong-row'
        with self.assertRaisesRegex(ValueError, 'mutation'): self.check(doc, proof)
        proof['mutation']['row_id'] = 'row-' + row['decision_ids'][0]
        proof['mutation']['decision_id'] = 'D99'
        with self.assertRaisesRegex(ValueError, 'mutation'): self.check(doc, proof)
        settings = deepcopy(self.settings)
        settings['other.owned'] = {'rows': [{'id': 'other-row', 'decisions': row['decision_ids']}]}
        altered = deepcopy(doc)
        changed = next(r for r in altered['records'] if r['id'] == row['id'])
        changed['configuration_keys'] = ['other.owned']
        with self.assertRaisesRegex(ValueError, 'assigned control'):
            validate_results(altered, self.seed, self.schema, settings, self.links, proof)
        changed['configuration_keys'].append(row['configuration_keys'][0])
        proof['mutation'].update(decision_id=row['decision_ids'][0], key='other.owned', row_id='other-row')
        with self.assertRaisesRegex(ValueError, 'mutation'):
            validate_results(altered, self.seed, self.schema, settings, self.links, proof)
        row.update(lender_choice_implemented=False, status='resolved', native_status='closed', evidence_refs=['status', 'test'])
        proof = {ref: {'record_id': row['id'], 'repository': row['repository'], 'revision': row['native_revision'],
                       'scope': row['scope'], 'verified': True, 'kind': kind, 'locator': 'test or source',
                       'sha256': 'a' * 64, 'native_status': row['native_status'], 'result': 'passed'}
                 for ref, kind in [('status', 'native_status'), ('test', 'regression')]}
        child = deepcopy(row); child.update(id='child', kind='child', status='open', native_status='unknown', evidence_refs=[])
        doc['records'].append(child)
        with self.assertRaisesRegex(ValueError, 'open child'): self.check(doc, proof)

    def test_no_decision_and_fabricated_native_status_rejected(self):
        doc = self.document(); row = next(r for r in doc['records'] if not r['decision_ids'])
        row['lender_choice_implemented'] = True
        with self.assertRaisesRegex(ValueError, 'requires a decision'): self.check(doc)
        row['lender_choice_implemented'] = False
        row['native_status'] = 'closed'
        with self.assertRaisesRegex(ValueError, 'frozen revision'): self.check(doc)
        row['native_revision'] = '1' * 40
        with self.assertRaisesRegex(ValueError, 'verified'): self.check(doc)

    def test_changed_native_issue_bytes_are_stale_even_with_same_locator(self):
        seed = next(r for r in self.seed if r['repository'] == 'reg-driven-los-poc')
        relative = seed['pinned_issue'].split('/blob/' + PINS[seed['repository']] + '/', 1)[1].split('#', 1)[0]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / relative
            path.parent.mkdir(parents=True)
            path.write_bytes(b'native original')
            baseline = {'files': [{'repository': 'los', 'path': relative,
                                   'sha256': hashlib.sha256(b'native original').hexdigest()}]}
            roots = {'reg-driven-los-poc': directory}
            verify_native_issue_files([seed], baseline, roots)
            path.write_bytes(b'native changed')
            with self.assertRaisesRegex(ValueError, 'digest'):
                verify_native_issue_files([seed], baseline, roots)
