"""Validate the bounded, offline review exchange; do not evaluate loans."""

from datetime import date, datetime
from decimal import Decimal
from functools import lru_cache
from fnmatch import fnmatchcase
from hashlib import sha256
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry

from foundation.catalog import DOMAINS

ROOT = Path(__file__).resolve().parents[1]
DOMAIN_KEYS = tuple(d.key for d in DOMAINS)
MAX_BYTES = 262144
MAX_DEPTH = 24
MAX_NODES = 20000
TIMEOUT_SECONDS = 10
REF = re.compile(r"ref-[a-z0-9][a-z0-9-]{0,59}\Z")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2}))?\Z")
TIME = re.compile(r"(?:[01]\d|2[0-3]):[0-5]\d\Z")
FORBIDDEN = {"date_of_birth", "birth_date", "ssn", "tax_id", "social_security_number", "name", "address", "property_address", "email", "phone", "endpoint", "url", "uri", "notes", "note", "document_body", "credit_report", "lar", "raw_record"}
COMPARABLE_FIELDS = {
    ("brr", "/requested_amount"): ("requested_amount", "USD"),
    ("brr", "/approved_amount"): ("approved_amount", "USD"),
    ("hpml", "/principal_obligation"): ("principal", "USD"),
    ("trid", "/application_received_date"): ("application_receipt", "date"),
    ("ecoa", "/application_received_date"): ("application_receipt", "date"),
    ("ecoa", "/decision_date"): ("decision_date", "date"),
    ("hmda", "/reported_rate_spread"): ("rate_spread", "percentage_points"),
}
EVENT_FIELDS = {"application_received_date": "receipt", "decision_date": "decision", "rate_set_date": "rate_set", "consummation_date": "consummation", "settlement_date": "settlement", "booking_date": "booking"}


class ContractError(ValueError):
    """The exchange cannot be validated safely."""


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ContractError("duplicate JSON key")
        result[key] = value
    return result


def loads(data):
    """Parse one bounded JSON document and preserve decimal precision."""
    if not isinstance(data, (bytes, str)) or len(data.encode() if isinstance(data, str) else data) > MAX_BYTES:
        raise ContractError("message exceeds byte limit")
    try:
        obj = json.loads(data, object_pairs_hook=_pairs, parse_float=Decimal,
                         parse_constant=lambda _: (_ for _ in ()).throw(ContractError("non-finite number")))
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise ContractError("invalid JSON") from exc
    _bounds(obj)
    return obj


def _bounds(obj):
    count = 0
    def walk(value, depth):
        nonlocal count
        count += 1
        if count > MAX_NODES or depth > MAX_DEPTH:
            raise ContractError("message nesting or count limit exceeded")
        if isinstance(value, dict):
            if len(value) > 1024 or any(not isinstance(k, str) or len(k) > 300 for k in value):
                raise ContractError("invalid object")
            for v in value.values():
                walk(v, depth + 1)
        elif isinstance(value, list):
            if len(value) > 1024:
                raise ContractError("array limit exceeded")
            for v in value:
                walk(v, depth + 1)
        elif isinstance(value, str):
            if len(value) > 4096:
                raise ContractError("string limit exceeded")
        elif isinstance(value, Decimal):
            if not value.is_finite() or abs(value.adjusted()) > 20:
                raise ContractError("invalid number")
        elif isinstance(value, float):
            raise ContractError("use exact JSON decimal values")
        elif isinstance(value, int) and not isinstance(value, bool) and abs(value) > 10**20:
            raise ContractError("number limit exceeded")
        elif value is not None and not isinstance(value, (bool, int)):
            raise ContractError("unsupported JSON value")
    walk(obj, 0)


def canonical(obj):
    """Canonical UTF-8 JSON; decimals remain exact JSON numbers."""
    _bounds(obj)
    def emit(value):
        if isinstance(value, dict):
            return "{" + ",".join(json.dumps(k, ensure_ascii=False) + ":" + emit(value[k]) for k in sorted(value)) + "}"
        if isinstance(value, list):
            return "[" + ",".join(emit(v) for v in value) + "]"
        if isinstance(value, Decimal):
            text = format(value, "f")
            if "." in text:
                text = text.rstrip("0").rstrip(".")
            return "0" if Decimal(text) == 0 else text
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    data = emit(obj).encode("utf-8")
    if len(data) > MAX_BYTES:
        raise ContractError("message exceeds byte limit")
    return data


def input_digest(request):
    content = {k: v for k, v in request.items() if k not in {"role", "correlation", "input_digest"}}
    return sha256(canonical(content)).hexdigest()


