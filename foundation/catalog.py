"""Ordered navigation keys for the RDD review directory.

This is a navigation index, not a duty crosswalk or an evaluation engine.
Legacy IDs identify LOS groupings; they do not imply equal obligations.
"""

from dataclasses import dataclass
import json
from pathlib import Path


@dataclass(frozen=True)
class Domain:
    key: str
    heading: str
    name: str
    authority_url: str
    legacy_ids: tuple[str, ...] = ()


DOMAINS = (
    Domain("elig", "ELIG", "Borrower Eligibility and Scope of Financing", "https://www.ecfr.gov/current/title-12/part-613", ("fca_eligibility",)),
    Domain("terr", "TERR", "Chartered Territory", "https://www.ecfr.gov/current/title-12/section-614.4070", ("territory",)),
    Domain("llim", "LLIM", "Lending and Leasing Limit", "https://www.ecfr.gov/current/title-12/section-614.4353", ("lending_limit",)),
    Domain("brr", "BRR", "Borrower Rights and Effective Interest Rate Disclosures", "https://www.ecfr.gov/current/title-12/part-617", ("fca_borrower_rights",)),
    Domain("cev", "CEV", "Collateral Evaluation", "https://www.ecfr.gov/current/title-12/section-614.4260", ("collateral_evaluation",)),
    Domain("ybs", "YBS", "Young, Beginning, and Small Farmers and Ranchers", "https://www.ecfr.gov/current/title-12/section-614.4165", ("ybs",)),
    Domain("hvcre", "HVCRE", "High Volatility Commercial Real Estate", "https://www.ecfr.gov/current/title-12/section-628.2", ("hvcre",)),
    Domain("trid", "TRID", "Truth in Lending Act - Real Estate Settlement Procedures Act Integrated Disclosure", "https://www.ecfr.gov/current/title-12/section-1026.19", ("reg_z_trid",)),
    Domain("atr", "ATR/QM", "Ability to Repay and Qualified Mortgages", "https://www.ecfr.gov/current/title-12/section-1026.43", ("reg_z_trid",)),
    Domain("hpml", "HPML", "Higher-Priced Mortgage Loans", "https://www.ecfr.gov/current/title-12/section-1026.35", ("hpml",)),
    Domain("ecoa", "ECOA", "Equal Credit Opportunity Act", "https://www.ecfr.gov/current/title-12/part-1002", ("ecoa",)),
    Domain("vmi", "VMI", "Voluntary Monitoring Information", "https://www.ecfr.gov/current/title-12/section-1002.13", ("ecoa",)),
    Domain("hmda", "HMDA", "Home Mortgage Disclosure Act", "https://www.ecfr.gov/current/title-12/part-1003", ("hmda",)),
    Domain("fcra", "FCRA", "Fair Credit Reporting Act", "https://www.ecfr.gov/current/title-12/part-1022/subpart-H", ("fcra",)),
    Domain("esign", "E-SIGN", "Electronic Signatures in Global and National Commerce Act", "https://www.govinfo.gov/content/pkg/USCODE-2024-title15/html/USCODE-2024-title15-chap96-subchapI-sec7001.htm"),
    Domain("respa", "RESPA", "Real Estate Settlement Procedures Act", "https://www.ecfr.gov/current/title-12/part-1024", ("respa",)),
    Domain("fzd", "FZD", "Flood Zone Determination and Flood Insurance", "https://www.ecfr.gov/current/title-12/part-614/subpart-S", ("flood",)),
    Domain("mla", "MLA", "Military Lending Act", "https://www.ecfr.gov/current/title-32/part-232", ("mla",)),
)

