"""Validate the frozen issue ledger and later evidence-backed results."""
import csv
from collections import Counter
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import urlparse

from jsonschema import Draft202012Validator

SEED_SHA256 = 'c13abd732a93f07ac7f8a59ee09e3374f4fecb4a463aef8ffb725aa4c8b8c55d'
SCHEMA_SHA256 = '0dc232d8381d51ef32e8745766bdf6d724bc700ddda3cc89889863607690b1e9'
SCHEMA_CANONICAL_SHA256 = 'c2238487e89f55059ba490bbe8b3be8b79c9ddf7ffa2ed20f205c1545dbc74c5'
FIELDS = ('seed_id', 'repository', 'baseline_status', 'heading_or_file_id', 'first_action',
          'lender_decision', 'proposed_key_family', 'pinned_issue')
PINS = {'reg-driven-los-poc': 'a6524b643334cd856f5235e09a86f9e7f846d0db',
        'compliance_poc': '2878a0cb6e3abfe352712c4ed22a962b335e15ef'}
DECISIONS = {f'D{i:02d}' for i in range(1, 26)}
DOMAINS = {'elig', 'terr', 'cev', 'llim', 'brr', 'fzd', 'hpml', 'trid', 'atr', 'ecoa',
           'vmi', 'hmda', 'fcra', 'esign', 'ybs', 'hvcre', 'respa', 'mla', 'auditor', 'unresolved'}


def verify_native_issue_files(rows, baseline, roots):
    """Check each issue file against its frozen census digest."""
    files = {(r['repository'], r['path']): r['sha256'] for r in baseline['files']}
    checked = set()
    for row in rows:
        repo = row['repository']
        prefix = f"/dullroar/{repo}/blob/{PINS[repo]}/"
        url = urlparse(row['pinned_issue'])
        if url.netloc != 'github.com' or not url.path.startswith(prefix):
            raise ValueError('invalid pinned issue locator')
        relative = url.path.removeprefix(prefix)
        native = 'los' if repo == 'reg-driven-los-poc' else 'compliance'
        key = (native, relative)
        if key in checked:
            continue
        checked.add(key)
        root = Path(roots[repo]).resolve(strict=True)
        path = (root / relative).resolve(strict=True)
        if not path.is_relative_to(root) or key not in files or hashlib.sha256(path.read_bytes()).hexdigest() != files[key]:
            raise ValueError('pinned native issue file digest mismatch')


