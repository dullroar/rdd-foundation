"""Check explicit census dispositions without assuming that unknown sites are policy.

The selected boundary is the 63 LOS regulatory value seeds and every leaf in
the 26 Compliance value seed files from baseline.csv, every cell in the LOS
annual, holiday and deadline tables, and all literals, comparisons and
fallbacks in LOS AR rules and deadline modules and Compliance domain rules.
These are review sites, not a claim that every site is a legal parameter.
Other census sites are unreviewed until a later reconciliation identifies them.
For example, LOS src/los/services/atr.py and workflow gates, Compliance modules
other than domain rules.py, and product specifications are outside this code
boundary apart from the individually traced sites below. They can contain
further regulatory readers or comparisons.
"""

import csv
import hashlib
import json
import re


OUTSIDE_LIVE_SITES = frozenset({
    'cbf599c0b72a5f705f3a7803fbde9a59ce61b63091fdd0cc2f5c5f0e0c091f86',
    'c5f41169540478b8455073478cd84a6894cb9a5f143c4454de7a4bd7fbfbae37',
    'b63fb4f0b3f473764a548ff259b7908b3e408faa5ec1728ba2665884b12cc633',
    '9abf4c4e97e00d8e0534efafb0c4c8765d3513708d8e35068bbf538b8a56314e',
    '5e8f9a544febab1c086671bc8ab7cab97b1c472243285dc7bc8668da683b92d0',
    '0293da7f68e9aa3a4ca78dd9e504c6517dd1b8346d8e0d905d977bd619205607',
    'c475eeeeb4c28ede9aebfa84e57220dc70b736cbf3b6fbb0dc956e01b7744933',
    '806ad6ec97f1bf97ec922149df7c04fdccc646ba1b8d468397aae8297dcd50c1',
    '129a4c96889bd7c27c253794a3a4c25220b1b984577f93486d54aaf832147526',
    '3206700b7838a51b313112e3aa3dcd0bfe5dff326a6a9147852016dc1f866c73',
    '6e75d9a02c57ac58d10da511cab42088d4b6647cffe6cfac302c770069b2a6d5',
    '91ffa079f49f6006c8740eff2cbccb1819e2280658da6e2c782c01ba561b5283',
    '7ac78fd342ac76b42d99cba1a256397d1006c62bdb13738d41db07e6ee51208b',
    'eff09b47604005153cd337b663aa18ae7c91613ed6b751a02c4fe4405170763b',
    '6b0832d1737a0d4a3963f37ceb08cb1c5797025b80e5554d67f6bcfa1c59b0a7',
    'f80d1e5ccd7a0d732caa951e44b98b1dd71fff0e87f0fcb91424390ea99e402c',
    '58e5d2e0b46d52cf493ea18bd3cd71190344fbb9e39cbf4898b5a29048d9767d',
    '837138f3d0c78760c2eb01f90e61e9b31fa415315073a197331a0782894540fa',
    '260ec69d5de7c83c73e760042f5a5bba618efadd185a64650b741c152d9a1467',
    '221abf261152ee5bcd7fffa3c1a60a25287d3c7b09125cbf4fa874bfe06f19af',
    '9de689ec8337c62908015f7f77c361ffb1238783f4f3595de2d3c45b437345fb',
    '77e46104abac1f9042f434b8ba0eed826884c77de29d528dad6c1be3d2537cf9',
    'b8737db8f6e09c103d0d306e06e6ad56b1cac535a97ed0c46045cae0d51bab04',
    'ada2ae44ac9b6dcfd67a89b7c53764612f4463e6282e66e8eb45a7d9314a6e38',
    'b6116498906ce9541531964a32408933e8ef170e5b160c48d7643d7c144d18a5',
    '343873f1420a7a12a77ad25cae3d80e24d49a240375c1614070959a6617ae40b',
})


