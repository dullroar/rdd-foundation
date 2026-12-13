"""Offline release, tamper, mutation and historical replay checks."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from copy import deepcopy

from foundation import release, sources
from foundation.reconcile import render_lender_register, validate_lender_controls
from foundation.settings import load_registry

ROOT = Path(__file__).resolve().parents[1]


def run_git(repo, *args):
    env = dict(os.environ, GIT_AUTHOR_NAME='RDD test', GIT_AUTHOR_EMAIL='rdd@example.invalid',
               GIT_COMMITTER_NAME='RDD test', GIT_COMMITTER_EMAIL='rdd@example.invalid',
               GIT_AUTHOR_DATE='2000-01-01T00:00:00+00:00', GIT_COMMITTER_DATE='2000-01-01T00:00:00+00:00')
    return subprocess.run(['git', '-C', str(repo), *args], check=True, capture_output=True, env=env).stdout


def commit(repo, message):
    run_git(repo, 'add', '-f', '-A')
    run_git(repo, '-c', 'commit.gpgsign=false', 'commit', '-q', '-m', message)
    return run_git(repo, 'rev-parse', 'HEAD').decode().strip()


def rebind(bundle):
    """Simulate an attacker rewriting untrusted manifest and lock checksums."""
    payload = bundle / 'suite_data'
    manifest_path = payload / 'manifest.json'
    manifest = json.loads(manifest_path.read_text())
    for item in manifest['core']['files']:
        raw = (payload / item['path']).read_bytes()
        item['bytes'], item['sha256'] = len(raw), release.sha(raw)
    manifest['bundle_id'] = release.sha(release.canonical(manifest['core']))
    raw = release.canonical(manifest)
    manifest_path.write_bytes(raw)
    lock_path = bundle / 'suite.lock.json'
    lock = json.loads(lock_path.read_text())
    lock['bundle_id'], lock['manifest_sha256'] = manifest['bundle_id'], release.sha(raw)
    lock['authority_sha256'] = release.sha((payload / 'authorities/index.json').read_bytes())
    lock_path.write_bytes(release.canonical(lock))


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not all(os.environ.get(k) for k in ('RDD_LOS_BASE', 'RDD_COMPLIANCE_BASE')):
            raise unittest.SkipTest('both pinned checkouts are required for release integration tests')
        cls.temp = tempfile.TemporaryDirectory(prefix='rdd-release-tests-')
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name)
        cls.repo = cls.root / 'source'
        cls.repo.mkdir()
        names = release.git(ROOT, 'ls-files', '--cached', '--others', '--exclude-standard', '-z').split(b'\0')
        for raw in names:
            if not raw:
                continue
            name = release.safe_path(raw.decode())
            src = sources.safe_file(ROOT, name)
            dst = cls.repo / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            dst.chmod(src.stat().st_mode & 0o777)
        run_git(cls.repo, 'init', '-q')
        cls.rev_a = commit(cls.repo, 'release A')
        cls.a = cls.root / 'release-a'
        cls.lock_a = release.export(cls.repo, cls.a)
        cls.anchor_a = release.sha((cls.a / 'suite.lock.json').read_bytes())
        # A single policy value changes. Regenerate the explicitly derived
        # human register; the vector remains a labeled baseline scenario.
        config = cls.repo / 'config/lending.yaml'
        text = config.read_text()
        start = text.index('  - key: lender.d07.material_owner\n')
        end = text.find('\n  - key:', start + 1)
        section = text[start:end]
        assert section.count("value: '10'") == 1
        text = text[:start] + section.replace("value: '10'", "value: '11'", 1) + text[end:]
        config.write_text(text)
        index = json.loads((cls.repo / 'authorities/index.json').read_text())
        baseline = json.loads((cls.repo / 'inventory/baseline.json').read_text())
        ids = {r['request_id'] for r in index['requests'] if r['status'] == 'acquired'}
        ids.update(r['source']['id'] for r in index['records'] if r.get('source', {}).get('id'))
        decisions = set(baseline['decision_hashes']) | {f'D{i:02d}' for i in range(1, 26)}
        registry = load_registry(config, ids, decisions)
        (cls.repo / 'docs/lender.md').write_text(render_lender_register(registry.settings, cls.repo / 'inventory/policy.csv'))
        cls.rev_b = commit(cls.repo, 'release B')
        cls.b = cls.root / 'release-b'
        cls.lock_b = release.export(cls.repo, cls.b)

    def test_clean_commits_and_offline_replay(self):
        self.assertNotEqual(self.rev_a, self.rev_b)
        self.assertEqual(self.lock_a['foundation_revision'], self.rev_a)
        self.assertEqual(self.lock_b['foundation_revision'], self.rev_b)
        self.assertEqual(self.lock_a['contract_version'], '1.0')
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(release.verify_bundle(self.a, self.anchor_a, self.rev_a), self.lock_a)
            self.assertEqual(release.verify_bundle(self.b, expected_revision=self.rev_b), self.lock_b)
        self.assertEqual(release.verify_bundle(self.a, self.anchor_a, self.rev_a), self.lock_a)
        self.assertNotEqual(self.lock_a['bundle_id'], self.lock_b['bundle_id'])

    def test_exact_two_consumer_mutation(self):
        a_payload, b_payload = self.a / 'suite_data', self.b / 'suite_data'
        names = {p.relative_to(a_payload).as_posix() for p in a_payload.rglob('*') if p.is_file()}
        self.assertEqual(names, {p.relative_to(b_payload).as_posix() for p in b_payload.rglob('*') if p.is_file()})
        changed_files = {name for name in names if (a_payload / name).read_bytes() != (b_payload / name).read_bytes()}
        self.assertEqual(changed_files, {'config/lending.yaml', 'config/lending.json', 'docs/lender.md',
                                         'projections/los.json', 'projections/compliance.json', 'manifest.json'})
        for consumer in ('los', 'compliance'):
            name = f'suite_data/projections/{consumer}.json'
            a = json.loads((self.a / name).read_text())
            b = json.loads((self.b / name).read_text())
            aa = {r['key']: r for r in a['settings']}
            bb = {r['key']: r for r in b['settings']}
            changed = [k for k in aa if aa[k] != bb[k]]
            self.assertEqual(changed, ['lender.d07.material_owner'])
            self.assertEqual(aa[changed[0]]['rows'][0]['value'], '10')
            self.assertEqual(bb[changed[0]]['rows'][0]['value'], '11')
            self.assertEqual(aa[changed[0]]['native_status'], 'review_required')
        self.assertEqual((self.a / 'suite_data/authorities/index.json').read_bytes(),
                         (self.b / 'suite_data/authorities/index.json').read_bytes())
        for path in ('projections/source-normalization.json', 'projections/native-files.json'):
            self.assertEqual((self.a / 'suite_data' / path).read_bytes(), (self.b / 'suite_data' / path).read_bytes())
        original = json.loads((self.a / 'suite_data/config/lending.json').read_text())
        altered = json.loads((self.b / 'suite_data/config/lending.json').read_text())
        for key in ('policy.native.ybs_young_max_age', 'policy.native.ybs_small_max_income'):
            self.assertEqual(next(x for x in original['settings'] if x['key'] == key),
                             next(x for x in altered['settings'] if x['key'] == key))

    def test_real_cli_check_and_dirty_export_rejection(self):
        proc = subprocess.run([sys.executable, str(self.repo / 'scripts/rdd_release.py'), '--check'],
                              cwd=self.repo, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(proc.stdout)['revision'], self.rev_b)
        path = self.repo / 'config/lending.yaml'
        try:
            path.write_text(path.read_text() + '\n')
            with self.assertRaisesRegex(ValueError, 'clean frozen'):
                release.export(self.repo, self.root / 'dirty-output')
            self.assertFalse((self.root / 'dirty-output').exists())
        finally:
            run_git(self.repo, 'checkout', '--', 'config/lending.yaml')
        with self.assertRaises(ValueError):
            release.export(self.repo, self.a)

    def test_same_size_restored_mtime_still_fails(self):
        path = self.repo / 'docs/release.md'
        original, stat = path.read_bytes(), path.stat()
        replacement = (b'X' if original[:1] != b'X' else b'Y') + original[1:]
        try:
            path.write_bytes(replacement)
            os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))
            with self.assertRaises(ValueError):
                release.frozen(self.repo)
        finally:
            path.write_bytes(original)
            os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))

    def test_atomic_promotion_failure_keeps_prior_release(self):
        destination = self.root / 'failed-promotion'
        before = (self.a / 'suite.lock.json').read_bytes()
        with patch('scripts.rdd_sources.rename_noreplace', side_effect=OSError('injected')):
            with self.assertRaises(OSError):
                release.export(self.repo, destination)
        self.assertFalse(destination.exists())
        self.assertEqual((self.a / 'suite.lock.json').read_bytes(), before)
        self.assertEqual(release.verify_bundle(self.a, self.anchor_a, self.rev_a), self.lock_a)

    def test_tamper_orphan_symlink_and_trust_anchor(self):
        for mode in ('byte', 'orphan', 'symlink', 'alias', 'projection', 'vector'):
            target = self.root / ('tamper-' + mode)
            shutil.copytree(self.a, target)
            if mode == 'byte':
                path = target / 'suite_data/config/lending.json'
                path.write_bytes(path.read_bytes() + b' ')
            elif mode == 'orphan':
                (target / 'suite_data/orphan').write_text('x')
            elif mode == 'symlink':
                (target / 'suite_data/unsafe').symlink_to('config/lending.yaml')
            elif mode == 'alias':
                path = target / 'suite_data/authorities/index.json'
                index = json.loads(path.read_text())
                alias = next(iter(index['aliases']))
                index['aliases'][alias] = '0' * 64
                path.write_bytes(release.canonical(index))
                rebind(target)
                with self.assertRaisesRegex(ValueError, 'trusted lock digest'):
                    release.verify_bundle(target, self.anchor_a, self.rev_a)
            elif mode == 'projection':
                path = target / 'suite_data/projections/los.json'
                data = json.loads(path.read_text())
                data['settings'].pop()
                path.write_bytes(release.canonical(data))
                rebind(target)
            else:
                path = target / 'suite_data/vectors/lender-mutations.json'
                data = json.loads(path.read_text())
                data['vectors'].pop()
                path.write_bytes(release.canonical(data))
                rebind(target)
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                release.verify_bundle(target)
        with self.assertRaisesRegex(ValueError, 'revision'):
            release.verify_bundle(self.a, self.anchor_a, '0' * 40)

    def test_unsafe_paths_and_historical_aliases(self):
        for path in ('../x', '/x', 'a/../x', 'a\\b', 'C:/escape', 'a//b', 'a/./b', 'a/\n'):
            with self.subTest(path=path), self.assertRaises(ValueError):
                release.safe_path(path)
        data = self.a / 'suite_data'
        index = json.loads((data / 'authorities/index.json').read_text())
        self.assertEqual(len(index['records']), 178)
        self.assertEqual(len(json.loads((data / 'projections/source-normalization.json').read_text())), 143)
        native = json.loads((data / 'projections/native-files.json').read_text())
        self.assertGreaterEqual(sum(r['repository'] == 'los' for r in native), 86)
        exclusions = json.loads((data / 'projections/native-exclusions.json').read_text())
        self.assertTrue(any(r['native_path'] == 'docs/institution/decisions.csv' and r['status'] == 'not_exported' for r in exclusions))
        self.assertTrue(any(r['native_path'] == 'data/reference/delegations.csv' and r['status'] == 'not_exported' for r in exclusions))
        self.assertFalse((data / 'native/los/docs/institution/decisions.csv').exists())
        self.assertFalse((data / 'native/los/data/reference/delegations.csv').exists())
        for row in index['records']:
            self.assertEqual(release.sha((data / 'authorities/objects' / row['sha256']).read_bytes()), row['sha256'])
        baseline = json.loads((data / 'inventory/baseline.json').read_text())
        record = next(r for r in baseline['files'] if r['repository'] == 'los' and r['path'] == 'data/reference/delegations.csv')
        record['sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'excluded native input differs'):
            release.native_inputs(baseline)

    def test_mutation_vectors_keep_unsafe_attempts_rejected(self):
        _, _, registry, _ = release.load_inputs(self.repo)
        vectors = json.loads((self.repo / 'vectors/lender-mutations.json').read_text())['vectors']
        self.assertEqual(len(vectors), 25)
        for vector in vectors:
            changed = deepcopy(registry.settings)
            row = next(r for r in changed[vector['key']]['rows'] if r['id'] == vector['row_id'])
            row['value'] = vector['mutation']
            if vector['decision'] == 'D07':
                self.assertTrue(validate_lender_controls(changed))
            else:
                with self.subTest(decision=vector['decision']), self.assertRaises(ValueError):
                    validate_lender_controls(changed)


    def test_issue_ledger_and_schema_are_sealed_without_plan_files(self):
        payload = self.a / 'suite_data'
        from foundation.issues import SEED_SHA256, SCHEMA_SHA256
        self.assertEqual(release.sha((payload / 'inventory/issues.csv').read_bytes()), SEED_SHA256)
        self.assertEqual(release.sha((payload / 'contracts/issue-disposition.json').read_bytes()), SCHEMA_SHA256)
        self.assertFalse((payload / 'plans').exists())
        release.verify_bundle(self.a, self.anchor_a)
        for name in ('inventory/issues.csv', 'contracts/issue-disposition.json'):
            with tempfile.TemporaryDirectory() as directory:
                target = Path(directory) / 'copy'
                shutil.copytree(self.a, target)
                path = target / 'suite_data' / name
                path.write_bytes(path.read_bytes() + b' ')
                rebind(target)
                with self.subTest(name=name), self.assertRaises(ValueError):
                    release.verify_bundle(target)


class ReleaseFormatTests(unittest.TestCase):
    def test_canonical_json_and_portable_paths(self):
        self.assertEqual(release.canonical({'b': '2', 'a': '1'}), b'{"a":"1","b":"2"}\n')
        self.assertEqual(release.safe_path('config/lending.json'), 'config/lending.json')
        for path in ('../x', '/x', 'a/../x', 'a\\b', 'C:/escape', 'a//b', 'a/./b', 'a/\n'):
            with self.subTest(path=path), self.assertRaises(ValueError):
                release.safe_path(path)


if __name__ == '__main__':
    unittest.main()
