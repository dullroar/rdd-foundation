"""Build the native trace mapping from the two pinned local repositories.

Run with RDD_COMPLIANCE_BASE and RDD_LOS_BASE set to the verified pins.
This inventories references. It never promotes them to duty equivalence.
"""

import csv
import json
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
COMPLIANCE = Path(os.environ["RDD_COMPLIANCE_BASE"])
LOS = Path(os.environ["RDD_LOS_BASE"])


def check_pin(path, revision):
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=path, text=True).strip()
    dirty = subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=no"], cwd=path, text=True)
    if head != revision or dirty:
        raise ValueError(f"baseline is dirty or at the wrong revision: {path}")


def main():
    inventory = json.loads((ROOT / "catalog/native-trace.json").read_text())
    check_pin(COMPLIANCE, inventory["compliance_revision"])
    check_pin(LOS, inventory["los_revision"])
    deferred = {r["id"].zfill(3): r["reason"] for r in json.loads((ROOT / "catalog/los-deferred.json").read_text())["rows"]}
    los = {r["id"]: r for r in inventory["los"]}
    los_spec = (LOS / "docs/spec/regulation-driven-loan-origination-requirements.md").read_text().splitlines()
    index = json.loads((ROOT / "authorities/index.json").read_text())
    sources = {r["source"]["id"] for r in index["records"] if "id" in r.get("source", {})}
    issue_path = ROOT / "plans/archive/rdd-foundation/reference/issues.csv"
    facets = json.loads((ROOT / "catalog/los-duty-facets.json").read_text())
    disposition_data = json.loads((ROOT / "catalog/los-source-dispositions.json").read_text())
    if disposition_data["los_revision"] != inventory["los_revision"]:
        raise ValueError("disposition pin differs from native inventory")
    dispositions = {item["id"]: item for item in disposition_data["rows"]}
    if len(dispositions) != len(disposition_data["rows"]):
        raise ValueError("duplicate disposition")
    for ident, item in dispositions.items():
        if ident not in los or item["peer_state"] != "unresolved":
            raise ValueError(f"invalid disposition for {ident}")
        location = item["source_locator"]
        if (LOS / location["path"]).read_text().splitlines()[location["line"] - 1] != item["source_text"]:
            raise ValueError(f"native definition changed: {ident}")
        trace = item["trace_locator"]
        if not (LOS / trace["path"]).read_text().splitlines()[trace["line"] - 1].startswith(f"| {ident} |"):
            raise ValueError(f"native trace changed: {ident}")
        for evidence in item["domain_evidence"]:
            with (LOS / evidence["path"]).open(newline="") as stream:
                native_rows = list(csv.DictReader(stream))
            native = native_rows[evidence["line"] - 2]
            if native["regime_id"] != evidence["native_regime_id"] or ident not in (native["rules"] + " " + native["deadlines"]).split():
                raise ValueError(f"native grouping does not list {ident}")
    with issue_path.open(newline="") as stream:
        issues = list(csv.DictReader(stream))
    issue_by_domain = {}
    for issue in issues:
        if issue["repository"] == "compliance_poc":
            issue_by_domain.setdefault(issue["seed_id"].split("-")[0].lower(), []).append(issue["pinned_issue"])
    test_refs = {r["id"]: [] for r in inventory["compliance"]}
    pattern = re.compile(r"\b(?:" + "|".join(re.escape(k) for k in sorted(test_refs, key=len, reverse=True)) + r")\b")
    for path in sorted((COMPLIANCE / "tests").rglob("*.py")):
        content = path.read_text(encoding="utf-8")
        for requirement in set(pattern.findall(content)):
            test_refs[requirement].append(str(path.relative_to(COMPLIANCE)))
    domains = {}
    for row in inventory["compliance"]:
        key = row["domain"]
        if key not in domains:
            path = COMPLIANCE / "specs/regimes" / f"{key}.md"
            domains[key] = path.read_text(encoding="utf-8").splitlines()
    rows = []
    for row in inventory["compliance"]:
        key, requirement = row["domain"], row["id"]
        lines = domains[key]
        heading = f"### {requirement}"
        positions = [i for i, line in enumerate(lines) if line.strip() == heading]
        if len(positions) != 1:
            raise ValueError(f"expected one heading: {key} {requirement}")
        start = positions[0]
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("### ")), len(lines))
        section = lines[start:end]
        authority_ids = [m.group(1) for line in section if (m := re.match(r"\s*- source:\s*[\"']?([^\s\"']+)", line))]
        missing = set(authority_ids) - sources
        if missing:
            raise ValueError(f"unknown archive sources for {requirement}: {sorted(missing)}")
        refs = [x.strip() for x in row["los_references"].split(",") if x.strip()]
        if set(refs) - los.keys():
            raise ValueError(f"unknown LOS references for {requirement}: {refs}")
        prose = [line for line in section[1:] if line and not line.startswith(("- ", "```"))]
        rows.append({
            "repository": "compliance", "id": requirement, "domain": key, "domain_assignment": "native_pack",
            "kind": "policy_auditor" if key == "auditor" else "requirement",
            "state": "policy_only" if key == "auditor" else "unresolved",
            "owner": "auditor maintainer" if key == "auditor" else f"{key} domain lead",
            "reason": "Policy audit is separate from regulatory duties." if key == "auditor" else "The pinned trace reference does not establish a comparable duty.",
            "spec": {"path": f"specs/regimes/{key}.md", "line": start + 1},
            "fact_locator": {"path": f"specs/regimes/{key}.md", "line": start + 1},
            "timing_locator": {"path": f"specs/regimes/{key}.md", "line": start + 1},
            "basis_locator": {"path": f"specs/regimes/{key}.md", "line": start + 1},
            "authority_locator": {"path": f"specs/regimes/{key}.md", "line": start + 1},
            "fact_and_timing_text": prose[:2], "basis": row["basis"], "mark": row["mark"],
            "authority_source_ids": authority_ids, "citations": row["citations"],
            "test_paths": test_refs[requirement], "tested_outcomes": row["tested_outcomes"],
            "issues_at_domain_level": issue_by_domain.get(key, []),
            "links": [{"id": ref, "relationship": "pinned_trace_reference", "equivalence": "unproved", "los_code_or_data": los[ref]["code_or_data"], "los_tests": los[ref]["tests"]} for ref in refs],
        })
    for row in inventory["los"]:
        ident = row["id"]
        links = [{"id": peer["id"], "relationship": "pinned_trace_reference", "equivalence": "unproved"} for peer in rows if peer["repository"] == "compliance" and any(link["id"] == ident for link in peer["links"])]
        peer_domains = {peer["domain"] for peer in rows if peer["repository"] == "compliance" and any(link["id"] == ident for link in peer["links"])}
        duty_facets = [facet for facet in facets if ident in facet["ids"]]
        disposition = dispositions.get(ident)
        if disposition and disposition["type"] != "workflow_gate":
            peer_domains.update(disposition["domains"])
        if duty_facets:
            peer_domains.update(facet["domain"] for facet in duty_facets)
        domain = next(iter(peer_domains)) if len(peer_domains) == 1 else None
        is_deferred = ident in deferred
        facet_owners = {facet["owner"] for facet in duty_facets}
        acceptance_line = next((i for i, line in enumerate(los_spec, 1) if line.startswith(f"| {ident} |")), None) if ident.startswith("AT-") else None
        if ident.startswith("AT-") and acceptance_line is None:
            raise ValueError(f"acceptance case not found in native specification: {ident}")
        rows.append({
            "repository": "los", "id": ident, "domain": domain, "domain_assignment": "duty_facets" if duty_facets else ("native_group_membership" if disposition and disposition["domains"] else ("trace_reference_only" if domain else "unassigned")), "kind": "acceptance_test" if acceptance_line else "native_trace_row",
            "duty_facets": duty_facets,
            "source_disposition": disposition,
            "nonduty_locator": {"path": "docs/spec/regulation-driven-loan-origination-requirements.md", "line": acceptance_line} if acceptance_line else None,
            "state": "unsupported" if is_deferred else "unresolved",
            "owner": "LOS test lead" if acceptance_line else ("LOS implementation lead" if is_deferred else (disposition["owner"] if disposition else (next(iter(facet_owners)) if len(facet_owners) == 1 else "LOS crosswalk lead"))),
            "reason": "Native specification identifies this as an acceptance case, not a separate legal duty." if acceptance_line else (deferred[ident] if is_deferred else (disposition["reason"] if disposition else ("The native duty facets preserve scope; each comparison needs separate proof." if duty_facets else "Duty, infrastructure role and peer scope require individual assessment."))),
            "spec": {"path": "docs/traceability.md", "id": ident},
            "fact_locator": {"path": "docs/traceability.md", "id": ident},
            "timing_locator": {"path": "docs/traceability.md", "id": ident},
            "basis_locator": {"path": "docs/traceability.md", "id": ident},
            "authority_locator": {"path": "docs/traceability.md", "id": ident},
            "fact_and_timing_text": [row["title"]], "basis": "unresolved", "mark": "unresolved",
            "authority_source_ids": [], "citations": "unresolved", "test_paths": [x.strip() for x in row["tests"].split(",") if x.strip() and x.strip() != "-"],
            "code_or_data": [x.strip() for x in row["code_or_data"].split(",") if x.strip() and x.strip() != "-"],
            "issues_at_domain_level": [], "links": links,
        })
    out = {"version": 1, "status": "incomplete", "rows": rows}
    (ROOT / "catalog/mapping.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with (LOS / "data/reference/regulatory_reports.csv").open(newline="") as stream:
        reports = list(csv.DictReader(stream))
    (ROOT / "catalog/legacy-reports.json").write_text(json.dumps(reports, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