def _review_reason(kind):
    """Name the work needed before a broad census site can be disposed."""
    if kind == 'python_comparison':
        return 'Trace the operands, units, caller and legal source; distinguish a safeguard from a configurable threshold.'
    if kind == 'python_fallback':
        return 'Trace the missing input and fallback outcome; check whether review is required.'
    if kind == 'python_literal':
        return 'Inspect the literal at its locator and its enclosing reader; identify any rule, default or algorithm role.'
    if kind in {'structured_leaf', 'csv_cell', 'source_table_column'}:
        return 'Trace the field, source, date and reader; distinguish a setting, reference datum, schema or recorded fact.'
    if kind == 'text_line':
        return 'Review the exact text and its source; identify any duty, setting, explanation or conflicting interpretation.'
    return 'Inspect the exact site and owner; decide whether it affects a setting, reference, fact or safeguard.'


def embedded_rule_candidate(row):
    """Select the exact code-site boundary from the frozen census."""
    if row['kind'] not in {'python_literal', 'python_comparison', 'python_fallback'}:
        return False
    path = row['path']
    if row['repository'] == 'los':
        return bool(re.fullmatch(r'src/los/rules/ar[^/]*\.py', path) or
                    path.startswith('src/los/deadlines/'))
    if row['repository'] == 'compliance':
        return bool(re.fullmatch(r'compliance_mcp/[^/]+/rules\.py', path))
    return False


def reconcile(candidates_path, dispositions_path, settings, source_ids=None):
    """Return counts and unreviewed IDs; reject stale or incomplete dispositions.

    Callers must decide which candidates need regulatory review. This function
    reports every unreviewed site; it does not infer a disposition from a path,
    hash, classification, or inherited label.
    """
    with open(candidates_path, newline='', encoding='utf-8') as stream:
        candidates = list(csv.DictReader(stream))
    ids = [row['site_id'] for row in candidates]
    id_set = set(ids)
    candidates_by_id = {row['site_id']: row for row in candidates}
    if len(ids) != len(id_set):
        raise ValueError('duplicate candidate site')
    with open(dispositions_path, newline='', encoding='utf-8') as stream:
        rows = list(csv.DictReader(stream))
    seen = set()
    selected = {'mapped': [], 'not_regulatory': [], 'unresolved': [], 'policy_review': []}
    for row in rows:
        site = row['site_id']
        if site in seen or site not in id_set:
            raise ValueError('duplicate or unknown disposition site')
        seen.add(site)
        if row.get('value_sha256') != candidates_by_id[site]['value_sha256']:
            raise ValueError('stale candidate value digest')
        if row['disposition'] not in {'mapped', 'unresolved', 'not_regulatory', 'policy_review'}:
            raise ValueError('invalid disposition')
        selected[row['disposition']].append(site)
        if not row['reason'] or not row['reader']:
            raise ValueError('reason and reader are required')
        if not row.get('native_path'):
            raise ValueError('native path is required')
        if row['disposition'] == 'mapped' and row['key'] not in settings:
            raise ValueError('mapped site needs an existing key')
        if row['disposition'] == 'mapped':
            sources = row.get('source', '').split('; ')
            if not sources[0] or (source_ids is not None and any(x not in source_ids for x in sources)):
                raise ValueError('mapped site needs known source IDs')
            setting = settings[row['key']]
            references = {setting['reference']} | {r['reference'] for r in setting['rows'] if 'reference' in r}
            if not set(sources) <= references:
                raise ValueError('mapped source does not support the setting')
        if row['disposition'] != 'mapped' and row['key']:
            raise ValueError('only mapped sites may name a key')
    cohorts = {}
    for site in id_set - seen:
        row = candidates_by_id[site]
        name = (row['repository'], row['path'], row['kind'], row['classification'], row['owner'])
        if name not in cohorts:
            cohorts[name] = {'name': ':'.join(name),
                             'repository': row['repository'], 'path': row['path'],
                             'kind': row['kind'], 'classification': row['classification'],
                             'owner': row['owner'],
                             'reader': 'candidate owner ' + row['owner'] + '; exact reader unverified',
                             'reason': _review_reason(row['kind']), 'sites': []}
        cohorts[name]['sites'].append(site)
    ordered = [cohorts[name] for name in sorted(cohorts)]
    for cohort in ordered:
        cohort['sites'].sort()
    return {'candidate_count': len(ids), 'reviewed_count': len(seen),
            'unreviewed': sorted(id_set - seen),
            'selected': {key: sorted(value) for key, value in selected.items()},
            'review_cohorts': ordered}


