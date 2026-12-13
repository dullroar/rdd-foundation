"""Reconcile the frozen seed against the two baseline trees.

This module does not yet implement the source-site census.
"""

from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import re
from urllib.parse import urlparse

import yaml


def read_csv(path):
    with Path(path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def baseline_counts(los, compliance):
    """Count native inputs. Check the bytes of every declared source."""
    los = Path(los)
    compliance = Path(compliance)
    parameter_files = sorted((los / "data/reference/parameters").glob("*.csv"))
    rows = [row for path in parameter_files for row in read_csv(path)]
    decisions = read_csv(los / "docs/institution/decisions.csv")
    manifests = sorted(compliance.glob("compliance_mcp/*/pack/manifest.yaml"))
    sources = []
    for path in manifests:
        manifest = yaml.safe_load(path.read_text(encoding="utf-8"))
        for source in manifest["sources"]:
            relative = Path(source["local_path"])
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError("unsafe source path")
            target = (compliance / relative).resolve(strict=True)
            if not target.is_relative_to(compliance.resolve()):
                raise ValueError("source path escapes baseline")
            actual = sha256(target.read_bytes()).hexdigest()
            if actual != source["sha256"]:
                raise ValueError(f"source digest mismatch: {relative.as_posix()}")
            sources.append((relative.as_posix(), source["id"], actual))
    return {
        "parameter_rows": len(rows),
        "parameter_names": len({row["parameter"] for row in rows}),
        "decision_ids": len({row["id"] for row in decisions}),
        "manifests": len(manifests),
        "source_entries": len(sources),
    }


def seed_counts(path):
    """Count the original seed without changing it."""
    return dict(Counter(row["kind"] for row in read_csv(path)))


def reconcile_seed(seed_path, los, compliance):
    """Check the seed identities and source hashes against native files.

    Multisets matter: two identical source rows are still two declared entries.
    The seed is not a runtime configuration file.
    """
    seed = read_csv(seed_path)
    los = Path(los)
    compliance = Path(compliance)
    parameters = Counter()
    for path in sorted((los / "data/reference/parameters").glob("*.csv")):
        for row in read_csv(path):
            parameters[(path.relative_to(los).as_posix(), row["parameter"],
                        row["scope"], row["mark"], row["effective_from"],
                        row["effective_to"], row["decision"])] += 1
    expected_parameters = Counter(
        (r["path"], r["key"], r["scope_or_source_type"], r["mark"],
         r["from"], r["through"], r["decision_or_digest"])
        for r in seed if r["kind"] == "los-value"
    )
    actual_decisions = {r["id"] for r in read_csv(los / "docs/institution/decisions.csv")}
    expected_decisions = {r["key"] for r in seed if r["kind"] == "los-decision"}
    actual_sources = Counter()
    for path in sorted(compliance.glob("compliance_mcp/*/pack/manifest.yaml")):
        manifest = yaml.safe_load(path.read_text(encoding="utf-8"))
        for source in manifest["sources"]:
            actual_sources[(source["local_path"], source["id"], source["type"],
                            source["sha256"])] += 1
    expected_sources = Counter(
        (r["path"], r["key"], r["scope_or_source_type"], r["decision_or_digest"])
        for r in seed if r["kind"] == "compliance-source"
    )
    differences = []
    if parameters != expected_parameters:
        differences.append("LOS parameter seed differs from native rows")
    if actual_decisions != expected_decisions:
        differences.append("LOS decision IDs differ from the seed")
    if actual_sources != expected_sources:
        differences.append("Compliance manifest entries differ from the seed")
    return differences


def recount_issues(seed_path, los, compliance):
    """Read the native status at each frozen locator, without renumbering it."""
    counts = Counter()
    seen = set()
    for row in read_csv(seed_path):
        seed_id = row["seed_id"]
        if seed_id in seen:
            raise ValueError(f"duplicate issue seed: {seed_id}")
        seen.add(seed_id)
        repo = row["repository"]
        if repo == "reg-driven-los-poc":
            root, pin = Path(los), "a6524b643334cd856f5235e09a86f9e7f846d0db"
        elif repo == "compliance_poc":
            root, pin = Path(compliance), "2878a0cb6e3abfe352712c4ed22a962b335e15ef"
        else:
            raise ValueError(f"unknown issue repository: {repo}")
        parsed = urlparse(row["pinned_issue"])
        prefix = f"/dullroar/{repo}/blob/{pin}/"
        if parsed.netloc != "github.com" or not parsed.path.startswith(prefix):
            raise ValueError(f"unexpected issue locator: {seed_id}")
        relative = Path(parsed.path.removeprefix(prefix))
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"unsafe issue path: {seed_id}")
        path = (root / relative).resolve(strict=True)
        if not path.is_relative_to(root.resolve()):
            raise ValueError(f"issue path escapes baseline: {seed_id}")
        lines = path.read_text(encoding="utf-8").splitlines()
        match = re.fullmatch(r"L(\d+)", parsed.fragment)
        if not match:
            raise ValueError(f"invalid issue line: {seed_id}")
        index = int(match.group(1)) - 1
        if index < 0 or index >= len(lines):
            raise ValueError(f"issue line outside file: {seed_id}")
        if repo == "compliance_poc":
            if lines[index] != f"## {row['heading_or_file_id']}":
                raise ValueError(f"issue heading changed: {seed_id}")
            end = next((i for i in range(index + 1, len(lines))
                        if lines[i].startswith("## ")), len(lines))
            statuses = [m.group(1) for line in lines[index + 1:end]
                        if (m := re.fullmatch(r"Status: (open|deferred)", line))]
        else:
            if relative.stem != row["heading_or_file_id"] or index != 0:
                raise ValueError(f"issue file changed: {seed_id}")
            statuses = [m.group(1) for line in lines[:lines.index("---", 1)]
                        if (m := re.fullmatch(r"status: (open|deferred)", line))]
        if len(statuses) != 1 or statuses[0] != row["baseline_status"]:
            raise ValueError(f"issue status changed or ambiguous: {seed_id}")
        counts[(repo, relative.as_posix(), statuses[0])] += 1
    return dict(sorted(counts.items()))