def decision_digest(response):
    return sha256(canonical({"input_digest": response["input_digest"], "decisions_digest": response["decisions_digest"], "comparison_digest": response["comparison_digest"], "domains": response["domains"], "auditor": response["auditor"], "operational_state": response["operational_state"], "overflow": response["overflow"]})).hexdigest()


def comparison_digest(proofs):
    return sha256(canonical(proofs)).hexdigest()


def _load(path):
    return json.loads(path.read_bytes(), object_pairs_hook=_pairs, parse_float=Decimal)


def _schema_safe(node, native=False):
    if isinstance(node, dict):
        for key, value in node.items():
            if key in ("$ref", "$dynamicRef") and (not isinstance(value, str) or not value.startswith("#/") or key == "$dynamicRef"):
                raise ContractError("external or dynamic schema reference")
            if native and key == "$id":
                raise ContractError("native schema has an unexpected resource ID")
            if key == "$schema" and value != "https://json-schema.org/draft/2020-12/schema":
                raise ContractError("unexpected schema dialect")
            _schema_safe(value, native)
    elif isinstance(node, list):
        for value in node:
            _schema_safe(value, native)


@lru_cache(maxsize=None)
def _validator(name):
    path = ROOT / "contracts" / ("native/" + name + ".json" if name in (*DOMAIN_KEYS, "auditor") else name + ".schema.json")
    data = path.read_bytes()
    native = name in (*DOMAIN_KEYS, "auditor")
    if native:
        census = _load(ROOT / "inventory/baseline.json")
        matches = [r for r in census["files"] if r["repository"] == "compliance" and r["path"] == f"compliance_mcp/{name}/pack/input.schema.json"]
        if len(matches) != 1 or sha256(data).hexdigest() != matches[0]["sha256"]:
            raise ContractError("native schema does not match pinned census")
    schema = loads(data)
    _schema_safe(schema, native)
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, registry=Registry(), format_checker=FormatChecker())


def _validate(name, value):
    try:
        errors = list(_validator(name).iter_errors(value))
    except Exception as exc:
        raise ContractError("schema resolution failed offline") from exc
    if errors:
        raise ContractError("invalid " + name + " schema at " + "/".join(map(str, errors[0].absolute_path)))
    _formats(value, _validator(name).schema, _validator(name).schema)


def _formats(value, node, root):
    """Check declared dates without optional jsonschema format packages."""
    if not isinstance(node, dict):
        return
    if "$ref" in node:
        _formats(value, _pointer(root, node["$ref"][1:]), root)
        return
    fmt = node.get("format")
    if isinstance(value, str) and fmt == "date":
        try:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                raise ValueError("invalid date form")
            date.fromisoformat(value)
        except ValueError as exc:
            raise ContractError("invalid calendar date") from exc
    if isinstance(value, str) and fmt == "date-time":
        if not DATE.fullmatch(value) or "T" not in value:
            raise ContractError("invalid date-time form")
        _instant(value)
    if isinstance(value, dict):
        for key, item in value.items():
            if key in node.get("properties", {}):
                _formats(item, node["properties"][key], root)
    elif isinstance(value, list) and isinstance(node.get("items"), dict):
        for item in value:
            _formats(item, node["items"], root)
    for key in ("allOf", "anyOf", "oneOf"):
        for child in node.get(key, []):
            _formats(value, child, root)


def _case_privacy(case, schema):
    """Only typed, named native paths may cross; free strings are opaque refs."""
    def resolve(node):
        seen = set()
        while "$ref" in node:
            ref = node["$ref"]
            if ref in seen or not ref.startswith("#/$defs/"):
                raise ContractError("unsafe native reference")
            seen.add(ref)
            node = _pointer(schema, ref[1:])
        return node
    def walk(value, node, field=""):
        node = resolve(node)
        if not isinstance(node, dict) or not node:
            raise ContractError("untyped native path is unsupported")
        if isinstance(value, dict):
            props = node.get("properties")
            if not isinstance(props, dict):
                raise ContractError("open native object is unsupported")
            for key, item in value.items():
                if key.lower() in FORBIDDEN:
                    raise ContractError("restricted native field")
                if key not in props:
                    raise ContractError("unknown native field")
                walk(item, props[key], key)
        elif isinstance(value, list):
            item_schema = node.get("items")
            if not isinstance(item_schema, dict) or not item_schema:
                raise ContractError("untyped native array is unsupported")
            for item in value:
                walk(item, item_schema, field)
        elif isinstance(value, str):
            enums = node.get("enum", [])
            safe_state = field in ("property_state", "credential_state") and re.fullmatch(r"[A-Z]{2}", value)
            safe_zone = field == "zone" and re.fullmatch(r"[A-Z][A-Z0-9]{0,4}", value)
            if field == "table_date":
                _formats(value, {"format": "date"}, {})
            if not (value in enums or REF.fullmatch(value) or safe_state or safe_zone or (node.get("format") in ("date", "date-time") and DATE.fullmatch(value)) or (field == "table_date" and DATE.fullmatch(value)) or (node.get("pattern") and TIME.fullmatch(value))):
                raise ContractError("uncontrolled native string")
        elif not any(key in node for key in ("type", "enum", "const")):
            raise ContractError("untyped native value is unsupported")
    walk(case, schema)


