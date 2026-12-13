"""Build and verify an offline, content-addressed historical source archive."""

import csv
from collections import Counter
from datetime import date
import hashlib
import json
import re
from pathlib import Path, PurePosixPath

import yaml

FIELDS = ("citation", "url", "issuer", "issue_date", "retrieval_date",
          "legal_effective_date", "format", "rights")
HASH = re.compile(r"[0-9a-f]{64}\Z")
ALIAS = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")


class UniqueLoader(yaml.SafeLoader):
    """Reject duplicate native keys rather than silently accepting the last."""


def unique_mapping(loader, node, deep=False):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in result:
            raise ValueError(f"duplicate YAML key: {key}")
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


def load_yaml(data):
    return yaml.load(data, Loader=UniqueLoader)


def unique_json(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_json(data):
    return json.loads(data, object_pairs_hook=unique_json)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def safe_file(root, name):
    if not isinstance(name, str) or not name or "\\" in name:
        raise ValueError("invalid path")
    rel = PurePosixPath(name)
    if rel.is_absolute() or any(p in ("", ".", "..") for p in name.split("/")):
        raise ValueError(f"unsafe path: {name}")
    root = Path(root).resolve(strict=True)
    path = root.joinpath(*rel.parts)
    if path.is_symlink() or any(p.is_symlink() for p in path.parents if p != root and p.is_relative_to(root)):
        raise ValueError(f"symlink path: {name}")
    target = path.resolve(strict=True)
    if not target.is_relative_to(root) or not target.is_file():
        raise ValueError(f"unsafe file: {name}")
    return target


def read_requests(path):
    with Path(path).open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows or any(not all(row.values()) or row["required"] not in ("yes", "no")
                       or not ALIAS.fullmatch(row["id"])
                       or row["category"] not in ("authority", "interpretation", "guidance", "reference", "statute", "secondary")
                       for row in rows):
        raise ValueError("invalid request ledger")
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("duplicate request ID")
    return rows


def validate_requests(ledger, entries, require_complete=False):
    expected = {row["id"]: row for row in ledger}
    if not isinstance(entries, list) or any(not isinstance(x, dict) for x in entries):
        raise ValueError("requests must be a list of objects")
    seen = set()
    for entry in entries:
        ident = entry.get("request_id")
        if ident not in expected or ident in seen:
            raise ValueError(f"unknown or duplicate request: {ident}")
        seen.add(ident)
        status = entry.get("status")
        if status == "acquired":
            for key in (*FIELDS, "path", "sha256"):
                if not isinstance(entry.get(key), str) or not entry[key].strip():
                    raise ValueError(f"{ident}: missing {key}")
            if not HASH.fullmatch(entry["sha256"]):
                raise ValueError(f"{ident}: invalid digest")
            try:
                date.fromisoformat(entry["retrieval_date"])
            except ValueError as exc:
                raise ValueError(f"{ident}: invalid retrieval date") from exc
            if entry["rights"].strip().lower() in ("unknown", "pending", "unreviewed"):
                raise ValueError(f"{ident}: reuse decision required")
            if ident == "ybs-bl-040" and entry["sha256"] != "9a68c1731d85c208bc9e2bec1f438e3e3336478285f442ec213f61d403a02ced":
                raise ValueError("ybs-bl-040 differs from the historical original digest")
            for key in ("aliases", "supersedes"):
                if not isinstance(entry.get(key), list) or any(not isinstance(v, str) or not ALIAS.fullmatch(v) for v in entry[key]):
                    raise ValueError(f"{ident}: invalid {key}")
        elif status in ("unavailable", "unsupported"):
            if any(key in entry for key in ("path", "sha256")):
                raise ValueError(f"{ident}: failed acquisition cannot be pinned")
            if any(not isinstance(entry.get(k), str) or not entry[k].strip() for k in ("reason", "follow_up")):
                raise ValueError(f"{ident}: missing reason or follow-up")
            if require_complete and expected[ident]["required"] == "yes":
                raise ValueError(f"required authority unavailable: {ident}")
        else:
            raise ValueError(f"{ident}: invalid status")
    if seen != set(expected):
        raise ValueError("missing requests: " + ", ".join(sorted(set(expected) - seen)))


def build(los, compliance, stage, ledger):
    """Read exact native inputs and staged records; return index and objects."""
    los, compliance, stage = Path(los), Path(compliance), Path(stage)
    manifest = load_json(safe_file(stage, "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("version") != 1:
        raise ValueError("unsupported stage version")
    entries = manifest.get("requests")
    validate_requests(ledger, entries)
    objects, records, auxiliary = {}, [], []

    def add(data, expected=None):
        if not data:
            raise ValueError("empty source")
        value = digest(data)
        if expected is not None and value != expected:
            raise ValueError("source digest mismatch")
        objects[value] = data
        return value

    manifests = sorted(compliance.glob("compliance_mcp/*/pack/manifest.yaml"))
    if len(manifests) != 19:
        raise ValueError("expected 19 native manifests")
    for path in manifests:
        name = path.relative_to(compliance).as_posix()
        raw = safe_file(compliance, name).read_bytes()
        auxiliary.append({"path": name, "sha256": add(raw)})
        doc = json.loads(json.dumps(load_yaml(raw), default=str))
        for source in doc["sources"]:
            rel = source["local_path"]
            data = safe_file(compliance, rel).read_bytes()
            sha = add(data, source["sha256"])
            records.append({"path": rel, "sha256": sha, "manifest": name,
                            "source": source, "pack_effective_date": str(doc.get("effective_date", "unknown")),
                            "issuer": "unknown", "legal_effective_date": "unknown", "rights": "unknown"})
    raw_records = [r for r in records if "/pack/sources/" in r["path"]]
    if len(records) != 178 or len({r["path"] for r in records}) != 178 or len(raw_records) != 158 or len({r["sha256"] for r in raw_records}) != 143:
        raise ValueError("native source inventory differs from baseline")
    for name in ("builders/sources.yaml", "builders/sources.lock.yaml"):
        data = safe_file(compliance, name).read_bytes()
        auxiliary.append({"path": name, "sha256": add(data)})
    for path in [los / "data/reference/annual_tables.csv", *sorted((los / "data/reference/parameters").glob("*.csv"))]:
        name = path.relative_to(los).as_posix()
        data = safe_file(los, name).read_bytes()
        auxiliary.append({"path": "los/" + name, "sha256": add(data)})
    registry = load_yaml(safe_file(compliance, "builders/sources.yaml").read_bytes())
    snapshots = {s["snapshot"] for d in registry["domains"].values() for s in d["sources"] if s.get("snapshot")}
    if snapshots != {r["path"] for r in raw_records}:
        raise ValueError("builder snapshots differ from native sources")
    lock = load_yaml(safe_file(compliance, "builders/sources.lock.yaml").read_bytes())
    if len(lock["sources"]) != 143 or any(v["domain_snapshot"] not in snapshots or not HASH.fullmatch(v["normalized_sha256"]) for v in lock["sources"].values()):
        raise ValueError("invalid normalized lock")
    aliases = {}
    for entry in entries:
        if entry["status"] != "acquired":
            continue
        data = safe_file(stage, entry["path"]).read_bytes()
        add(data, entry["sha256"])
        for alias in [entry["request_id"], *entry["aliases"]]:
            if alias in aliases and aliases[alias] != entry["sha256"]:
                raise ValueError(f"conflicting alias: {alias}")
            aliases[alias] = entry["sha256"]
    index = {"version": 1, "records": records, "auxiliary": auxiliary,
             "requests": entries, "aliases": aliases}
    return index, objects


def verify(index, archive, ledger, require_complete=True):
    if index.get("version") != 1:
        raise ValueError("unsupported archive version")
    validate_requests(ledger, index.get("requests"))
    records = index["records"]
    raw = [r for r in records if "/pack/sources/" in r["path"]]
    if len(records) != 178 or len({r["path"] for r in records}) != 178 or len(raw) != 158 or len({r["sha256"] for r in raw}) != 143:
        raise ValueError("archive source inventory incomplete")
    refs = [r["sha256"] for r in records] + [r["sha256"] for r in index["auxiliary"]]
    aux_paths = [a["path"] for a in index["auxiliary"]]
    if len(aux_paths) != len(set(aux_paths)) or not {"builders/sources.yaml", "builders/sources.lock.yaml", "los/data/reference/annual_tables.csv"}.issubset(aux_paths):
        raise ValueError("missing or duplicate historical metadata")
    aliases = {}
    for entry in index["requests"]:
        if entry["status"] == "acquired":
            refs.append(entry["sha256"])
            for alias in [entry["request_id"], *entry["aliases"]]:
                if alias in aliases and aliases[alias] != entry["sha256"]:
                    raise ValueError(f"conflicting alias: {alias}")
                aliases[alias] = entry["sha256"]
    if aliases != index["aliases"]:
        raise ValueError("alias index mismatch")
    for sha in refs:
        if not isinstance(sha, str) or not HASH.fullmatch(sha):
            raise ValueError("invalid object digest")
        data = safe_file(archive, "objects/" + sha).read_bytes()
        if not data or digest(data) != sha:
            raise ValueError(f"object digest mismatch: {sha}")
    manifests = {}
    for item in index["auxiliary"]:
        if item["path"].endswith("/pack/manifest.yaml"):
            if item["path"] in manifests:
                raise ValueError("duplicate manifest")
            manifests[item["path"]] = json.loads(json.dumps(load_yaml(safe_file(archive, "objects/" + item["sha256"]).read_bytes()), default=str))
    if len(manifests) != 19:
        raise ValueError("missing historical manifests")
    aux = {a["path"]: a["sha256"] for a in index["auxiliary"]}
    registry = load_yaml(safe_file(archive, "objects/" + aux["builders/sources.yaml"]).read_bytes())
    snapshots = {s["snapshot"] for d in registry["domains"].values() for s in d["sources"] if s.get("snapshot")}
    lock = load_yaml(safe_file(archive, "objects/" + aux["builders/sources.lock.yaml"]).read_bytes())
    if snapshots != {r["path"] for r in raw} or len(lock["sources"]) != 143 or any(v["domain_snapshot"] not in snapshots or not HASH.fullmatch(v["normalized_sha256"]) for v in lock["sources"].values()):
        raise ValueError("historical builder registry or lock mismatch")
    declared = {(name, s["local_path"], s["id"], s["sha256"]) for name, doc in manifests.items() for s in doc["sources"]}
    mapped = {(r["manifest"], r["path"], r["source"]["id"], r["sha256"]) for r in records}
    if len(declared) != 178 or mapped != declared or any(r["source"]["sha256"] != r["sha256"] for r in records):
        raise ValueError("historical mappings differ from manifests")
    for record in records:
        doc = manifests[record["manifest"]]
        originals = [s for s in doc["sources"] if s["local_path"] == record["path"]]
        if len(originals) != 1 or record["source"] != originals[0] or record["pack_effective_date"] != str(doc.get("effective_date", "unknown")):
            raise ValueError("historical metadata differs from manifest")
    if require_complete:
        validate_requests(ledger, index["requests"], require_complete=True)


def check_seed(index, path):
    with Path(path).open(encoding="utf-8", newline="") as stream:
        expected = Counter((r["path"], r["key"], r["scope_or_source_type"], r["decision_or_digest"])
                           for r in csv.DictReader(stream) if r["kind"] == "compliance-source")
    actual = Counter((r["path"], r["source"]["id"], r["source"]["type"], r["sha256"])
                     for r in index["records"])
    if len(expected) != 178 or actual != expected:
        raise ValueError("historical mappings differ from frozen seed")


def check_baseline_inventory(index, path):
    """Reconcile archive mappings and manifests with the generated frozen census."""
    census = load_json(Path(path).read_text(encoding="utf-8"))
    files = [r for r in census["files"] if r["repository"] == "compliance"]
    expected = {r["path"]: r["sha256"] for r in files}
    if len(expected) != len(files):
        raise ValueError("duplicate compliance path in baseline inventory")
    manifests = {a["path"]: a["sha256"] for a in index["auxiliary"]
                 if a["path"].endswith("/pack/manifest.yaml")}
    expected_manifests = {p: sha for p, sha in expected.items()
                          if p.startswith("compliance_mcp/") and p.endswith("/pack/manifest.yaml")}
    if len(expected_manifests) != 19 or manifests != expected_manifests:
        raise ValueError("archived manifests differ from baseline inventory")
    if any(expected.get(r["path"]) != r["sha256"] for r in index["records"]):
        raise ValueError("archived sources differ from baseline inventory")