def reconcile_policy(candidates_path, regulatory_path, policy_path, dispositions_path, settings):
    """Check every frozen ID and digest without treating pending review as exclusion."""
    def rows(path):
        with open(path, newline='', encoding='utf-8') as stream:
            return list(csv.DictReader(stream))

    candidates = rows(candidates_path)
    expected = {item['site_id']: item for item in candidates}
    if len(expected) != len(candidates):
        raise ValueError('duplicate candidate site')
    regulatory = {item['site_id']: item for item in rows(regulatory_path)}
    policy = {}
    for item in rows(policy_path):
        site = item['site_id']
        if not site:
            continue
        if site in policy or site not in expected:
            raise ValueError('duplicate or unknown policy site')
        if item['value_sha256'] != expected[site]['value_sha256']:
            raise ValueError('stale policy value digest')
        if not all(item.get(key) for key in ('reader', 'native_path', 'reason', 'test', 'disposition')):
            raise ValueError('policy site lacks reader, reason or test')
        if item['key'] and item['key'] not in settings:
            raise ValueError('policy site names unknown key')
        policy[site] = item
    seen = set()
    counts = {}
    for item in rows(dispositions_path):
        site = item['site_id']
        if site in seen or site not in expected:
            raise ValueError('duplicate or unknown census disposition')
        seen.add(site)
        if item['value_sha256'] != expected[site]['value_sha256']:
            raise ValueError('stale census disposition digest')
        candidate = expected[site]
        if not all(candidate.get(key) for key in ('repository', 'path', 'locator', 'kind', 'owner')):
            raise ValueError('census site lacks owner or exact native locator')
        disposition = item['disposition']
        if disposition == 'policy_record':
            if site not in policy or item['reference'] != policy[site]['key']:
                raise ValueError('policy record is not evidenced')
        elif disposition == 'regulatory_record':
            if site not in regulatory or item['reference'] != site:
                raise ValueError('regulatory record is not evidenced')
        elif disposition == 'review_required':
            if item['reference'] or site in policy or site in regulatory:
                raise ValueError('unexplained pending disposition')
        else:
            raise ValueError('unexplained exclusion or invalid disposition')
        counts[disposition] = counts.get(disposition, 0) + 1
    if seen != set(expected):
        raise ValueError('missing census disposition')
    return counts