def _leaves(value, path=""):
    if isinstance(value, dict) and value:
        for key, item in value.items():
            yield from _leaves(item, path + "/" + key.replace("~", "~0").replace("/", "~1"))
    elif isinstance(value, list) and value:
        for i, item in enumerate(value):
            yield from _leaves(item, path + "/" + str(i))
    else:
        yield path


def _instant(value):
    try:
        offset = re.search(r"([+-])(\d{2}):(\d{2})\Z", value)
        if offset and (int(offset.group(2)) > 23 or int(offset.group(3)) > 59):
            raise ValueError("invalid offset")
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError("timezone missing")
        return parsed
    except ValueError as exc:
        raise ContractError("invalid instant") from exc


def _pointer(value, path):
    for token in path.split("/")[1:]:
        token = token.replace("~1", "/").replace("~0", "~")
        if isinstance(value, list):
            if not token.isdigit() or str(int(token)) != token or int(token) >= len(value):
                raise ContractError("invalid evidence pointer")
            value = value[int(token)]
        elif isinstance(value, dict) and token in value:
            value = value[token]
        else:
            raise ContractError("invalid evidence pointer")
    return value


def validate_request(request, expected_bundle, expected_config):
    """Validate one request against trusted selected release digests."""
    canonical(request)
    _validate("request", request)
    if request["bundle_digest"] != expected_bundle or request["config_digest"] != expected_config:
        raise ContractError("stale bundle or configuration")
    try:
        ZoneInfo(request["time_zone"])
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ContractError("invalid time zone") from exc
    _instant(request["as_of"])
    cases = request["cases"]
    if [c["domain"] for c in cases] != list(DOMAIN_KEYS):
        raise ContractError("domains must appear exactly once in directory order")
    required = set()
    case_by_key = {}
    for entry in cases:
        if entry["state"] == "ready":
            key = entry["domain"]
            case = entry["case"]
            schema = _load(ROOT / "contracts/native" / (key + ".json"))
            _case_privacy(case, schema)
            _validate(key, case)
            case_by_key[key] = case
            required.update((key, path) for path in _leaves(case))
    found = set()
    for ev in request["evidence"]:
        key = (ev["domain"], ev["field"])
        if key in found or key not in required or ev["request_ref"] != request["request_ref"]:
            raise ContractError("evidence does not identify a unique case field")
        if _instant(ev["recorded_at"]) > _instant(request["as_of"]):
            raise ContractError("evidence recorded after review")
        _instant(ev["effective_at"])
        field = ev["field"].rsplit("/", 1)[-1]
        if field in EVENT_FIELDS:
            value = _pointer(case_by_key[ev["domain"]], ev["field"])
            if value is not None:
                zone = ZoneInfo(request["time_zone"])
                event_day = date.fromisoformat(value)
                if ev["event"] != EVENT_FIELDS[field]:
                    raise ContractError("event evidence does not match the recorded date")
                if event_day > _instant(request["as_of"]).astimezone(zone).date():
                    raise ContractError("completed event is after review")
        found.add(key)
    if found != required:
        raise ContractError("missing field-level evidence")
    if input_digest(request) != request["input_digest"]:
        raise ContractError("input digest mismatch")
    return request


def _plain(value):
    if re.search(r"[<>]|https?://|www\.|@|\b(?:ssn|date of birth|street address)\b", value, re.I):
        raise ContractError("unsafe response text")


@lru_cache(maxsize=1)
def _catalog():
    data = _load(ROOT / "catalog/mapping.json")
    return {(r["domain"], r["id"]): r for r in data["rows"] if r.get("repository") == "compliance" and r.get("kind") in ("requirement", "policy_auditor")}


