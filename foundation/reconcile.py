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