def validate_policy_invariants(settings, policy_path, archive_root=None):
    """Keep native safeguards and the retained committee decision clock."""
    with open(policy_path, newline='', encoding='utf-8') as stream:
        evidence = list(csv.DictReader(stream))
    controls = {row['id']: row for row in evidence if row['kind'] == 'invariant'}
    for control in ('MI-2', 'IC-2', 'IC-7', 'DL-21'):
        row = controls.get(control)
        if not row or row['disposition'] != 'code_invariant' or not all(row.get(k) for k in ('native_path', 'reader', 'reason', 'test')):
            raise ValueError('required control proof is missing')
    for key in ('control.mi2', 'control.dual_control', 'control.legal_deadlines'):
        if key in settings:
            item = settings[key]
            if item['type'] != 'boolean' or any(row['status'] != 'known' or row['value'] != 'true' for row in item['rows']):
                raise ValueError('required control cannot be disabled')
    from foundation.catalog import DOMAINS
    expected_agents = settings.get('reference.audit.native_expected_agents')
    if expected_agents is None:
        raise ValueError('native expected-domain proof is missing')
    known = [row for row in expected_agents['rows'] if row['id'] == 'reference-audit-native_expected_agents-snapshot']
    if len(known) != 1 or known[0]['status'] != 'known':
        raise ValueError('native expected-domain snapshot is missing')
    agents = [item['value'] for item in known[0]['value']]
    if len(agents) != len(DOMAINS) or set(agents) != {domain.key for domain in DOMAINS}:
        raise ValueError('required auditor domains cannot be removed')
    key = 'deadline.dl_21.row_23'
    item = settings.get(key)
    if not item or item['kind'] != 'law':
        raise ValueError('committee decision legal clock is missing')
    retained = [row for row in item['rows'] if row['id'] == 'dl_21-row-23-snapshot']
    if len(retained) != 1 or retained[0].get('value', {}).get('clock') != '30 days':
        raise ValueError('committee decision legal clock cannot be waived')
    floors = [row for row in evidence if row['kind'] == 'law_floor']
    identifiers = [row['id'] for row in floors]
    evidence_values = sorted('|'.join((row['id'], row['reader'], row['value_sha256'])) for row in floors)
    expected = 'ce4bd5c41c83f24d786f642fe52a3397372d3df5751270cc544637e5351dea18'
    if len(set(identifiers)) != len(identifiers) or hashlib.sha256('\n'.join(evidence_values).encode()).hexdigest() != expected:
        raise ValueError('retained legal row proofs are missing or changed')
    for evidence_row in floors:
        setting_key, row_id = evidence_row['id'].split('|', 1)
        setting = settings.get(setting_key)
        if setting is None:
            raise ValueError('retained legal setting is missing')
        signature = '|'.join(setting[k] for k in ('kind', 'type', 'unit', 'selector', 'scope', 'reference'))
        matching = [row for row in setting['rows'] if row['id'] == row_id]
        if signature != evidence_row['reader'] or len(matching) != 1:
            raise ValueError('retained legal selection semantics changed')
        digest = hashlib.sha256(json.dumps(matching[0], sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()
        if digest != evidence_row['value_sha256']:
            raise ValueError('retained legal row changed')
    from decimal import Decimal
    from pathlib import Path
    import yaml
    root = Path(archive_root) if archive_root else Path(policy_path).resolve().parent.parent
    index = json.loads((root / 'authorities/index.json').read_text(encoding='utf-8'))
    def pack(source_id):
        record = next((item for item in index['records'] if item.get('source', {}).get('id') == source_id), None)
        if record is None:
            raise ValueError('native source record is missing')
        raw = (root / 'authorities/objects' / record['sha256']).read_bytes()
        if hashlib.sha256(raw).hexdigest() != record['sha256']:
            raise ValueError('native source digest changed')
        return yaml.safe_load(raw)
    atr = pack('pack-atr-thresholds')
    for key, field, row_id in (
        ('reference.atr.native_dti_agreement_tolerance_points', 'dti_agreement_tolerance_points', 'policy-atr-dti-agreement-tolerance-points'),
        ('reference.atr.native_residual_agreement_tolerance_dollars', 'residual_agreement_tolerance_dollars', 'policy-atr-residual-agreement-tolerance-dollars'),
    ):
        setting = settings.get(key)
        matching = [] if setting is None else [row for row in setting['rows'] if row['id'] == row_id]
        if (setting is None or setting['kind'] != 'reference_data' or setting['reference'] != 'pack-atr-thresholds'
                or len(matching) != 1 or matching[0]['status'] != 'known'
                or matching[0]['start'] != '2026-12-09' or matching[0]['end'] != '2026-12-10'
                or Decimal(matching[0]['value']) != Decimal(str(atr[field]))):
            raise ValueError('native ATR snapshot differs from its source')
    thresholds = pack('pack-auditor-thresholds')
    if agents != thresholds['expected_agents']:
        raise ValueError('native auditor agent snapshot differs from its source')
    audit = pack('pack-auditor-audit-policy')
    lender = audit['related_facts']['lender_kind']
    expected_lender = {(f'related_facts.lender_kind.{case}.{branch}.{i}', str(value))
                       for case, branches in lender.items() if case.endswith(('.lender_kind', '.lender_is_system_institution'))
                       for branch, values in branches.items() for i, value in enumerate(values)}
    expected_regz = {(f'related_facts.regulation_z_coverage.covered_classifications.{i}', str(value))
                     for i, value in enumerate(audit['related_facts']['regulation_z_coverage']['covered_classifications'])}
    for key, expected in (('reference.audit.native_lender_kind', expected_lender),
                          ('reference.audit.native_regz_categories', expected_regz)):
        setting = settings.get(key)
        snapshot = [] if setting is None else [row for row in setting['rows'] if row['id'] == key.replace('.', '-') + '-snapshot']
        if (setting is None or setting['kind'] != 'reference_data' or setting['reference'] != 'pack-auditor-audit-policy'
                or len(snapshot) != 1 or snapshot[0]['status'] != 'known'
                or {(item['field'], item['value']) for item in snapshot[0]['value']} != expected
                or len(snapshot[0]['value']) != len(expected)):
            raise ValueError('native auditor comparison snapshot differs from its source')
    mixed = (
        ('reference.fzd.native_notice_lead_days', 'pack-fzd-thresholds', lambda raw: str(raw['notice_days_before_transaction'])),
        ('reference.hvcre.native_implementation_date', 'pack-hvcre-policy', lambda raw: str(raw['implementation_date'])),
        ('reference.trid.native_creditor_open_weekdays', 'pack-trid-thresholds', lambda raw: [{'day': day} for day in raw['records'][0]['default_creditor_open_days']]),
    )
    for key, source_id, extract in mixed:
        setting = settings.get(key)
        row_id = key.replace('.', '-') + '-snapshot'
        matching = [] if setting is None else [row for row in setting['rows'] if row['id'] == row_id]
        if (setting is None or setting['kind'] != 'reference_data' or setting['reference'] != source_id
                or len(matching) != 1 or matching[0]['status'] != 'known'
                or matching[0]['start'] != '2026-12-13' or matching[0]['end'] != '2026-12-14'
                or matching[0]['value'] != extract(pack(source_id))):
            raise ValueError('mixed native pack snapshot differs from its source')


def require_single_editable_registry(root):
    """Reject additional editable YAML outside plans and immutable archives."""
    import os
    from pathlib import Path
    path = Path(root)
    config = path / 'config'
    registry = config / 'lending.yaml'
    if config.is_symlink() or registry.is_symlink() or not registry.is_file():
        raise ValueError('the lending registry must be a real file')
    ignored = {'plans', 'authorities', '.github', '.git', '.venv', 'venv', 'node_modules',
               '__pycache__', '.pytest_cache', '.mypy_cache', '.ruff_cache', '.cache'}
    files = set()
    for directory, names, filenames in os.walk(path, followlinks=False):
        here = Path(directory)
        names[:] = [name for name in names if name not in ignored and not (here / name / 'pyvenv.cfg').is_file()]
        for name in filenames:
            item = here / name
            if item.is_file() and item.suffix.lower() in {'.yaml', '.yml'}:
                files.add(item.relative_to(path).as_posix())
    if files != {'config/lending.yaml'}:
        raise ValueError('exactly one editable lending YAML is required')


def load_policy_registry(root, source_ids, decision_ids):
    """Load the sole release input after policy and census integrity checks."""
    from pathlib import Path
    from foundation.settings import load_registry
    root = Path(root)
    require_single_editable_registry(root)
    registry = load_registry(root / 'config/lending.yaml', source_ids, decision_ids)
    validate_policy_invariants(registry.settings, root / 'inventory/policy.csv')
    reconcile_policy(root / 'inventory/candidates.csv', root / 'inventory/regulatory.csv',
                     root / 'inventory/policy.csv', root / 'inventory/dispositions.csv', registry.settings)
    return registry