_GOVINFO_12 = "https://www.govinfo.gov/content/pkg/CFR-2025-title12-vol7/xhtml/CFR-2025-title12-vol7-part"
_CFPB = "https://www.consumerfinance.gov/rules-policy/regulations/"
FALLBACK_AUTHORITIES = {
    "elig": ("2025 CFR edition, part 613", _GOVINFO_12 + "613.html"),
    "terr": ("2025 CFR edition, part 614", _GOVINFO_12 + "614.html"),
    "llim": ("2025 CFR edition, part 614", _GOVINFO_12 + "614.html"),
    "brr": ("2025 CFR edition, part 617", _GOVINFO_12 + "617.html"),
    "cev": ("2025 CFR edition, part 614", _GOVINFO_12 + "614.html"),
    "ybs": ("2025 CFR edition, part 614", _GOVINFO_12 + "614.html"),
    "hvcre": ("2025 CFR edition, part 628", _GOVINFO_12 + "628.html"),
    "trid": ("CFPB Regulation Z, section 1026.19", _CFPB + "1026/19/"),
    "atr": ("CFPB Regulation Z, section 1026.43", _CFPB + "1026/43/"),
    "hpml": ("CFPB Regulation Z, section 1026.35", _CFPB + "1026/35/"),
    "ecoa": ("CFPB Regulation B", _CFPB + "1002/"),
    "vmi": ("CFPB Regulation B, section 1002.13", _CFPB + "1002/13/"),
    "hmda": ("CFPB Regulation C", _CFPB + "1003/"),
    "fcra": ("CFPB Regulation V, section 1022.70", _CFPB + "1022/70/"),
    "esign": ("2024 U.S. Code, section 7001", "https://www.govinfo.gov/content/pkg/USCODE-2024-title15/html/USCODE-2024-title15-chap96-subchapI-sec7001.htm"),
    "respa": ("CFPB Regulation X", _CFPB + "1024/"),
    "fzd": ("2025 CFR edition, part 614", _GOVINFO_12 + "614.html"),
    "mla": ("2025 CFR edition, part 232", "https://www.govinfo.gov/content/pkg/CFR-2025-title32-vol2/xhtml/CFR-2025-title32-vol2-part232.html"),
}

SUPPLEMENTAL_AUTHORITIES = {
    "ecoa": (("Regulation B valuation copies, section 1002.14", _CFPB + "1002/14/"),),
    "fcra": (("2024 U.S. Code, FCRA section 615", "https://www.govinfo.gov/content/pkg/USCODE-2024-title15/html/USCODE-2024-title15-chap41-subchapIII-sec1681m.htm"),),
    "ybs": (("Farm Credit Administration YBS guidance", "https://www.fca.gov/bank-oversight/guidance-faqs/young-beginning-and-small-farmers-and-ranchers"),),
}

AUDITOR = {
    "key": "auditor",
    "name": "Cross-Regime Audit",
    "kind": "institution_policy",
    "policy_url": "https://github.com/dullroar/compliance_poc/blob/2878a0cb6e3abfe352712c4ed22a962b335e15ef/compliance_mcp/auditor/pack/audit-policy.yaml",
}


def domains_for_legacy_id(legacy_id: str) -> tuple[Domain, ...]:
    """Return all domains in display order for an exact historical ID."""
    return tuple(domain for domain in DOMAINS if legacy_id in domain.legacy_ids)


def archived_pack_sources(key: str, root: Path) -> tuple[dict, ...]:
    """Return the archive records for one exact pack, not duty citations.

    The caller supplies the foundation root. Unknown pack keys are errors.
    Archive records retain the original source IDs, hashes and dates.
    """
    if key not in {domain.key for domain in DOMAINS} | {AUDITOR["key"]}:
        raise KeyError(key)
    index = json.loads((root / "authorities" / "index.json").read_text())
    manifest = f"compliance_mcp/{key}/pack/manifest.yaml"
    return tuple(row for row in index["records"] if row["manifest"] == manifest)


def native_inventory(root: Path) -> dict:
    """Load the frozen source matrices without treating references as matches."""
    return json.loads((root / "catalog" / "native-trace.json").read_text())


def load_mapping(root: Path) -> dict:
    """Load and validate the versioned native mapping."""
    data = json.loads((root / "catalog" / "mapping.json").read_text())
    validate_mapping(data, root)
    return data


