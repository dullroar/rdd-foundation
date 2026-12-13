"""Build and verify the offline, content-addressed suite data release."""
import csv
import hashlib
import html
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tempfile

from foundation import sources
from foundation.catalog import validate_mapping
from foundation.reconcile import LENDER_CONTROLS, load_policy_registry, check_lender_register

VERSION = '1'
CONTRACT_VERSION = '1.0'
PREFIXES = ('authorities/', 'catalog/', 'config/', 'contracts/', 'inventory/', 'schemas/', 'vectors/')
EXACT = {'docs/lender.md'}
HASH = re.compile(r'[0-9a-f]{64}\Z')


def canonical(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode('utf-8')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def safe_path(name):
    if (not isinstance(name, str) or not name or '\\' in name or ':' in name or name.startswith('/') or
            any(ord(c) < 32 or ord(c) == 127 for c in name)):
        raise ValueError('invalid release path')
    parts = name.split('/')
    if any(p in ('', '.', '..') for p in parts) or PurePosixPath(name).as_posix() != name:
        raise ValueError('noncanonical release path')
    return name


def git(root, *args):
    return subprocess.run(['git', '-C', str(root), *args], check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE).stdout


def frozen(root):
    """Check HEAD, index, tracked payload bytes and untracked status before a build."""
    root = Path(root).resolve(strict=True)
    revision = git(root, 'rev-parse', 'HEAD').decode().strip()
    if not re.fullmatch(r'[0-9a-f]{40}', revision):
        raise ValueError('unsupported git revision')
    if git(root, 'status', '--porcelain=v1', '--untracked-files=all'):
        raise ValueError('release source must be a clean frozen commit')
    records = {}
    for entry in git(root, 'ls-files', '--stage', '-z').split(b'\0'):
        if not entry:
            continue
        header, raw_name = entry.split(b'\t', 1)
        mode, object_id, stage = header.decode('ascii').split()
        name = safe_path(raw_name.decode('utf-8'))
        if stage != '0' or mode not in ('100644', '100755'):
            raise ValueError('symlink, submodule or conflicted tracked input')
        data = sources.safe_file(root, name).read_bytes()
        blob = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
        if blob != object_id:
            raise ValueError(f'tracked input differs from frozen index: {name}')
        records[name] = sha(data)
    if not records or 'config/lending.yaml' not in records:
        raise ValueError('release inputs missing')
    return revision, records


def _load_archive(root):
    archive = root / 'authorities'
    index = sources.load_json(sources.safe_file(archive, 'index.json').read_text(encoding='utf-8'))
    ledger = sources.read_requests(root / 'inventory/source-requests.csv')
    sources.verify(index, archive, ledger)
    sources.check_baseline_inventory(index, root / 'inventory/baseline.json')
    from scripts.rdd_sources import acquisition
    if (root / 'inventory/acquisition.csv').read_bytes() != acquisition(index['requests']):
        raise ValueError('acquisition ledger differs from archive')
    for rec in index['records']:
        safe_path(rec['path']); safe_path(rec['manifest'])
    for rec in index['auxiliary']:
        safe_path(rec['path'])
    for request in index['requests']:
        if request['status'] == 'acquired':
            safe_path(request['path'])
    objects = {p.name for p in (archive / 'objects').iterdir()}
    referenced = {r['sha256'] for r in index['records'] + index['auxiliary']}
    referenced.update(r['sha256'] for r in index['requests'] if r['status'] == 'acquired')
    if objects != referenced or any(not HASH.fullmatch(x) for x in objects):
        raise ValueError('orphan or missing source object')
    return index


def normalized_lock(root, index):
    """Independently check the pinned builder normalization against raw objects."""
    aux = {r['path']: r['sha256'] for r in index['auxiliary']}
    obj = lambda digest: sources.safe_file(root / 'authorities', 'objects/' + digest).read_bytes()
    registry = sources.load_yaml(obj(aux['builders/sources.yaml']))
    locked = sources.load_yaml(obj(aux['builders/sources.lock.yaml']))['sources']
    source_defs = {}
    for domain in registry['domains'].values():
        for source in domain['sources']:
            old = source_defs.get(source['id'])
            if old is not None and old.get('select_regex', '') != source.get('select_regex', ''):
                raise ValueError('ambiguous normalization rule for source')
            source_defs[source['id']] = source
    records = {r['path']: r for r in index['records']}
    result = []
    for name, row in sorted(locked.items()):
        path = safe_path(row['domain_snapshot'])
        raw = obj(records[path]['sha256'])
        text = raw.decode('utf-8', errors='replace')
        text = re.sub(r'<(script|style)\b.*?</\1>', ' ', text, flags=re.S | re.I)
        text = html.unescape(re.sub(r'<[^>]+>', ' ', text))
        text = re.sub(r'\s+', ' ', text).strip()
        regex = source_defs.get(name, {}).get('select_regex')
        if regex:
            match = re.search(regex, text)
            if not match:
                raise ValueError(f'normalization selection missing: {name}')
            text = match.group(0)
        actual = sha(text.encode('utf-8'))
        if actual != row['normalized_sha256']:
            raise ValueError(f'normalized source digest mismatch: {name}')
        result.append({'id': name, 'path': path, 'raw_sha256': records[path]['sha256'],
                       'normalized_sha256': actual, 'as_of': row.get('as_of', ''),
                       'normalization': 'compliance-text-v1', 'selection_regex': regex or ''})
    return result


def load_inputs(root, *, sealed_native=False):
    root = Path(root)
    index = _load_archive(root)
    baseline = sources.load_json((root / 'inventory/baseline.json').read_text())
    ids = {r['request_id'] for r in index['requests'] if r['status'] == 'acquired'}
    ids.update(r['source']['id'] for r in index['records'] if r.get('source', {}).get('id'))
    decisions = set(baseline['decision_hashes']) | {f'D{i:02d}' for i in range(1, 26)}
    registry = load_policy_registry(root, ids, decisions, sealed_native=sealed_native)
    check_lender_register(registry.settings, root / 'inventory/policy.csv', root / 'docs/lender.md')
    validate_mapping(sources.load_json((root / 'catalog/mapping.json').read_text()), root)
    for name in ('request', 'response'):
        contract = sources.load_json((root / f'contracts/{name}.schema.json').read_text())
        if contract['properties']['version'].get('const') != CONTRACT_VERSION:
            raise ValueError(f'unsupported {name} contract version')
    check_mutation_vectors(root, registry)
    from foundation.issues import validate_ledger
    validate_ledger(root, registry, native=not sealed_native)
    return index, baseline, registry, normalized_lock(root, index)


def check_mutation_vectors(root, registry):
    data = sources.load_json((root / 'vectors/lender-mutations.json').read_text(encoding='utf-8'))
    if set(data) != {'version', 'vectors'} or data['version'] != VERSION or not isinstance(data['vectors'], list):
        raise ValueError('invalid lender mutation vector document')
    rows = data['vectors']
    if len(rows) != 25 or {r['decision'] for r in rows} != set(LENDER_CONTROLS):
        raise ValueError('incomplete lender mutation vector coverage')
    for row in rows:
        if (set(row) != {'decision', 'key', 'row_id', 'selector', 'scope', 'as_of', 'before', 'mutation',
                         'expected', 'projection_paths', 'evidence_status', 'limitation'} or
                row['as_of'] != '2027-03-03' or
                row['limitation'] != 'Synthetic Foundation contract; not native consumer enforcement.'):
            raise ValueError('malformed lender mutation vector')
        setting = registry.settings.get(row['key'])
        if setting is None:
            raise ValueError('mutation vector names an unknown key')
        matching = [r for r in setting['rows'] if r['id'] == row['row_id']]
        if (len(matching) != 1 or row['decision'] not in matching[0].get('decisions', []) or
                row['selector'] != setting['selector'] or row['scope'] != setting['scope'] or
                row['projection_paths'] != ['projections/los.json', 'projections/compliance.json'] or
                row['evidence_status'] != 'future_consumer_proof_required'):
            raise ValueError('lender mutation vector is stale or unowned')
        selected = registry.lookup(row['key'], row['selector'], row['as_of'], row['scope'])
        if selected.get('status') != 'known' or selected.get('row') != row['row_id']:
            raise ValueError('lender mutation vector does not select its owned row')
        if row['decision'] == 'D07':
            if (row['key'], row['before'], row['mutation'], row['expected']) != ('lender.d07.material_owner', '10', '11', 'projection_value_changes'):
                raise ValueError('unexpected mutable lender mutation')
        elif (row['before'] != matching[0]['value'] or row['mutation'] != 'disabled' or
              row['expected'] != 'reject_required_control_change'):
            raise ValueError('unsafe lender vector is not rejected')


def vector_catalog(root, registry):
    """Join exact catalog IDs and source IDs without asserting duty equivalence."""
    catalog = sources.load_json((root / 'catalog/mapping.json').read_text())['rows']
    examples = sources.load_json((root / 'vectors/domain-cases.json').read_text())['domains']
    directory = sources.load_json((root / 'contracts/directory.json').read_text())['domains']
    if len(examples) != 18 or {x['domain'] for x in examples} != {x['key'] for x in directory}:
        raise ValueError('native vectors do not cover the directory')
    native = []
    for item in examples:
        matches = [r for r in catalog if r['domain'] == item['domain'] and r['id'] == item['catalog_id']]
        if len(matches) != 1:
            raise ValueError('native vector catalog identity is ambiguous or missing')
        row = matches[0]
        authority = set(row.get('authority_source_ids', []))
        keys = sorted(key for key, setting in registry.settings.items()
                      if setting['reference'] in authority or any(r.get('reference') in authority for r in setting['rows']))
        native.append({'domain': item['domain'], 'catalog_id': item['catalog_id'], 'catalog_state': row['state'],
                       'authority_source_ids': sorted(authority), 'source_matched_setting_keys': keys,
                       'status': 'source_match_only_not_duty_proof'})
    mutations = sources.load_json((root / 'vectors/lender-mutations.json').read_text())['vectors']
    return {'version': VERSION, 'native_examples': native,
            'lender_examples': [{'decision': r['decision'], 'key': r['key'], 'row_id': r['row_id'],
                                 'status': r['evidence_status']} for r in mutations]}


def projection_specs(root, registry):
    """Produce data-only consumer contracts; unresolved native readers stay pending."""
    evidence = {}
    for filename in ('inventory/policy.csv', 'inventory/regulatory.csv'):
        with (root / filename).open(newline='', encoding='utf-8') as stream:
            for row in csv.DictReader(stream):
                key = row.get('key', '')
                if key and key in registry.settings and row.get('kind') != 'lender_seed':
                    evidence.setdefault(key, []).append({k: row.get(k, '') for k in
                        ('id', 'site_id', 'value_sha256', 'native_path', 'reader', 'disposition', 'reason', 'test')})
    result = {}
    for consumer in ('los', 'compliance'):
        rows = []
        for key, item in sorted(registry.settings.items()):
            if consumer not in item['consumers']:
                continue
            relevant = [r for r in evidence.get(key, []) if consumer in r['native_path'].lower() or consumer in r['reader'].lower()]
            rows.append({'key': key, 'kind': item['kind'], 'type': item['type'], 'unit': item['unit'],
                         'selector': item['selector'], 'scope': item['scope'], 'rows': item['rows'],
                         'native_evidence': relevant, 'native_status': 'review_required' if not relevant else 'see_evidence',
                         'parser': 'registry-json-v1', 'date_window': 'half-open; convert LOS inclusive end once'})
        result[consumer] = {'version': VERSION, 'consumer': consumer, 'settings': rows,
                            'limitation': 'Projection contract only. A listed reader is not proof of consumer enforcement.'}
    return result


def native_inventory(baseline):
    records = []
    for row in baseline['files']:
        repo, path = row['repository'], row['path']
        select_los = (repo == 'los' and path.startswith('data/reference/') and path.endswith('.csv')
                      and path != 'data/reference/delegations.csv')
        select_pack = repo == 'compliance' and path.startswith('compliance_mcp/') and '/pack/' in path
        if not (select_los or select_pack):
            continue
        safe_path(path)
        records.append({'repository': repo, 'native_path': path, 'sha256': row['sha256'],
                        'projection_path': 'native/' + repo + '/' + path,
                        'format': Path(path).suffix.lower().lstrip('.') or 'unknown',
                        'classification': 'historical_native_input',
                        'source_type': 'native_file_unclassified; see archived manifest where present'})
    if len({(r['repository'], r['native_path']) for r in records}) != len(records):
        raise ValueError('duplicate native baseline file')
    return records


def excluded_native_csv(baseline):
    """Account for non-reference native CSVs without exporting party fixtures."""
    result = []
    for row in baseline['files']:
        path = row['path']
        if (row['repository'] != 'los' or not path.endswith('.csv') or
                (path.startswith('data/reference/') and path != 'data/reference/delegations.csv')):
            continue
        safe_path(path)
        if path == 'data/reference/delegations.csv':
            reason = 'actor-scoped user identifiers are excluded; role-wide evidence does not grant actor authority'
        elif path.startswith(('data/seed/', 'tests/fixtures/')):
            reason = 'synthetic party or transaction seed; no raw records in suite data'
        elif path.startswith('tests/'):
            reason = 'native test fixture or expected role matrix; retained in pinned consumer'
        else:
            reason = 'native documentation or decision ledger; may contain external identifiers; use reconciled policy evidence'
        result.append({'repository': 'los', 'native_path': path, 'sha256': row['sha256'],
                       'status': 'not_exported', 'reason': reason})
    return result


def native_inputs(baseline):
    """Read immutable native reference CSVs and pack files from the clean pins."""
    from scripts.rdd_sources import baseline as pinned_checkout
    pins = baseline['pins']
    roots = {name: pinned_checkout(env, pins[name]) for name, env in
             (('los', 'RDD_LOS_BASE'), ('compliance', 'RDD_COMPLIANCE_BASE'))}
    records = native_inventory(baseline)
    for row in records:
        data = sources.safe_file(roots[row['repository']], row['native_path']).read_bytes()
        if sha(data) != row['sha256']:
            raise ValueError(f"native input differs from pinned census: {row['repository']}/{row['native_path']}")
        row['bytes'] = data
    # Verify excluded files without including their potentially sensitive bytes.
    for row in excluded_native_csv(baseline):
        data = sources.safe_file(roots['los'], row['native_path']).read_bytes()
        if sha(data) != row['sha256']:
            raise ValueError(f"excluded native input differs from pinned census: {row['native_path']}")
    return records


def _payload_paths(tracked):
    return [name for name in sorted(tracked)
            if (name.startswith(PREFIXES) or name in EXACT) and not
            (name.startswith(('catalog/', 'vectors/')) and not name.endswith('.json'))]


def build(root, target):
    """Write one release into a new private staging directory."""
    root, target = Path(root).resolve(strict=True), Path(target)
    revision, tracked = frozen(root)
    index, baseline, registry, normalized = load_inputs(root)
    native = native_inputs(baseline)
    target.mkdir(mode=0o700)
    payload = target / 'suite_data'
    payload.mkdir()
    for name in _payload_paths(tracked):
        path = payload / name
        path.parent.mkdir(parents=True, exist_ok=True)
        data = sources.safe_file(root, name).read_bytes()
        if sha(data) != tracked[name]:
            raise ValueError(f'tracked input changed while copying: {name}')
        path.write_bytes(data)
    for record in native:
        path = payload / safe_path(record['projection_path'])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(record['bytes'])
    projections = projection_specs(root, registry)
    native_map = [{k: v for k, v in row.items() if k != 'bytes'} for row in native]
    extra = {'config/lending.json': registry.data, 'projections/source-normalization.json': normalized,
             'projections/native-files.json': native_map,
             'projections/native-exclusions.json': excluded_native_csv(baseline),
             'projections/vector-catalog.json': vector_catalog(root, registry),
             'projections/los.json': projections['los'], 'projections/compliance.json': projections['compliance']}
    for name, value in extra.items():
        path = payload / safe_path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            raise ValueError('generated payload collides with an input')
        path.write_bytes(canonical(value))
    files = []
    for path in sorted(payload.rglob('*')):
        if path.is_symlink():
            raise ValueError('symlink in output')
        if path.is_file():
            name = safe_path(path.relative_to(payload).as_posix())
            data = path.read_bytes()
            files.append({'path': name, 'bytes': len(data), 'sha256': sha(data)})
    core = {'format_version': VERSION, 'foundation_revision': revision, 'contract_version': CONTRACT_VERSION,
            'native_pins': baseline['pins'], 'files': files}
    manifest = {'core': core, 'bundle_id': sha(canonical(core))}
    manifest_bytes = canonical(manifest)
    (payload / 'manifest.json').write_bytes(manifest_bytes)
    lock = {'format_version': VERSION, 'foundation_revision': revision, 'bundle_id': manifest['bundle_id'],
            'manifest_sha256': sha(manifest_bytes), 'config_sha256': sha((payload / 'config/lending.yaml').read_bytes()),
            'authority_sha256': sha((payload / 'authorities/index.json').read_bytes()), 'contract_version': CONTRACT_VERSION,
            'schema_sha256': sha((payload / 'schemas/lending.schema.json').read_bytes())}
    (target / 'suite.lock.json').write_bytes(canonical(lock))
    if frozen(root) != (revision, tracked):
        raise ValueError('source changed during export')
    # Re-read the pinned identities and bytes, not just their mtime or Git index.
    if [{k: v for k, v in r.items() if k != 'bytes'} for r in native_inputs(baseline)] != native_map:
        raise ValueError('native inputs changed during export')
    return lock


def verify_bundle(target, expected_lock_sha256=None, expected_revision=None):
    """Verify exact payload membership and identity before consumer installation."""
    target = Path(target)
    if target.is_symlink():
        raise ValueError('symlink release root')
    target = target.resolve(strict=True)
    if {p.name for p in target.iterdir()} != {'suite.lock.json', 'suite_data'}:
        raise ValueError('unexpected release root entry')
    lock_bytes = sources.safe_file(target, 'suite.lock.json').read_bytes()
    if expected_lock_sha256 is not None and sha(lock_bytes) != expected_lock_sha256:
        raise ValueError('trusted lock digest mismatch')
    lock = sources.load_json(lock_bytes)
    if canonical(lock) != lock_bytes:
        raise ValueError('noncanonical lock')
    if (set(lock) != {'format_version', 'foundation_revision', 'bundle_id', 'manifest_sha256',
                      'config_sha256', 'authority_sha256', 'contract_version', 'schema_sha256'} or
            lock.get('format_version') != VERSION or lock.get('contract_version') != CONTRACT_VERSION or
            not re.fullmatch(r'[0-9a-f]{40}', lock.get('foundation_revision', '')) or
            any(not HASH.fullmatch(lock.get(k, '')) for k in ('bundle_id','manifest_sha256','config_sha256','authority_sha256','schema_sha256')) or
            (expected_revision and lock.get('foundation_revision') != expected_revision)):
        raise ValueError('unsupported release or revision mismatch')
    payload = target / 'suite_data'
    if payload.is_symlink() or not payload.is_dir():
        raise ValueError('unsafe payload root')
    raw = sources.safe_file(payload, 'manifest.json').read_bytes()
    manifest = sources.load_json(raw)
    if (not isinstance(manifest, dict) or set(manifest) != {'core', 'bundle_id'} or canonical(manifest) != raw):
        raise ValueError('noncanonical or malformed manifest')
    core = manifest['core']
    if not isinstance(core, dict) or set(core) != {'format_version', 'foundation_revision', 'contract_version', 'native_pins', 'files'}:
        raise ValueError('malformed manifest core')
    if (sha(raw) != lock['manifest_sha256'] or sha(canonical(core)) != lock['bundle_id'] or
            manifest['bundle_id'] != lock['bundle_id'] or core['foundation_revision'] != lock['foundation_revision'] or
            core['format_version'] != VERSION or core['contract_version'] != CONTRACT_VERSION):
        raise ValueError('release identity mismatch')
    entries = core['files']
    if not isinstance(entries, list) or any(not isinstance(e, dict) or set(e) != {'path', 'bytes', 'sha256'} or
        type(e['bytes']) is not int or e['bytes'] < 0 or not isinstance(e['sha256'], str) or not HASH.fullmatch(e['sha256'])
        for e in entries):
        raise ValueError('malformed manifest entry')
    names = [safe_path(e['path']) for e in entries]
    if names != sorted(names) or len(names) != len(set(names)) or 'manifest.json' in names:
        raise ValueError('duplicate or unsafe manifest path')
    actual, directories = set(), set()
    for path in payload.rglob('*'):
        if path.is_symlink():
            raise ValueError('symlink in release')
        if path.is_file():
            actual.add(safe_path(path.relative_to(payload).as_posix()))
        elif path.is_dir():
            directories.add(safe_path(path.relative_to(payload).as_posix()))
        else:
            raise ValueError('unsupported payload file type')
    if actual != set(names) | {'manifest.json'}:
        raise ValueError('orphan or missing payload file')
    expected_dirs = {str(PurePosixPath(name).parent) for name in names if '/' in name}
    expected_dirs |= {str(p) for name in names for p in PurePosixPath(name).parents if str(p) != '.'}
    if directories != expected_dirs:
        raise ValueError('orphan or missing payload directory')
    for entry in entries:
        data = sources.safe_file(payload, entry['path']).read_bytes()
        if len(data) != entry['bytes'] or sha(data) != entry['sha256']:
            raise ValueError(f"release file mismatch: {entry['path']}")
    for field, name in (('config_sha256','config/lending.yaml'), ('authority_sha256','authorities/index.json'),
                        ('schema_sha256','schemas/lending.schema.json')):
        if sha(sources.safe_file(payload, name).read_bytes()) != lock[field]:
            raise ValueError(f'lock mismatch: {field}')
    index, baseline, registry, normalized = load_inputs(payload, sealed_native=True)
    from jsonschema import Draft202012Validator
    schema = sources.load_json(sources.safe_file(payload, 'schemas/lending.schema.json').read_bytes())
    if schema.get('$schema') != 'https://json-schema.org/draft/2020-12/schema':
        raise ValueError('unsupported bundled schema draft')
    def local_refs(node):
        if isinstance(node, dict):
            for key, value in node.items():
                if key in ('$id', '$dynamicAnchor'):
                    raise ValueError('schema resource identifiers are forbidden')
                if key in ('$ref', '$dynamicRef') and (not isinstance(value, str) or not value.startswith('#/')):
                    raise ValueError('external schema reference is forbidden')
                local_refs(value)
        elif isinstance(node, list):
            for value in node:
                local_refs(value)
    local_refs(schema)
    Draft202012Validator.check_schema(schema)
    if list(Draft202012Validator(schema).iter_errors(registry.data)):
        raise ValueError('bundled registry schema validation failed')
    if core.get('native_pins') != baseline['pins']:
        raise ValueError('native pin mismatch')
    native = native_inventory(baseline)
    if sources.safe_file(payload, 'projections/native-files.json').read_bytes() != canonical(native):
        raise ValueError('native historical mapping differs from pinned census')
    if sources.safe_file(payload, 'projections/native-exclusions.json').read_bytes() != canonical(excluded_native_csv(baseline)):
        raise ValueError('native historical exclusion mapping differs from pinned census')
    if {name for name in names if name.startswith('native/')} != {row['projection_path'] for row in native}:
        raise ValueError('unexpected or missing native historical file')
    for row in native:
        if sha(sources.safe_file(payload, row['projection_path']).read_bytes()) != row['sha256']:
            raise ValueError(f"native historical input mismatch: {row['native_path']}")
    if sources.safe_file(payload, 'config/lending.json').read_bytes() != canonical(registry.data):
        raise ValueError('canonical registry projection differs')
    expected = projection_specs(payload, registry)
    for consumer in ('los', 'compliance'):
        if sources.safe_file(payload, f'projections/{consumer}.json').read_bytes() != canonical(expected[consumer]):
            raise ValueError(f'{consumer} projection differs')
    if sources.safe_file(payload, 'projections/source-normalization.json').read_bytes() != canonical(normalized):
        raise ValueError('source normalization projection differs')
    if sources.safe_file(payload, 'projections/vector-catalog.json').read_bytes() != canonical(vector_catalog(payload, registry)):
        raise ValueError('vector catalog projection differs')
    return lock


def export(root, destination):
    """Install a new release atomically; never overwrite an existing destination."""
    from scripts.rdd_sources import rename_noreplace
    root = Path(root).resolve(strict=True)
    dest = Path(destination)
    if not dest.is_absolute() or dest.name in ('', '.', '..'):
        raise ValueError('export destination must be an absolute new directory')
    parent = dest.parent.resolve(strict=True)
    if dest.exists() or dest.is_symlink() or parent.is_relative_to(root):
        raise ValueError('export destination exists or is inside the source tree')
    with tempfile.TemporaryDirectory(prefix='.rdd-release-', dir=parent) as temp:
        staged = Path(temp) / 'release'
        lock = build(root, staged)
        verify_bundle(staged, expected_revision=lock['foundation_revision'])
        rename_noreplace(staged, parent / dest.name)
    return lock


def check(root):
    """Build twice from a clean commit; use a disposable commit for dirty development."""
    root = Path(root).resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix='rdd-release-check-') as temporary:
        tmp = Path(temporary)
        if git(root, 'status', '--porcelain=v1', '--untracked-files=all'):
            # The diagnostic gate can run before commit. This is a separate,
            # deterministic commit and is never presented as the source HEAD.
            snapshot = tmp / 'source'
            snapshot.mkdir()
            names = git(root, 'ls-files', '--cached', '--others', '--exclude-standard', '-z').split(b'\0')
            for raw in names:
                if not raw:
                    continue
                name = safe_path(raw.decode('utf-8'))
                source = sources.safe_file(root, name)
                target = snapshot / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
                target.chmod(source.stat().st_mode & 0o777)
            def run(*args):
                env = dict(os.environ, GIT_AUTHOR_NAME='RDD check', GIT_AUTHOR_EMAIL='rdd@example.invalid',
                           GIT_COMMITTER_NAME='RDD check', GIT_COMMITTER_EMAIL='rdd@example.invalid',
                           GIT_AUTHOR_DATE='2000-01-01T00:00:00+00:00', GIT_COMMITTER_DATE='2000-01-01T00:00:00+00:00')
                subprocess.run(['git', '-C', str(snapshot), *args], check=True, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, env=env)
            run('init', '-q')
            run('add', '-f', '-A')
            run('-c', 'commit.gpgsign=false', 'commit', '-q', '-m', 'Disposable release check')
            selected = snapshot
            mode = 'disposable development commit'
        else:
            selected = root
            mode = 'clean source commit'
        one, two = tmp / 'first', tmp / 'second'
        first, second = build(selected, one), build(selected, two)
        verify_bundle(one, expected_revision=first['foundation_revision'])
        verify_bundle(two, expected_revision=second['foundation_revision'])
        def inventory(path):
            return {p.relative_to(path).as_posix() for p in path.rglob('*') if p.is_file()}
        names = inventory(one)
        if (first != second or names != inventory(two) or
                any((one / name).read_bytes() != (two / name).read_bytes() for name in sorted(names))):
            raise ValueError('two frozen builds differ')
        return {'mode': mode, 'revision': first['foundation_revision'], 'bundle_id': first['bundle_id'],
                'lock_sha256': sha((one / 'suite.lock.json').read_bytes())}