def _check_observation(observation, request):
    domain, field = observation["domain"], observation["field"]
    if COMPARABLE_FIELDS.get((domain, field)) != (observation["meaning"], observation["unit"]):
        raise ContractError("unregistered comparison meaning")
    records = [e for e in request["evidence"] if e["domain"] == domain and e["field"] == field]
    if len(records) != 1:
        raise ContractError("comparison lacks field evidence")
    evidence = records[0]
    pairs = {"request_ref": "request_ref", "subject_ref": "subject_ref", "document_ref": "source_ref", "source_version": "source_version", "purpose": "purpose", "event": "event", "at": "effective_at", "meaning": "meaning", "unit": "unit"}
    if any(observation[left] != evidence[right] for left, right in pairs.items()):
        raise ContractError("comparison scope differs from evidence")
    case = next(c for c in request["cases"] if c["domain"] == domain)
    if case["state"] != "ready":
        raise ContractError("comparison case did not run")
    value = _pointer(case["case"], field)
    if value is None or isinstance(value, (bool, list, dict)) or str(value) != observation["value"]:
        raise ContractError("comparison value differs from evidence")


def _validate_proofs(proofs, domains, request):
    if not isinstance(proofs, list) or len(proofs) > 18:
        raise ContractError("invalid comparison proofs")
    schema = _load(ROOT / "contracts/response.schema.json")
    validator = Draft202012Validator({"$ref": "#/$defs/comparison", "$defs": schema["$defs"]}, registry=Registry(), format_checker=FormatChecker())
    states = {d["domain"]: d["comparison"] for d in domains}
    expected = {key for key, status in states.items() if status in ("match", "conflict", "different_scope")}
    seen = set()
    for item in proofs:
        if not isinstance(item, dict) or set(item) != {"domain", "proof"} or item["domain"] in seen or item["domain"] not in expected:
            raise ContractError("invalid comparison proof identity")
        seen.add(item["domain"])
        comp = item["proof"]
        if list(validator.iter_errors(comp)) or comp["status"] != states[item["domain"]]:
            raise ContractError("comparison proof does not match response")
        _formats(comp, schema["$defs"]["comparison"], schema)
        left, right = comp["left"], comp["right"]
        _check_observation(left, request)
        _check_observation(right, request)
        same = all(left[k] == right[k] for k in left if k not in ("domain", "field", "value"))
        if comp["status"] == "different_scope":
            if same or comp.get("reason") != "different_scope":
                raise ContractError("different scope requires different evidence and reason")
        elif not same or (left["value"] == right["value"]) != (comp["status"] == "match"):
            raise ContractError("comparison meaning or value mismatch")
    if seen != expected:
        raise ContractError("comparison proof missing")


