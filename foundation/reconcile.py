"""Check explicit census dispositions without assuming that unknown sites are policy."""

import csv


def reconcile(candidates_path, dispositions_path, setting_keys):
    """Return counts and unreviewed IDs; reject stale or incomplete dispositions.

    Callers must decide which candidates need regulatory review. This function
    reports every unreviewed site; it does not infer a disposition from a path,
    hash, classification, or inherited label.
    """
    with open(candidates_path, newline='', encoding='utf-8') as stream:
        candidates = list(csv.DictReader(stream))
    ids = [row['site_id'] for row in candidates]
    id_set = set(ids)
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
        if row['disposition'] not in {'mapped', 'unresolved', 'not_regulatory'}:
            raise ValueError('invalid disposition')
        if not row['reason'] or not row['reader']:
            raise ValueError('reason and reader are required')
        if row['disposition'] == 'mapped' and row['key'] not in setting_keys:
            raise ValueError('mapped site needs an existing key')
        if row['disposition'] != 'mapped' and row['key']:
            raise ValueError('only mapped sites may name a key')
    return {'candidate_count': len(ids), 'reviewed_count': len(seen),
            'unreviewed': sorted(id_set - seen)}