def validate_mapping(data: dict, root: Path) -> None:
    """Reject omitted rows, ungrounded links and invented policy authority."""
    if data.get("version") != 1 or data.get("status") != "incomplete":
        raise ValueError("unsupported mapping version or status")
    inventory = native_inventory(root)
    expected = {(repo, row["id"]): row for repo in ("compliance", "los") for row in inventory[repo]}
    rows = data.get("rows", [])
    actual = {(row.get("repository"), row.get("id")): row for row in rows}
    if len(actual) != len(rows) or actual.keys() != expected.keys():
        raise ValueError("native rows are missing, duplicated or unknown")
    records = json.loads((root / "authorities" / "index.json").read_text())["records"]
    source_ids = {r["source"]["id"] for r in records if "id" in r.get("source", {})}
    pack_sources = {}
    for record in records:
        if "id" in record.get("source", {}):
            pack_sources.setdefault(record["manifest"], set()).add(record["source"]["id"])
    deferred = {item["id"].zfill(3): item["reason"] for item in json.loads((root / "catalog" / "los-deferred.json").read_text())["rows"]}
    facets = json.loads((root / "catalog" / "los-duty-facets.json").read_text())
    disposition_data = json.loads((root / "catalog" / "los-source-dispositions.json").read_text())
    if disposition_data.get("los_revision") != inventory["los_revision"]:
        raise ValueError("invalid disposition revision")
    dispositions = {item["id"]: item for item in disposition_data["rows"]}
    if len(dispositions) != len(disposition_data["rows"]):
        raise ValueError("duplicate source disposition")
    disposition_types = {"foundational_fact", "business_action_or_evidence", "domain_data_or_evidence", "classification_or_control", "accounting_or_control_input", "deadline", "notice", "applicability_rule", "workflow_gate", "internal_control", "fact_lineage_control", "calendar_rule", "workflow_rule", "deadline_operating_rule", "credit_decision_control", "notice_operating_rule", "retention_operating_rule", "indeterminate_handling"}
    for ident, item in dispositions.items():
        if ("los", ident) not in expected or item.get("type") not in disposition_types or item.get("peer_state") != "unresolved":
            raise ValueError(f"invalid source disposition: {ident}")
        if not all(item.get(field) for field in ("source_locator", "source_text", "trace_locator", "reason", "owner", "peer_reason")):
            raise ValueError(f"incomplete source disposition: {ident}")
        if set(item.get("domains", [])) - {domain.key for domain in DOMAINS}:
            raise ValueError(f"unknown disposition domain: {ident}")
        if item.get("domains") and not item.get("domain_evidence"):
            raise ValueError(f"unproven grouping: {ident}")
        native = expected[("los", ident)]
        for key, field in (("code_or_data", "code_or_data"), ("test_paths", "tests")):
            paths = [x.strip() for x in native[field].split(",") if x.strip() and x.strip() != "-"]
            if item[key] != paths:
                raise ValueError(f"native trace paths changed: {ident}")
    source_ids.update(json.loads((root / "authorities" / "index.json").read_text())["aliases"])
    domain_keys = {domain.key for domain in DOMAINS}
    for facet in facets:
        if facet.get("domain") not in domain_keys or facet.get("relationship") not in {"unresolved", "related_unproved", "one_sided"}:
            raise ValueError("invalid duty facet")
        if not all(facet.get(field) for field in ("ids", "scope", "facts", "fact_locator", "clock", "clock_locator", "authority_ids", "comparison_locator", "reason", "test", "owner")):
            raise ValueError("incomplete duty facet")
        if set(facet["authority_ids"]) - source_ids or any(("los", ident) not in expected for ident in facet["ids"]):
            raise ValueError("unknown duty source or LOS ID")
        if facet["comparison"] is not None and ("compliance", facet["comparison"]) not in expected:
            raise ValueError("unknown duty comparison")
    for key, row in actual.items():
        repo, ident = key
        if row.get("state") not in {"unresolved", "unsupported", "policy_only"} or not row.get("reason") or not row.get("owner"):
            raise ValueError(f"invalid state, reason or owner: {key}")
        for locator in ("spec", "fact_locator", "timing_locator", "basis_locator", "authority_locator"):
            if not row.get(locator, {}).get("path"):
                raise ValueError(f"missing {locator}: {key}")
        if set(row.get("authority_source_ids", [])) - source_ids:
            raise ValueError(f"unknown authority source: {key}")
        if repo == "compliance":
            native = expected[key]
            if row.get("domain") != native["domain"] or row.get("basis") != native["basis"] or row.get("mark") != native["mark"] or row.get("citations") != native["citations"]:
                raise ValueError(f"native basis or domain changed: {key}")
            if row.get("domain_assignment") != "native_pack":
                raise ValueError(f"invalid native domain assignment: {key}")
            manifest = f"compliance_mcp/{row['domain']}/pack/manifest.yaml"
            if not row["authority_source_ids"] or set(row["authority_source_ids"]) - pack_sources.get(manifest, set()):
                raise ValueError(f"authority source is outside the native pack: {key}")
            if any(row[locator]["path"] != f"specs/regimes/{row['domain']}.md" or not isinstance(row[locator].get("line"), int) or row[locator]["line"] < 1 for locator in ("spec", "fact_locator", "timing_locator", "basis_locator", "authority_locator")):
                raise ValueError(f"invalid specification locator: {key}")
            if row["domain"] == "auditor" and (row["kind"] != "policy_auditor" or row["state"] != "policy_only" or row["basis"] != "institution_policy"):
                raise ValueError("auditor is institution policy only")
            allowed = {x.strip() for x in native["los_references"].split(",") if x.strip()}
            if {link.get("id") for link in row["links"]} != allowed or len(row["links"]) != len(allowed):
                raise ValueError(f"missing or invented trace link: {key}")
            target = "los"
        else:
            if row["kind"] == "acceptance_test":
                if not ident.startswith("AT-") or row.get("nonduty_locator", {}).get("path") != "docs/spec/regulation-driven-loan-origination-requirements.md" or not isinstance(row["nonduty_locator"].get("line"), int):
                    raise ValueError(f"invalid acceptance case disposition: {key}")
            elif row["kind"] != "native_trace_row" or row.get("nonduty_locator") is not None:
                raise ValueError(f"unproved nonduty disposition: {key}")
            if ident in deferred:
                if row["state"] != "unsupported" or row["reason"] != deferred[ident]:
                    raise ValueError(f"deferred reason changed: {key}")
            elif row["state"] != "unresolved":
                raise ValueError(f"unproved LOS disposition: {key}")
            if any(row[locator] != {"path": "docs/traceability.md", "id": ident} for locator in ("spec", "fact_locator", "timing_locator", "basis_locator", "authority_locator")):
                raise ValueError(f"invalid LOS trace locator: {key}")
            allowed = {r["id"] for r in inventory["compliance"] if ident in [x.strip() for x in r["los_references"].split(",") if x.strip()]}
            peer_domains = {r["domain"] for r in inventory["compliance"] if r["id"] in allowed}
            duty_facets = [facet for facet in facets if ident in facet["ids"]]
            disposition = dispositions.get(ident)
            if row.get("source_disposition") != disposition:
                raise ValueError(f"source disposition changed: {key}")
            if disposition and (row["owner"] != disposition["owner"] or row["reason"] != disposition["reason"]):
                raise ValueError(f"source disposition owner or reason changed: {key}")
            if disposition and disposition["type"] != "workflow_gate":
                peer_domains.update(disposition["domains"])
            peer_domains.update(facet["domain"] for facet in duty_facets)
            domain = next(iter(peer_domains)) if len(peer_domains) == 1 else None
            assignment = "duty_facets" if duty_facets else ("native_group_membership" if disposition and disposition["domains"] else ("trace_reference_only" if domain else "unassigned"))
            if row.get("duty_facets") != duty_facets or row.get("domain") != domain or row.get("domain_assignment") != assignment:
                raise ValueError(f"unproved LOS domain assignment: {key}")
            if {link.get("id") for link in row["links"]} != allowed or len(row["links"]) != len(allowed):
                raise ValueError(f"missing or invented reverse trace link: {key}")
            target = "compliance"
        for link in row["links"]:
            if (target, link.get("id")) not in expected or link.get("relationship") != "pinned_trace_reference" or link.get("equivalence") != "unproved":
                raise ValueError(f"invalid or unproved link: {key}")
            if repo == "compliance":
                target_row = expected[("los", link["id"])]
                if link.get("los_code_or_data") != target_row["code_or_data"] or link.get("los_tests") != target_row["tests"]:
                    raise ValueError(f"trace evidence changed: {key}")


def open_mapping_gaps(root: Path) -> tuple[dict, ...]:
    """List each native row that still needs a duty-level assessment."""
    return tuple(
        {
            "repository": row["repository"],
            "id": row["id"],
            "state": row["state"],
            "owner": row["owner"],
            "reason": row["reason"],
            "peers": row["links"],
        }
        for row in load_mapping(root)["rows"]
    )


def assessed_gaps(root: Path) -> tuple[dict, ...]:
    """Return specifically assessed gaps, separate from unresolved rows."""
    return tuple(json.loads((root / "catalog" / "assessed-gaps.json").read_text()))
