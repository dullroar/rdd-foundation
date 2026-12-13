"""Strict lending registry parsing and date-based selection."""

from copy import deepcopy
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

import jsonschema
import yaml


class RegistryError(ValueError):
    """A registry is corrupt or violates its contract."""


class _Loader(yaml.SafeLoader):
    def compose_node(self, parent, index):
        if self.check_event(yaml.AliasEvent):
            event = self.peek_event()
            raise RegistryError(f'line {event.start_mark.line + 1}: YAML aliases are forbidden')
        return super().compose_node(parent, index)


def _mapping(loader, node, deep=False):
    result = {}
    for key_node, value_node in node.value:
        if key_node.tag != 'tag:yaml.org,2002:str':
            raise RegistryError(f'line {key_node.start_mark.line + 1}: keys must be strings; merge keys are forbidden')
        key = loader.construct_object(key_node, deep=deep)
        if key in result:
            raise RegistryError(f'line {key_node.start_mark.line + 1}: duplicate key {key!r}')
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


def _scalar(loader, node):
    if node.tag != 'tag:yaml.org,2002:str':
        raise RegistryError(f'line {node.start_mark.line + 1}: quote all non-string scalars')
    return loader.construct_scalar(node)


_Loader.add_constructor('tag:yaml.org,2002:map', _mapping)
_Loader.add_constructor(None, lambda loader, node: (_ for _ in ()).throw(
    RegistryError(f'line {node.start_mark.line + 1}: unsupported YAML tag {node.tag}')))
for _tag in ('null', 'bool', 'int', 'float', 'timestamp', 'binary'):
    _Loader.add_constructor('tag:yaml.org,2002:' + _tag, _scalar)


def _error(path, message):
    raise RegistryError(f'{path}: {message}')


def _date(value, path):
    try:
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
            raise ValueError()
        return date.fromisoformat(value)
    except (ValueError, TypeError):
        _error(path, 'expected a valid ISO date')


def inclusive_end_to_exclusive(value):
    """Convert an inclusive date to an exclusive date, without truncation."""
    try:
        return (_date(value, 'end') + timedelta(days=1)).isoformat()
    except OverflowError:
        _error('end', 'inclusive end cannot be converted')


def event_local_date(instant, zone):
    """Convert an offset-aware ISO instant to a date in the named zone."""
    try:
        dt = datetime.fromisoformat(instant.replace('Z', '+00:00'))
        if dt.tzinfo is None or dt.utcoffset() is None:
            raise ValueError('offset required')
        return dt.astimezone(ZoneInfo(zone)).date().isoformat()
    except (ValueError, KeyError, TypeError) as exc:
        raise RegistryError(f'event instant/time zone: {exc}') from exc


