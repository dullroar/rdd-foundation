#!/usr/bin/env python3
"""Run me when: I change the reader directory or check a consumer guide.

Validate the directory offline. A link check does not prove legal applicability
or current network access.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from foundation.catalog import AUDITOR, DOMAINS, FALLBACK_AUTHORITIES, SUPPLEMENTAL_AUTHORITIES

HEADING = re.compile(r'^(#{1,6})\s+(.+?)\s*#*\s*$')
LINK = re.compile(r'(?<!!)\[[^\]]+\]\(([^)]+)\)')
TILA_URL = 'https://www.ecfr.gov/current/title-12/part-1026'


def sections(text):
    """Read actual Markdown headings and their text, excluding fenced code."""
    result, current, fence = [], None, None
    text = re.sub(r'<!--.*?-->', '', text, flags=re.DOTALL)
    for line in text.splitlines():
        stripped = line.lstrip()
        marker = re.match(r'^(`{3,}|~{3,})', stripped)
        if marker:
            token = marker.group(1)
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence is not None:
            continue
        line = re.sub(r'`+[^`]*`+', '', line)
        match = HEADING.match(line)
        if match:
            current = {'heading': match.group(2), 'level': len(match.group(1)), 'body': []}
            result.append(current)
        elif current is not None:
            current['body'].append(line)
    return result


def links(text):
    return [match.group(1).strip().strip('<>') for match in LINK.finditer(text)]


def check_directory(text):
    """Return errors for one guide; usable on a consumer's exported text."""
    items = sections(text)
    names = [item['heading'] for item in items]
    errors, positions = [], []
    for domain in DOMAINS:
        matches = [i for i, heading in enumerate(names) if heading == domain.heading]
        if len(matches) != 1:
            errors.append(f'{domain.heading}: expected exactly one heading')
            continue
        index = matches[0]
        positions.append(index)
        body = '\n'.join(items[index]['body'])
        targets = links(body)
        if domain.name not in body:
            errors.append(f'{domain.heading}: missing exact expansion')
        if domain.authority_url not in targets:
            errors.append(f'{domain.heading}: missing exact primary authority link')
        fallback = FALLBACK_AUTHORITIES[domain.key][1]
        if fallback not in targets:
            errors.append(f'{domain.heading}: missing official reader link')
        for _, url in SUPPLEMENTAL_AUTHORITIES.get(domain.key, ()):
            if url not in targets:
                errors.append(f'{domain.heading}: missing supplemental authority link')
    if len(positions) == len(DOMAINS) and positions != sorted(positions):
        errors.append('domain headings are out of order')
    umbrella = [i for i, name in enumerate(names) if name == 'TILA / Reg Z']
    if len(umbrella) != 1:
        errors.append('TILA / Reg Z: expected exactly one umbrella heading')
    else:
        body = '\n'.join(items[umbrella[0]]['body'])
        if 'Truth in Lending Act' not in body or TILA_URL not in links(body):
            errors.append('TILA / Reg Z: missing expansion or authority link')
        for name in ('TRID', 'ATR/QM', 'HPML'):
            if name in names and names.index(name) <= umbrella[0]:
                errors.append(f'{name}: must follow TILA / Reg Z')
    auditor = [i for i, name in enumerate(names) if name == 'Auditor']
    if len(auditor) != 1:
        errors.append('Auditor: expected one separate heading')
    else:
        body = '\n'.join(items[auditor[0]]['body'])
        if AUDITOR['name'] not in body or AUDITOR['policy_url'] not in links(body):
            errors.append('Auditor: missing exact policy name or link')
        if positions and auditor[0] <= max(positions):
            errors.append('Auditor: must be separate from the domain directory')
    return errors


def check_contract(path):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    expected = [{key: getattr(item, key) for key in ('key', 'heading', 'name', 'authority_url')} for item in DOMAINS]
    return [] if data == {'domains': expected, 'auditor': AUDITOR} else ['directory contract differs from catalog']


