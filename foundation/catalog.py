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
    Domain("esign", "E-SIGN", "Electronic Signatures in Global and National Commerce Act", "https://uscode.house.gov/view.xhtml?req=granuleid:USC-prelim-title15-section7001&num=0&edition=prelim"),
    Domain("respa", "RESPA", "Real Estate Settlement Procedures Act", "https://www.ecfr.gov/current/title-12/part-1024", ("respa",)),
    Domain("fzd", "FZD", "Flood Zone Determination and Flood Insurance", "https://www.ecfr.gov/current/title-12/part-614/subpart-S", ("flood",)),
    Domain("mla", "MLA", "Military Lending Act", "https://www.ecfr.gov/current/title-32/part-232", ("mla",)),
)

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


def open_mapping_gaps(root: Path) -> tuple[dict, ...]:
    """List each native row that still needs a duty-level assessment."""
    inventory = native_inventory(root)
    return tuple(
        {
            "repository": repository,
            "id": row["id"],
            "state": "unresolved",
            "owner": "crosswalk maintainer",
            "reason": "Duty-level scope, facts and timing have not been compared.",
            "peers": [],
        }
        for repository in ("compliance", "los")
        for row in inventory[repository]
    )