def _number(value, path, integer=False):
    if not isinstance(value, str) or not re.fullmatch(r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?', value):
        _error(path, 'expected an exact decimal string')
    try:
        number = Decimal(value)
    except InvalidOperation:
        _error(path, 'invalid decimal')
    if integer and number != number.to_integral_value():
        _error(path, 'expected an integer')
    return number


def convert_rate(value, source, target):
    """Convert only the three explicitly compatible rate units."""
    units = {'percent', 'percentage_point', 'basis_point'}
    # A rate and a rate difference are distinct quantities.
    if source not in units or target not in units or ((source == 'percent') != (target == 'percent')):
        _error('unit', f'incompatible conversion {source} to {target}')
    number = _number(value, 'value')
    sign, digits, exponent = number.as_tuple()
    shift = (2 if target == 'basis_point' else 0) - (2 if source == 'basis_point' else 0)
    return Decimal((sign, digits, exponent + shift))


def _before_end(value, end):
    return end == 'ongoing' or value < end


def _overlap(left, right):
    return _before_end(left['start'], right['end']) and _before_end(right['start'], left['end'])


def _strings(value, path):
    if isinstance(value, str):
        return
    if isinstance(value, list):
        for i, item in enumerate(value):
            _strings(item, f'{path}/{i}')
        return
    if isinstance(value, dict):
        for key, item in value.items():
            _strings(item, f'{path}/{key}')
        return
    _error(path, 'values must contain only strings, lists and maps')


def _value(setting, value, path):
    kind = setting['type']
    unit = setting['unit']
    if kind not in ('decimal', 'integer') and unit != 'none':
        _error(path, 'non-numeric type requires unit none')
    if kind in ('decimal', 'integer'):
        number = _number(value, path, kind == 'integer')
        for name, compare in [('minimum', lambda x: number < x), ('maximum', lambda x: number > x)]:
            if name in setting and compare(_number(setting[name], path + '/' + name)):
                _error(path, f'value outside {name}')
    elif kind == 'boolean' and value not in ('true', 'false'):
        _error(path, 'boolean must be quoted true or false')
    elif kind in ('text', 'choice') and (not isinstance(value, str) or not value):
        _error(path, 'expected nonempty text')
    elif kind == 'choice' and value not in setting.get('choices', []):
        _error(path, 'unsupported choice')
    elif kind == 'calendar':
        if not isinstance(value, list) or not all(isinstance(x, str) for x in value) or len(value) != len(set(value)):
            _error(path, 'calendar must be a list of distinct dates')
        for i, item in enumerate(value):
            _date(item, f'{path}/{i}')
    elif kind == 'table' and (not isinstance(value, list) or not all(isinstance(x, dict) for x in value)):
        _error(path, 'table must be an ordered list of maps')
    elif kind == 'object' and not isinstance(value, dict):
        _error(path, 'expected a map')
    _strings(value, path)


def load_registry(path, allowed_source_ids, allowed_decision_ids):
    """Load and validate a registry against caller-supplied immutable ID sets."""
    try:
        with open(path, encoding='utf-8') as stream:
            data = yaml.load(stream, Loader=_Loader)
    except (yaml.YAMLError, OSError) as exc:
        raise RegistryError(f'{path}: {exc}') from exc
    schema = json.loads((Path(__file__).resolve().parent.parent / 'schemas/lending.schema.json').read_text(encoding='utf-8'))
    errors = sorted(jsonschema.Draft202012Validator(schema).iter_errors(data), key=lambda e: list(map(str, e.absolute_path)))
    if errors:
        error = errors[0]
        _error('/' + '/'.join(map(str, error.absolute_path)), error.message)
    settings, row_ids = {}, {}
    sources, decisions = set(allowed_source_ids), set(allowed_decision_ids)
    for index, item in enumerate(data['settings']):
        loc = f'/settings/{index}'
        key = item['key']
        if key in settings:
            _error(loc + '/key', f'duplicate setting {key}')
        settings[key] = item
        if key in ('control.mi2', 'control.dual_control') and item['type'] != 'boolean':
            _error(loc + '/type', 'required control must be boolean')
        allowed = sources if item['kind'] in ('law', 'interpretation', 'guidance', 'reference_data') else decisions
        if item['reference'] not in allowed:
            _error(loc + '/reference', f'unknown reference {item["reference"]}')
        if item['type'] == 'choice' and not item.get('choices'):
            _error(loc + '/choices', 'choice requires choices')
        if item['type'] != 'choice' and 'choices' in item:
            _error(loc + '/choices', 'choices require choice type')
        if item['type'] not in ('decimal', 'integer') and item['unit'] != 'none':
            _error(loc + '/unit', 'non-numeric type requires unit none')
        if item['type'] not in ('decimal', 'integer') and any(x in item for x in ('minimum', 'maximum', 'operator')):
            _error(loc, 'numeric bounds and operator require a numeric type')
        bounds = {name: _number(item[name], loc + '/' + name, item['type'] == 'integer')
                  for name in ('minimum', 'maximum') if name in item}
        if 'minimum' in bounds and 'maximum' in bounds and bounds['minimum'] > bounds['maximum']:
            _error(loc, 'minimum exceeds maximum')
        windows = []
        for i, row in enumerate(item['rows']):
            rloc = f'{loc}/rows/{i}'
            if row['id'] in row_ids:
                _error(rloc + '/id', 'duplicate row ID')
            row_ids[row['id']] = (row, rloc, key)
            start = _date(row['start'], rloc + '/start')
            end = None if row['end'] == 'ongoing' else _date(row['end'], rloc + '/end')
            if end is not None and start >= end:
                _error(rloc, 'end must be after start')
            windows.append((start, row, rloc))
            if 'reference' in row and row['reference'] not in allowed:
                _error(rloc + '/reference', f'unknown reference {row["reference"]}')
            if row['status'] == 'known':
                _value(item, row['value'], rloc + '/value')
                if key in ('control.mi2', 'control.dual_control') and row['value'] != 'true':
                    _error(rloc + '/value', 'required control cannot be disabled')
        windows.sort(key=lambda window: window[0])
        for previous, current in zip(windows, windows[1:]):
            if _overlap(previous[1], current[1]):
                _error(current[2], 'overlapping windows')
    for row, loc, key in row_ids.values():
        seen = {row['id']}
        prior = row['predecessor']
        while prior:
            if prior in seen:
                _error(loc + '/predecessor', 'cycle in predecessor chain')
            if prior not in row_ids or row_ids[prior][2] != key:
                _error(loc + '/predecessor', 'unknown predecessor for setting')
            seen.add(prior)
            predecessor = row_ids[prior][0]
            if predecessor['end'] == 'ongoing' or predecessor['end'] > row['start']:
                _error(loc + '/predecessor', 'predecessor must end no later than the successor starts')
            row = predecessor
            prior = predecessor['predecessor']
    for key, item in settings.items():
        if 'floor' not in item:
            continue
        loc = f'/settings/{key}/floor'
        floor = settings.get(item['floor'])
        if item['kind'] not in ('policy', 'adoption') or floor is None or floor['kind'] not in ('law', 'interpretation'):
            _error(loc, 'policy floor must reference law or official interpretation')
        if any(item[x] != floor[x] for x in ('type', 'unit', 'scope', 'selector')):
            _error(loc, 'floor type, unit, scope and selector must match')
        if item['restriction'] == 'required' and item['type'] != 'boolean':
            _error(loc, 'required restriction needs boolean values')
        if item['restriction'] != 'required' and item['type'] not in ('decimal', 'integer'):
            _error(loc, 'numeric restriction needs numeric values')
        for row in item['rows']:
            for legal in floor['rows']:
                if _overlap(row, legal) and row['status'] == legal['status'] == 'known':
                    a, b = row['value'], legal['value']
                    if item['restriction'] == 'required':
                        bad = b == 'true' and a != 'true'
                    else:
                        a, b = Decimal(a), Decimal(b)
                        bad = a < b if item['restriction'] == 'minimum' else a > b
                    if bad:
                        _error(loc, f'policy row {row["id"]} weakens legal row {legal["id"]}')
    return Registry(data, settings)


class Registry:
    def __init__(self, data, settings):
        self._data, self._settings = deepcopy(data), deepcopy(settings)

    @property
    def data(self):
        """Return an independent projection, never the validated state."""
        return deepcopy(self._data)

    @property
    def settings(self):
        return deepcopy(self._settings)

    def lookup(self, key, selector, as_of, scope):
        """Return selected row or review required; never use file order."""
        item = self._settings.get(key)
        if item is None or item['selector'] != selector or item['scope'] != scope:
            return {'status': 'review_required', 'reason': 'missing setting, selector or scope'}
        _date(as_of, 'as_of')
        rows = [r for r in item['rows'] if r['start'] <= as_of and _before_end(as_of, r['end'])]
        if not rows or rows[0]['status'] == 'unknown' or item['kind'] == 'unresolved':
            return {'status': 'review_required', 'reason': 'missing or unresolved value'}
        if 'floor' in item:
            floor = self.lookup(item['floor'], selector, as_of, scope)
            if floor['status'] != 'known':
                return {'status': 'review_required', 'reason': 'legal floor unresolved'}
        return {'status': 'known', 'value': deepcopy(rows[0]['value']), 'row': rows[0]['id'],
                'kind': item['kind'], 'reference': rows[0].get('reference', item['reference'])}