def check_homepage(text):
    """Require the two named consumer links in the Foundation README."""
    visible = '\n'.join('\n'.join(item['body']) for item in sections(text))
    targets = set(links(visible))
    required = {'https://github.com/dullroar/compliance_poc', 'https://github.com/dullroar/reg-driven-los-poc'}
    return ['README.md: missing consumer repository link'] if not required <= targets else []


def check_examples(text, root):
    """Check the guide's cited native examples against the catalog and archive."""
    root = Path(root)
    matches = [item for item in sections(text) if item['heading'] == 'Native citation examples']
    if len(matches) != 1:
        return ['Native citation examples: expected one heading']
    mapping = json.loads((root / 'catalog/mapping.json').read_text(encoding='utf-8'))['rows']
    by_id = {(row['domain'], row['id']): row for row in mapping if row['repository'] == 'compliance'}
    archive = json.loads((root / 'authorities/index.json').read_text(encoding='utf-8'))['records']
    sources = {r['source']['id']: r for r in archive if r.get('source', {}).get('id')}
    examples, errors = {}, []
    for line in matches[0]['body']:
        if not line.startswith('| ') or line.startswith('| ---') or line.startswith('| Domain |'):
            continue
        cells = [cell.strip() for cell in line.strip().strip('|').split('|')]
        if len(cells) != 4:
            errors.append('Native citation examples: invalid table row')
            continue
        heading, ident, citations, source_text = cells
        if heading in examples:
            errors.append(f'{heading}: duplicate citation example')
        examples[heading] = (ident, citations, source_text)
    for domain in DOMAINS:
        example = examples.get(domain.heading)
        row = by_id.get((domain.key, example[0])) if example else None
        if not row or row.get('citations') != example[1]:
            errors.append(f'{domain.heading}: missing or stale native citation example')
            continue
        ids = set(row.get('authority_source_ids', ())) & set(sources)
        expected = {f'../authorities/objects/{sources[ident]["sha256"]}' for ident in ids}
        if not expected or set(links(example[2])) != expected:
            errors.append(f'{domain.heading}: archive links differ from native source IDs')
        for ident in ids:
            digest = sources[ident]['sha256']
            obj = root / 'authorities/objects' / digest
            if not obj.is_file() or hashlib.sha256(obj.read_bytes()).hexdigest() != digest:
                errors.append(f'{domain.heading}: archived source {ident} is missing or changed')
    if set(examples) != {d.heading for d in DOMAINS}:
        errors.append('Native citation examples: unexpected or missing domain')
    return errors


def check_local_links(root, documents):
    """Check local link targets; leave remote liveness and fragments to review."""
    root = Path(root).resolve()
    errors = []
    for document in documents:
        path = (root / document).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            errors.append(f'{document}: document missing or outside root')
            continue
        for url in links(path.read_text(encoding='utf-8')):
            parts = urlsplit(url)
            if parts.scheme or parts.netloc or not parts.path:
                continue
            target = (path.parent / unquote(parts.path)).resolve()
            if not target.is_relative_to(root) or not target.exists():
                errors.append(f'{document}: missing or unsafe local link {url}')
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--document', type=Path, help='check an exported consumer guide')
    args = parser.parse_args(argv)
    document = args.document or ROOT / 'docs/coverage.md'
    try:
        errors = check_directory(document.read_text(encoding='utf-8'))
        errors += check_contract(ROOT / 'contracts/directory.json')
        if args.document is None:
            homepage = (ROOT / 'README.md').read_text(encoding='utf-8')
            errors += [f'README.md: {error}' for error in check_directory(homepage)]
            errors += check_homepage(homepage)
            errors += check_examples(document.read_text(encoding='utf-8'), ROOT)
            errors += check_local_links(ROOT, ('README.md', 'AGENTS.md', 'memory/foundation-release.md',
                                               'docs/README.md', 'docs/coverage.md', 'docs/release.md'))
    except (OSError, ValueError, KeyError) as exc:
        errors = [str(exc)]
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1
    print('Reader directory and local links verified offline.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
