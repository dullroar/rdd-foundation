"""Check explicit census dispositions without assuming that unknown sites are policy.

The selected boundary is the 63 LOS regulatory value seeds and every leaf in
the 26 Compliance value seed files from baseline.csv, every cell in the LOS
annual, holiday and deadline tables, and all literals, comparisons and
fallbacks in LOS AR rules and deadline modules and Compliance domain rules.
These are review sites, not a claim that every site is a legal parameter.
Other census sites are unreviewed until a later reconciliation identifies them.
For example, LOS src/los/services/atr.py and workflow gates, Compliance modules
other than domain rules.py, and product specifications are outside this code
boundary. They can contain further regulatory readers or comparisons.
"""

import csv
import re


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
    for row in rows:
        site = row['site_id']
        if site in seen or site not in id_set:
            raise ValueError('duplicate or unknown disposition site')
        seen.add(site)
        if row.get('value_sha256') != candidates_by_id[site]['value_sha256']:
            raise ValueError('stale candidate value digest')
        if row['disposition'] not in {'mapped', 'unresolved', 'not_regulatory', 'policy_review'}:
            raise ValueError('invalid disposition')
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
    return {'candidate_count': len(ids), 'reviewed_count': len(seen),
            'unreviewed': sorted(id_set - seen)}