def read_seed(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SEED_SHA256:
        raise ValueError('frozen issue seed digest mismatch')
    with io.StringIO(raw.decode('utf-8'), newline='') as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError('issue seed fields differ')
        rows = list(reader)
    if (len(rows) != 386 or len({r['seed_id'] for r in rows}) != 386 or
            len({(r['repository'], r['pinned_issue']) for r in rows}) != 386):
        raise ValueError('missing or duplicate frozen issues')
    counts = Counter((r['repository'], r['baseline_status']) for r in rows)
    if counts != {('reg-driven-los-poc', 'open'): 9, ('reg-driven-los-poc', 'deferred'): 54,
                  ('compliance_poc', 'open'): 173, ('compliance_poc', 'deferred'): 150}:
        raise ValueError('frozen issue counts differ')
    actions = Counter(r['first_action'] for r in rows)
    if actions != {'Proof': 131, 'Decision': 85, 'Trace': 13, 'Build': 60, 'Authority': 72, 'Boundary': 25}:
        raise ValueError('frozen action counts differ')
    if sum(bool(r['lender_decision']) for r in rows) != 126 or any(
            r['lender_decision'] not in DECISIONS for r in rows if r['lender_decision']) or any(
            not r['lender_decision'] for r in rows if r['first_action'] == 'Decision'):
        raise ValueError('frozen decision assignments differ')
    return rows


def validate_ledger(root, registry, *, native=False):
    root = Path(root)
    rows = read_seed(root / 'inventory/issues.csv')
    with (root / 'inventory/policy.csv').open(encoding='utf-8', newline='') as stream:
        links = [r for r in csv.DictReader(stream) if r['kind'] == 'lender_seed']
    selected = {r['seed_id']: r for r in rows if r['lender_decision']}
    if len(links) != 126 or len({r['id'] for r in links}) != 126 or {r['id'] for r in links} != set(selected):
        raise ValueError('missing or duplicate issue decision links')
    for link in links:
        seed = selected[link['id']]
        if ((link['decision_id'], link['disposition'], link['reader'], link['native_path'], link['reason']) !=
                (seed['lender_decision'], seed['first_action'], seed['repository'], seed['pinned_issue'], seed['heading_or_file_id'])):
            raise ValueError('stale issue decision link')
        setting = registry.settings.get(link['key'])
        if not setting or not any(link['decision_id'] in r.get('decisions', []) for r in setting['rows']):
            raise ValueError('issue link names an unowned setting')
    schema_bytes = (root / 'contracts/issue-disposition.json').read_bytes()
    if hashlib.sha256(schema_bytes).hexdigest() != SCHEMA_SHA256:
        raise ValueError('issue disposition schema digest mismatch')
    schema = json.loads(schema_bytes)
    Draft202012Validator.check_schema(schema)
    if native:
        from foundation.census import recount_issues
        baseline = json.loads((root / 'inventory/baseline.json').read_text(encoding='utf-8'))
        los, compliance = (os.environ.get('RDD_LOS_BASE'), os.environ.get('RDD_COMPLIANCE_BASE'))
        if not los or not compliance:
            raise ValueError('both native issue pins are required for export')
        for path, repo in ((los, 'reg-driven-los-poc'), (compliance, 'compliance_poc')):
            revision = subprocess.run(['git', '-C', path, 'rev-parse', 'HEAD'], check=True,
                                      stdout=subprocess.PIPE).stdout.decode().strip()
            if revision != PINS[repo]:
                raise ValueError('native issue revision mismatch')
        verify_native_issue_files(rows, baseline, {'reg-driven-los-poc': los, 'compliance_poc': compliance})
        expected = {(r['repository'], r['path'], r['status']): r['count'] for r in baseline['issue_counts']}
        if recount_issues(root / 'inventory/issues.csv', los, compliance) != expected:
            raise ValueError('native issue census differs')
    return rows


def validate_results(document, seed_rows, schema, settings, decision_links, verified_evidence=None):
    """Check per-repository results against the frozen ledger and trusted evidence.

    verified_evidence is supplied by an independent evidence verifier. Entries
    bind record id, repository, revision, scope, and verified evidence kinds.
    Without that verifier no closure or implemented lender claim can pass.
    """
    serialized = io.StringIO(newline='')
    writer = csv.DictWriter(serialized, fieldnames=FIELDS, lineterminator='\n')
    try:
        writer.writeheader()
        writer.writerows(seed_rows)
    except (ValueError, TypeError, KeyError) as exc:
        raise ValueError('invalid frozen seed rows') from exc
    if hashlib.sha256(serialized.getvalue().encode('utf-8')).hexdigest() != SEED_SHA256:
        raise ValueError('incomplete or stale frozen seed rows')
    schema_data = json.dumps(schema, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')
    if hashlib.sha256(schema_data).hexdigest() != SCHEMA_CANONICAL_SHA256:
        raise ValueError('untrusted issue result schema')
    errors = list(Draft202012Validator(schema).iter_errors(document))
    if errors:
        raise ValueError('invalid issue result schema')
    if document['baseline_sha256'] != SEED_SHA256:
        raise ValueError('stale issue baseline')
    repo = document['repository']
    expected = {r['seed_id']: r for r in seed_rows if r['repository'] == repo}
    all_seed_ids = {r['seed_id'] for r in seed_rows}
    records = document['records']
    ids = [r['id'] for r in records]
    if len(ids) != len(set(ids)):
        raise ValueError('duplicate result identity')
    seeds = [r for r in records if r['kind'] == 'seed']
    if len(seeds) != len(expected) or {r['seed_id'] for r in seeds} != set(expected):
        raise ValueError('missing or duplicate seed result')
    trusted = verified_evidence or {}
    for r in records:
        if r['repository'] != repo or any(not str(r[k]).strip() for k in ('id', 'domain', 'owner', 'reading', 'scope')):
            raise ValueError('missing owner, reading, scope or wrong repository')
        if r['domain'] not in DOMAINS:
            raise ValueError('unknown issue domain')
        if r['kind'] == 'delta':
            if r['seed_id'] is not None or r['id'] in all_seed_ids or r['planned_route'] != 'delta':
                raise ValueError('delta must not claim a baseline identity')
        else:
            seed = expected.get(r['seed_id'])
            if seed is None or (r['kind'] == 'seed' and r['id'] != r['seed_id']):
                raise ValueError('orphan or invalid seed identity')
            if r['kind'] == 'child' and r['id'] in all_seed_ids:
                raise ValueError('child cannot replace a baseline identity')
            if (r['locator'], r['native_identity'], r['planned_route']) != (seed['pinned_issue'], seed['heading_or_file_id'], seed['first_action']):
                raise ValueError('stale native issue reference')
            if repo == 'compliance_poc' and r['domain'] not in ('unresolved', Path(urlparse(seed['pinned_issue']).path).stem):
                raise ValueError('issue domain differs from native issue file')
            if seed['lender_decision'] and seed['lender_decision'] not in r['decision_ids']:
                raise ValueError('missing issue decision')
            if seed['lender_decision']:
                link = decision_links.get(seed['seed_id'])
                if (not link or link.get('decision_id') != seed['lender_decision'] or
                        link.get('key') not in r['configuration_keys']):
                    raise ValueError('issue result omits its assigned control')
            if r['native_revision'] == PINS[repo] and r['native_status'] not in ('unknown', seed['baseline_status']):
                raise ValueError('native status differs at frozen revision')
        for key in r['configuration_keys']:
            setting = settings.get(key)
            if not setting or not any(d in row.get('decisions', []) for row in setting['rows'] for d in r['decision_ids']):
                raise ValueError('unknown or unowned configuration key')
        if r['decision_ids'] and not r['configuration_keys']:
            raise ValueError('decision requires derived setting key')
        if any(not any(any(d in row.get('decisions', []) for row in settings[key]['rows'])
                       for key in r['configuration_keys']) for d in r['decision_ids']):
            raise ValueError('decision lacks an owned configuration key')
        if r['status'] in ('open', 'deferred') and not r['residual_gap'].strip():
            raise ValueError('open issue requires residual gap')
        if r['status'] == 'out_of_scope' and not r['residual_gap'].strip():
            raise ValueError('out of scope requires an explicit boundary')
        if r['lender_choice_implemented'] and not r['decision_ids']:
            raise ValueError('implemented lender choice requires a decision')
        status_changed = (r['kind'] != 'delta' and r['native_revision'] != PINS[repo] and
                          r['native_status'] not in ('unknown', expected[r['seed_id']]['baseline_status']))
        if r['status'] in ('resolved', 'out_of_scope') or r['lender_choice_implemented'] or status_changed:
            evidence = [trusted.get(ref) for ref in r['evidence_refs']]
            if not evidence or any(not isinstance(e, dict) or e.get('record_id') != r['id'] or
                    e.get('repository') != repo or e.get('revision') != r['native_revision'] or
                    e.get('scope') != r['scope'] or e.get('verified') is not True or
                    not isinstance(e.get('locator'), str) or not e['locator'].strip() or
                    not isinstance(e.get('sha256'), str) or not re.fullmatch(r'[0-9a-f]{64}', e['sha256'])
                    for e in evidence):
                raise ValueError('closure requires independently verified scoped evidence')
            kinds = {e.get('kind') for e in evidence}
            if status_changed and not any(e.get('kind') == 'native_status' and
                                          e.get('native_status') == r['native_status'] for e in evidence):
                raise ValueError('changed native status requires verified evidence')
            if r['status'] == 'resolved' and (r['native_status'] != 'closed' or
                    r['native_revision'] == PINS[repo] or not {'native_status', 'regression'} <= kinds or
                    not any(e.get('kind') == 'regression' and e.get('result') == 'passed' for e in evidence)):
                raise ValueError('closure requires native status and regression proof')
            if r['status'] == 'resolved' and r['planned_route'] == 'Authority' and not any(
                    e.get('kind') == 'authority' and e.get('authority_id') in r['authority_refs'] for e in evidence):
                raise ValueError('authority closure requires verified authority')
            if r['status'] == 'out_of_scope' and 'boundary' not in kinds:
                raise ValueError('scope exclusion requires verified boundary')
            if r['lender_choice_implemented'] and not all(any(e.get('kind') == 'reader_mutation' and
                    e.get('result') == 'passed' and e.get('decision_id') == d and e.get('key') in r['configuration_keys'] and
                    (r['kind'] == 'delta' or d != expected[r['seed_id']]['lender_decision'] or
                     e.get('key') == decision_links[r['seed_id']]['key']) and
                    any(row.get('id') == e.get('row_id') and d in row.get('decisions', [])
                        for row in settings[e['key']]['rows']) for e in evidence) for d in r['decision_ids']):
                raise ValueError('lender assumption lacks reader mutation proof')
    for r in seeds:
        if r['status'] == 'resolved' and any(c['kind'] == 'child' and c['seed_id'] == r['seed_id'] and
                                            c['status'] != 'resolved' for c in records):
            raise ValueError('resolved parent has open child')
    return {'baseline_count': len(seeds), 'children': sum(r['kind'] == 'child' for r in records),
            'deltas': sum(r['kind'] == 'delta' for r in records)}