def validate_response(response, request, expected_bundle, expected_config, comparison_proofs=None):
    """Validate transport. FSO hidden comparisons need assembly verification."""
    validate_request(request, expected_bundle, expected_config)
    canonical(response)
    _validate("response", response)
    for field in ("version", "role", "application_ref", "request_ref", "as_of", "bundle_digest", "config_digest", "input_digest"):
        if response[field] != request[field]:
            raise ContractError("response identity or release mismatch")
    if response["view"]["kind"] != request["role"]:
        raise ContractError("cross-role response")
    if [d["domain"] for d in response["domains"]] != list(DOMAIN_KEYS):
        raise ContractError("response domain directory mismatch")
    for domain, case in zip(response["domains"], request["cases"]):
        if case["state"] != "ready" and domain["state"] not in ("unavailable", "not_run", "unable_to_determine", "missing_proof"):
            raise ContractError("a limited case cannot become a pass")
        if case["state"] != "ready" and domain["coverage"] != "unknown":
            raise ContractError("limited case cannot establish coverage")
        if domain["coverage"] == "outside_scope" and domain["state"] != "not_applicable":
            raise ContractError("outside scope has inconsistent outcome")
        if (domain["state"] in ("not_run", "unavailable", "unable_to_determine", "missing_proof", "not_yet_due") or domain["comparison"] in ("missing", "not_run", "different_scope")) and "reason" not in domain:
            raise ContractError("limited result or skipped comparison requires a reason")
        if domain["comparison"] == "different_scope" and domain.get("reason") != "different_scope":
            raise ContractError("different scope requires a reason")
    view = response["view"]
    _plain(view["summary"])
    if view["kind"] == "loan_officer":
        if comparison_proofs is not None:
            _validate_proofs(comparison_proofs, response["domains"], request)
            if comparison_digest(comparison_proofs) != response["comparison_digest"]:
                raise ContractError("comparison digest mismatch")
        elif not any(d["comparison"] in ("match", "conflict", "different_scope") for d in response["domains"]) and response["comparison_digest"] != comparison_digest([]):
            raise ContractError("unexpected comparison digest")
        for action in view["actions"]:
            _plain(action["text"])
            if action["link_id"] not in set(DOMAIN_KEYS) | {"rerun"}:
                raise ContractError("unknown action link")
    else:
        _validate_proofs(view["comparisons"], response["domains"], request)
        if comparison_digest(view["comparisons"]) != response["comparison_digest"]:
            raise ContractError("comparison digest mismatch")
        for finding in view["findings"]:
            row = _catalog().get((finding["domain"], finding["rule_id"]))
            if not row or finding["citation"] not in row.get("citations", "").split("; ") or finding["basis"] != row.get("basis"):
                raise ContractError("finding is not a catalog duty")
            if finding["evidence_ref"] not in {e["source_ref"] for e in request["evidence"]}:
                raise ContractError("finding evidence is not in request")
            if not any(e["source_ref"] == finding["evidence_ref"] and e["source_version"] == finding["source_version"] and e["domain"] == finding["domain"] for e in request["evidence"]):
                raise ContractError("finding source version or scope mismatch")
            matching = [e for e in request["evidence"] if e["source_ref"] == finding["evidence_ref"] and e["source_version"] == finding["source_version"] and e["domain"] == finding["domain"] and e["field"] == finding["fact"]["field"]]
            selected = next(c for c in request["cases"] if c["domain"] == finding["domain"])
            if not matching or selected["state"] != "ready" or canonical(_pointer(selected["case"], finding["fact"]["field"])) != canonical(finding["fact"]["value"]):
                raise ContractError("finding fact is not supported by scoped evidence")
    if decision_digest(response) != response["decision_digest"]:
        raise ContractError("decision digest mismatch")
    return response


def validate_assembly(response, request, expected_bundle, expected_config, proofs, decisions):
    """Validate producer-side actual decision projections and comparisons."""
    _validate("decisions", decisions)
    if sha256(canonical(decisions)).hexdigest() != response["decisions_digest"]:
        raise ContractError("native decision digest mismatch")
    response_domains = {d["domain"]: d for d in response["domains"]}
    if not set(decisions).issubset(set(DOMAIN_KEYS) | {"auditor"}):
        raise ContractError("unknown native decision")
    for key, row in response_domains.items():
        if row["state"] not in ("not_run", "unavailable"):
            record = decisions.get(key)
            if not record or record["state"] != row["state"] or record["coverage"] != row["coverage"] or not record["rules"]:
                raise ContractError("domain outcome is not backed by a native decision")
    for key, record in decisions.items():
        if key != "auditor":
            if record["state"] != response_domains[key]["state"] or record["coverage"] != response_domains[key]["coverage"]:
                raise ContractError("native decision differs from domain result")
            ids = [rule["rule_id"] for rule in record["rules"]]
            if len(ids) != len(set(ids)) or any((key, rule) not in _catalog() for rule in ids):
                raise ContractError("unknown or duplicate native rule")
        else:
            if record["state"] != response["auditor"]["state"]:
                raise ContractError("auditor decision differs from result")
            patterns = [rule for domain, rule in _catalog() if domain == "auditor"]
            ids = [rule["rule_id"] for rule in record["rules"]]
            if len(ids) != len(set(ids)) or any(not any(fnmatchcase(rule, pattern) for pattern in patterns) for rule in ids):
                raise ContractError("unknown or duplicate auditor rule")
    if response["auditor"]["state"] not in ("not_run", "unavailable") and "auditor" not in decisions:
        raise ContractError("auditor result lacks a native decision")
    if "auditor" in decisions and not (set(decisions) & set(DOMAIN_KEYS)):
        raise ContractError("auditor requires actual domain decisions")
    if response["role"] == "examiner":
        for finding in response["view"]["findings"]:
            record = decisions.get(finding["domain"])
            if not record or {"rule_id": finding["rule_id"], "outcome": finding["outcome"]} not in record["rules"]:
                raise ContractError("finding is not in native decision")
    _validate_proofs(proofs, response["domains"], request)
    if comparison_digest(proofs) != response["comparison_digest"]:
        raise ContractError("comparison digest mismatch")
    if response["role"] == "examiner" and response["view"]["comparisons"] != proofs:
        raise ContractError("examiner proof differs from internal result")
    return validate_response(response, request, expected_bundle, expected_config, proofs)
