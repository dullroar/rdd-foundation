"""Reconcile the frozen seed and enumerate source sites at the two pins."""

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


# Reviewed at the two planning pins. Symbols are checked against source below.
READER_RESEARCH = {'decision_readers': {'D01': {'los': [{'path': 'src/los/services/decision.py',
                                       'symbol': 'send_notice_of_action'},
                                      {'path': 'src/los/services/review.py',
                                       'symbol': 'committee_decision'}],
                              'compliance': [{'path': 'compliance_mcp/brr/rules.py',
                                              'symbol': '_decision_notice'},
                                             {'path': 'compliance_mcp/ecoa/rules.py',
                                              'symbol': '_timing'}],
                              'gaps': ['The paired same-day dispatch target is a new policy '
                                       'requirement; these readers do not by themselves prove '
                                       'it.']},
                      'D02': {'los': [{'path': 'src/los/services/disclosures.py',
                                       'symbol': 'send_rate_review_notice'},
                                      {'path': 'src/los/rules/fca_rights_scope.py',
                                       'symbol': 'decision_scope'}],
                              'compliance': [{'path': 'compliance_mcp/brr/rules.py',
                                              'symbol': '_rate_review_notice'}],
                              'gaps': ['The broader courtesy to TILA borrowers must be tracked '
                                       'separately from applicable formal disclosure.']},
                      'D03': {'los': [{'path': 'src/los/workflow/decision.py',
                                       'symbol': 'record_decision'},
                                      {'path': 'src/los/workflow/states.py',
                                       'symbol': 'state_for_decision'},
                                      {'path': 'src/los/services/decision.py',
                                       'symbol': 'send_notice_of_action'}],
                              'compliance': [{'path': 'compliance_mcp/ecoa/rules.py',
                                              'symbol': 'evaluate_ecoa'},
                                             {'path': 'compliance_mcp/brr/rules.py',
                                              'symbol': '_adverse_decision'}],
                              'gaps': ['The combined notice and separate counteroffer clock '
                                       'require evidence in both consumers.']},
                      'D04': {'los': [{'path': 'src/los/notices/send.py',
                                       'symbol': 'record_electronic_evidence'},
                                      {'path': 'src/los/notices/send.py',
                                       'symbol': '_delivery_evidence'},
                                      {'path': 'src/los/notices/send.py', 'symbol': 'send_notice'}],
                              'compliance': [{'path': 'compliance_mcp/esign/rules.py',
                                              'symbol': '_consent_not_withdrawn'},
                                             {'path': 'compliance_mcp/esign/rules.py',
                                              'symbol': '_withdrawal_right'}],
                              'gaps': ['A queued-send cancellation workflow is not established by '
                                       'these readers.']},
                      'D05': {'los': [{'path': 'src/los/rules/ar12_territory.py',
                                       'symbol': 'territory'},
                                      {'path': 'src/los/workflow/gates/g05_g07.py',
                                       'symbol': '_territory_notices_proved'}],
                              'compliance': [{'path': 'compliance_mcp/terr/rules.py',
                                              'symbol': '_approval'},
                                             {'path': 'compliance_mcp/terr/rules.py',
                                              'symbol': 'evaluate_terr'}],
                              'gaps': ['The dated peer-search and independent no-peer sign-off '
                                       'requirements need explicit evidence.']},
                      'D06': {'los': [{'path': 'src/los/rules/ar14_ybs.py',
                                       'symbol': '_dated_flags'},
                                      {'path': 'src/los/rules/ar14_ybs.py',
                                       'symbol': '_transaction_date'}],
                              'compliance': [{'path': 'compliance_mcp/ybs/rules.py',
                                              'symbol': '_person_categories'},
                                             {'path': 'compliance_mcp/ybs/rules.py',
                                              'symbol': '_obligor_categories'}],
                              'gaps': ['The existing LOS income sum does not deduct duplicate '
                                       'receipts without a common source ID; normal-year and '
                                       'source reconciliation need additional evidence.']},
                      'D07': {'los': [{'path': 'src/los/rules/ar14_ybs.py',
                                       'symbol': '_individuals_to_test'},
                                      {'path': 'src/los/rules/ar14_ybs.py',
                                       'symbol': '_influential_owners'}],
                              'compliance': [{'path': 'compliance_mcp/ybs/rules.py',
                                              'symbol': '_entity_categories'}],
                              'gaps': ['The new numerical ownership and aggregate control screen '
                                       'is not established by the existing LOS material-influence '
                                       'flag.']},
                      'D08': {'los': [{'path': 'src/los/services/valuation.py',
                                       'symbol': 'complete_valuation'},
                                      {'path': 'src/los/services/valuation.py',
                                       'symbol': '_check_independent'},
                                      {'path': 'src/los/rules/ar13_collateral_evaluation_type.py',
                                       'symbol': 'collateral_evaluation_type'}],
                              'compliance': [{'path': 'compliance_mcp/cev/rules.py',
                                              'symbol': 'evaluate_cev'},
                                             {'path': 'compliance_mcp/cev/rules.py',
                                              'symbol': '_evaluation'}],
                              'gaps': ['LOS issue a16-valuation-revision-authoring identifies '
                                       'successor revision authoring as outstanding; review '
                                       'reopening and materiality need implementation and proof.']},
                      'D09': {'los': [{'path': 'src/los/rules/ar05_hpml.py',
                                       'symbol': '_escrow_exemption'}],
                              'compliance': [{'path': 'compliance_mcp/hpml/rules.py',
                                              'symbol': '_escrow'}],
                              'gaps': ['The LOS baseline reads hpml_small_creditor_escrow_exempt '
                                       'directly; the dated independent support required by D09 is '
                                       'not established by that parameter.']},
                      'D10': {'los': [{'path': 'src/los/rules/ar05_hpml.py',
                                       'symbol': '_threshold'},
                                      {'path': 'src/los/services/pricing.py',
                                       'symbol': '_derive_apor'}],
                              'compliance': [{'path': 'compliance_mcp/hpml/rules.py',
                                              'symbol': '_limit'},
                                             {'path': 'compliance_mcp/hpml/rules.py',
                                              'symbol': '_apor'},
                                             {'path': 'compliance_mcp/hpml/rules.py',
                                              'symbol': 'evaluate_hpml'}],
                              'gaps': ['LOS uses the national one-unit baseline and does not model '
                                       'an applicable higher area or property limit at this pin.']},
                      'D11': {'los': [{'path': 'src/los/services/disclosures.py',
                                       'symbol': 'send_flood_notice'},
                                      {'path': 'src/los/deadlines/conditions.py',
                                       'symbol': 'flood_notice_due_date'}],
                              'compliance': [{'path': 'compliance_mcp/fzd/rules.py',
                                              'symbol': '_notice'}],
                              'gaps': ['The same-day outside-servicer target and comparison with '
                                       'similar notices need separate evidence.']},
                      'D12': {'los': [{'path': 'src/los/rules/ar16_flood.py', 'symbol': 'flood'},
                                      {'path': 'src/los/workflow/gates/g05_g07.py',
                                       'symbol': '_flood_coverage_blockers'}],
                              'compliance': [{'path': 'compliance_mcp/fzd/rules.py',
                                              'symbol': '_determination'},
                                             {'path': 'compliance_mcp/fzd/rules.py',
                                              'symbol': 'evaluate_fzd'}],
                              'gaps': ['Fresh determination, building and contents allocations, '
                                       'and disputed policy review each need proof at '
                                       'origination.']},
                      'D13': {'los': [{'path': 'src/los/rules/ar08_hmda.py', 'symbol': 'hmda'},
                                      {'path': 'src/los/reports/hmda.py',
                                       'symbol': 'build_quarter'},
                                      {'path': 'src/los/reports/hmda.py', 'symbol': 'lar_file'}],
                              'compliance': [{'path': 'compliance_mcp/hmda/rules.py',
                                              'symbol': '_coverage'},
                                             {'path': 'compliance_mcp/hmda/rules.py',
                                              'symbol': '_reporting'}],
                              'gaps': ['LOS issue a16-hmda-reporting-year-event-production '
                                       'identifies the institution-year event workflow as '
                                       'outstanding.']},
                      'D14': {'los': [{'path': 'src/los/reports/hmda_originator.py',
                                       'symbol': 'originator_cell'},
                                      {'path': 'src/los/reports/hmda.py', 'symbol': 'build_row'}],
                              'compliance': [{'path': 'compliance_mcp/hmda/rules.py',
                                              'symbol': '_reporting'}],
                              'gaps': ['LOS issue b03-originator-evidence-correction identifies '
                                       'correction workflow work; Compliance reporting is an '
                                       'evidence review, not that correction workflow.']},
                      'D15': {'los': [{'path': 'src/los/rules/ar10_eligibility_class.py',
                                       'symbol': 'eligibility_class'},
                                      {'path': 'src/los/rules/ar11_scope_of_financing.py',
                                       'symbol': 'scope_of_financing'}],
                              'compliance': [{'path': 'compliance_mcp/elig/rules.py',
                                              'symbol': '_total_agricultural'},
                                             {'path': 'compliance_mcp/elig/rules.py',
                                              'symbol': 'evaluate_elig'}],
                              'gaps': ['The two-denominator internal screen and additional credit '
                                       'controls must be implemented as the dated lender choice.']},
                      'D16': {'los': [{'path': 'src/los/rules/ar15_lending_limit.py',
                                       'symbol': 'lending_limit'},
                                      {'path': 'src/los/workflow/decision.py',
                                       'symbol': '_exposure'}],
                              'compliance': [{'path': 'compliance_mcp/llim/rules.py',
                                              'symbol': '_totals'},
                                             {'path': 'compliance_mcp/llim/rules.py',
                                              'symbol': '_limit'}],
                              'gaps': ['A dated independent portfolio and finance reconciliation '
                                       'is additional evidence; it cannot be inferred from an '
                                       'empty search.']},
                      'D17': {'los': [{'path': 'src/los/rules/ar22_ability_to_repay.py',
                                       'symbol': 'ability_to_repay'},
                                      {'path': 'src/los/workflow/gates/atr.py',
                                       'symbol': 'blockers'}],
                              'compliance': [{'path': 'compliance_mcp/atr/rules.py',
                                              'symbol': 'evaluate_atr'},
                                             {'path': 'compliance_mcp/atr/rules.py',
                                              'symbol': '_repayment'}],
                              'gaps': ['A signed ability finding and full tradeline reconciliation '
                                       'need explicit evidence and review.']},
                      'D18': {'los': [{'path': 'src/los/services/disclosures.py',
                                       'symbol': 'score_notice_context'},
                                      {'path': 'src/los/services/disclosures.py',
                                       'symbol': 'send_credit_score_disclosure'},
                                      {'path': 'src/los/services/disclosures.py',
                                       'symbol': 'send_risk_based_pricing_notice'}],
                              'compliance': [{'path': 'compliance_mcp/fcra/rules.py',
                                              'symbol': '_coverage_risk'},
                                             {'path': 'compliance_mcp/fcra/rules.py',
                                              'symbol': 'evaluate_fcra'}],
                              'gaps': ['Qualification and actual delivery must be established per '
                                       'consumer.']},
                      'D19': {'los': [{'path': 'src/los/calendars.py', 'symbol': 'is_business_day'},
                                      {'path': 'src/los/calendars.py', 'symbol': 'add_days'}],
                              'compliance': [{'path': 'compliance_mcp/hpml/rules.py',
                                              'symbol': '_open_day_test'},
                                             {'path': 'compliance_mcp/hpml/rules.py',
                                              'symbol': '_business_days_between'}],
                              'gaps': ['Calendar kinds and event-specific reset rules remain '
                                       'separate; the HPML functions are one relevant consumer, '
                                       'not all clocks.']},
                      'D20': {'los': [{'path': 'src/los/reports/regimes.py',
                                       'symbol': '_decisions'},
                                      {'path': 'src/los/reports/compliance_file.py',
                                       'symbol': '_decisions'}],
                              'compliance': [{'path': 'compliance_mcp/auditor/rules.py',
                                              'symbol': '_compare_fields'},
                                             {'path': 'compliance_mcp/auditor/rules.py',
                                              'symbol': 'evaluate_auditor'}],
                              'gaps': ['The paired cross-application exchange and comparison by '
                                       'request, subject, semantic measure, evidence version and '
                                       'event are not present at these pins.']},
                      'D21': {'los': [{'path': 'src/los/retention.py', 'symbol': 'load_rules'},
                                      {'path': 'src/los/retention.py', 'symbol': 'disposal_date'}],
                              'compliance': [{'path': 'compliance_mcp/respa/rules.py',
                                              'symbol': '_retention'}],
                              'gaps': ['Compliance RESPA checks a particular record duty, not a '
                                       'shared institution-wide record-class retention schedule.']},
                      'D22': {'los': [{'path': 'src/los/services/pricing.py',
                                       'symbol': 'add_stock_purchase'},
                                      {'path': 'src/los/services/pricing.py',
                                       'symbol': 'assess_current_eir'},
                                      {'path': 'src/los/workflow/gates/g05_g07.py',
                                       'symbol': '_stock_blockers'}],
                              'compliance': [{'path': 'compliance_mcp/brr/rules.py',
                                              'symbol': '_eir_calculation'},
                                             {'path': 'compliance_mcp/brr/rules.py',
                                              'symbol': '_eir_disclosure_rules'}],
                              'gaps': ['The precise shared-cost allocation and cents '
                                       'reconciliation require a mapped evidence contract.']},
                      'D23': {'los': [{'path': 'src/los/services/disclosures.py',
                                       'symbol': 'request_monitoring_information'},
                                      {'path': 'src/los/rules/ar07_reg_b_appraisal_and_monitoring.py',
                                       'symbol': 'reg_b_appraisal_and_monitoring'}],
                              'compliance': [{'path': 'compliance_mcp/vmi/rules.py',
                                              'symbol': '_item_rules'},
                                             {'path': 'compliance_mcp/vmi/rules.py',
                                              'symbol': '_marital_terms_rule'},
                                             {'path': 'compliance_mcp/vmi/rules.py',
                                              'symbol': 'evaluate_vmi'}],
                              'gaps': ['Written inquiry context and restricted suite narratives '
                                       'require explicit per-applicant evidence and transport '
                                       'controls.']},
                      'D24': {'los': [{'path': 'src/los/rules/ar21_mla_coverage.py',
                                       'symbol': 'mla_coverage'},
                                      {'path': 'src/los/rules/mla_check_timing_draft.py',
                                       'symbol': 'qualifying_status'}],
                              'compliance': [{'path': 'compliance_mcp/mla/rules.py',
                                              'symbol': '_borrower_status'},
                                             {'path': 'compliance_mcp/mla/rules.py',
                                              'symbol': '_safe_harbor'}],
                              'gaps': ['The LOS status path includes draft simulator logic; a '
                                       'valid safe-harbor source cannot be inferred from its '
                                       'indicator.']},
                      'D25': {'los': [{'path': 'src/los/rules/ar19_hvcre.py', 'symbol': 'hvcre'}],
                              'compliance': [{'path': 'compliance_mcp/hvcre/rules.py',
                                              'symbol': '_date_rule'},
                                             {'path': 'compliance_mcp/hvcre/rules.py',
                                              'symbol': 'evaluate_hvcre'}],
                              'gaps': ['The implementation and exclusion dates must remain '
                                       'separate; the cited memorandum is not established as '
                                       'verified by this mapping.']}},
 'traces': {'AR-05': {'los': 'rules/engine.py:run_rules constructs '
                             'RuleContext(DatabaseSource(...), as_of), dispatches registered '
                             'ar05_hpml.py:hpml and stores changed determinations. The rule reads '
                             'AR-03 coverage and AR-02 dwelling, credit form, linked lien, latest '
                             'pricing terms and rate-set date. _threshold reads dated subordinate '
                             'or first-lien spread parameters; the first-lien branch compares '
                             '_loan_amount to conforming_limit.<year>.baseline_1_unit. '
                             '_loan_amount falls back note, commitment, approved, requested. A '
                             'spread below the threshold is not_hpml; at or above is hpml with '
                             'escrow, appraisal and second-appraisal results. Missing required '
                             'facts reach rules/base.py:evaluate as indeterminate; unresolved duty '
                             'facts remain pending. The bridge exemption uses a hardcoded 12 '
                             'months.',
                      'compliance': 'compliance_mcp/hpml/rules.py:evaluate_hpml loads the HPML '
                                    'pack, validates the canonical case, selects the threshold by '
                                    'rate-set date and checks consumer, closed-end and '
                                    'principal-dwelling scope. _apor checks usable APOR and _limit '
                                    'checks the first-lien applicable limit. Missing threshold or '
                                    'unusable APOR/limit gives Unable To Determine; the evaluator '
                                    'retains a recorded duty failure even when classification is '
                                    'unknown. Otherwise it compares APR minus APOR to the selected '
                                    'conforming, jumbo or subordinate threshold, evaluates duties '
                                    'for HPML, finalizes and validates the decision record. At the '
                                    'pin LOS uses a national one-unit baseline; this does not '
                                    'prove the applicable higher area limit.'},
            'AR-14': {'los': 'rules/engine.py:run_rules dispatches registered ar14_ybs.py:ybs with '
                             'a RuleContext and stores changed determinations. _transaction_date '
                             'uses a unique nonfuture loan consummation day in the institution '
                             'zone, else expected closing date, else as_of. The rule reads primary '
                             'note obligors, reporting basis and farmer scope. _dated_flags uses '
                             'parameters effective on that date, selects individuals and material '
                             'influential owners, compares minimum age and experience to dated '
                             'limits and sums primary-obligor income for the strict small limit. '
                             'It returns ybs or not_ybs with flags, income and date; excluded '
                             'scope returns not_applicable. Missing scope or flags, invalid '
                             'chronology and pre-2026 entity policy uncertainty return '
                             'indeterminate. The code does not deduct shared receipts without a '
                             'common source ID.',
                      'compliance': 'compliance_mcp/ybs/rules.py:evaluate_ybs validates subjects '
                                    'and the input schema, loads thresholds and entity policy, and '
                                    'selects the threshold on origination date or evaluation date '
                                    'for reporting when origination is absent. _person_categories, '
                                    '_entity_categories and _obligor_categories assess the named '
                                    'primary obligors; missing origination prevents person '
                                    'classification despite the reporting fallback. Missing '
                                    'threshold yields Unable To Determine; duplicate or unknown '
                                    'subject IDs are validation errors. The final record contains '
                                    'subject and case rule results, selected threshold, '
                                    'classification, status and compliance result and is '
                                    'schema-validated.'}}}

# Each row is a source location, not an asserted setting. Classification is a
# review queue: an unresolved row must be reviewed before migration.
CANDIDATE_FIELDS = ("site_id", "repository", "path", "locator", "kind",
                    "classification", "owner", "unit", "value_sha256")
PINS = {"los": "a6524b643334cd856f5235e09a86f9e7f846d0db",
        "compliance": "2878a0cb6e3abfe352712c4ed22a962b335e15ef"}
ROOTS = {
    "los": ("src/", "data/reference/", "data/seed/", "docs/institution/",
            "docs/spec/", "tests/"),
    "compliance": ("compliance_mcp/", "compliance_common/", "builders/",
                   "orchestrator/", "intake/", "prompts/", "agents/", "tests/",
                   "agent_prompts.py", "agents.yaml", "specs/regimes/"),
}


def _digest(value):
    import json
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                             default=str, separators=(",", ":")).encode()).hexdigest()


def _tracked(root, prefixes):
    import subprocess
    result = subprocess.run(["git", "-C", str(root), "ls-files", "-z"],
                            check=True, stdout=subprocess.PIPE)
    paths = result.stdout.decode("utf-8").split("\0")
    return sorted(p for p in paths if p and any(p.startswith(x) for x in prefixes))


def _unit(name):
    name = name.lower()
    for token, unit in (("percent", "percent"), ("_pct", "percent"),
                        ("dollar", "USD"), ("_amount", "USD"),
                        ("_days", "days"), ("_months", "months"),
                        ("_years", "years")):
        if token in name:
            return unit
    return "unresolved"


def _classification(path, kind):
    if path.startswith("tests/"):
        return "test_expectation_or_fixture"
    if path.startswith("data/seed/"):
        return "seed_setting_or_role_review"
    if path.startswith(("docs/spec/", "specs/regimes/")):
        return "specification_policy_or_authority_review"
    if ".schema." in path or "/db/schema/" in path:
        return "schema_structure_or_constraint_review"
    if path.startswith("data/reference/") or "/pack/" in path:
        return "data_or_policy_review"
    if path.startswith("docs/institution/"):
        return "institution_policy_review"
    if kind == "python_fallback":
        return "fallback_review"
    if kind == "python_comparison":
        return "comparison_review"
    if kind == "python_literal":
        return "algorithm_or_setting_review"
    return "content_or_setting_review"


def _row(repo, path, locator, kind, value, owner="unresolved", name=""):
    identity = f"{repo}:{path}:{locator}:{kind}"
    if owner == "unresolved":
        owner = repo + ":" + path.rsplit("/", 1)[0]
    unit = _unit(name)
    if (value is None or isinstance(value, bool) or
            (isinstance(value, str) and value.lower() in {"true", "false", "yes", "no", "unknown"})):
        unit = "not_applicable"
    return dict(site_id=sha256(identity.encode()).hexdigest(), repository=repo,
                path=path, locator=locator, kind=kind,
                classification=_classification(path, kind), owner=owner,
                unit=unit, value_sha256=_digest(value))


def _python_rows(repo, path, content):
    import ast
    tree = ast.parse(content, filename=path)
    rows = []
    class Visitor(ast.NodeVisitor):
        def __init__(self):
            self.scopes = []
            self.names = []
        def visit_FunctionDef(self, node):
            self.scopes.append(node.name)
            self.generic_visit(node)
            self.scopes.pop()
        visit_AsyncFunctionDef = visit_FunctionDef
        def visit_ClassDef(self, node):
            self.scopes.append(node.name)
            self.generic_visit(node)
            self.scopes.pop()
        def visit_Assign(self, node):
            self.names.append(" ".join(ast.unparse(target) for target in node.targets))
            self.generic_visit(node)
            self.names.pop()
        def visit_AnnAssign(self, node):
            self.names.append(ast.unparse(node.target))
            self.generic_visit(node)
            self.names.pop()
        def visit_Call(self, node):
            if (isinstance(node.func, ast.Attribute) and node.func.attr in {"get", "setdefault"}
                    and len(node.args) >= 2):
                locator = f"L{node.lineno}:C{node.col_offset}:E{node.end_lineno}:{node.end_col_offset}"
                rows.append(_row(repo, path, locator, "python_fallback",
                                 ast.dump(node, include_attributes=False),
                                 ".".join(self.scopes) or "module", " ".join(self.names)))
            self.generic_visit(node)
        def visit_Constant(self, node):
            locator = f"L{node.lineno}:C{node.col_offset}"
            rows.append(_row(repo, path, locator, "python_literal", node.value,
                             ".".join(self.scopes) or "module", " ".join(self.names + self.scopes)))
        def visit_Compare(self, node):
            locator = f"L{node.lineno}:C{node.col_offset}"
            rows.append(_row(repo, path, locator, "python_comparison",
                             ast.dump(node, include_attributes=False),
                             ".".join(self.scopes) or "module", ".".join(self.scopes)))
            self.generic_visit(node)
    Visitor().visit(tree)
    return rows


def _structured_rows(repo, path, value):
    rows = []
    def walk(node, locator, name):
        if isinstance(node, dict):
            if not node:
                rows.append(_row(repo, path, locator, "empty_mapping", {}, name=name))
            for key in sorted(node, key=lambda x: str(x)):
                # A data key can itself contain identifying information.
                part = _digest(str(key))[:16]
                walk(node[key], locator + "/k" + part, str(key))
        elif isinstance(node, list):
            if not node:
                rows.append(_row(repo, path, locator, "empty_sequence", [], name=name))
            for i, child in enumerate(node):
                walk(child, locator + f"/i{i}", name)
        else:
            rows.append(_row(repo, path, locator, "structured_leaf", node, name=name))
    walk(value, "$", "")
    return rows


def _scan(repo, root):
    import json
    rows, files = [], []
    for path in _tracked(root, ROOTS[repo]):
        source = root / path
        if source.is_symlink() or not source.is_file():
            raise ValueError(f"tracked source is missing or a symlink: {repo}:{path}")
        raw = source.read_bytes()
        if path.startswith("tests/"):
            disposition = "test_fixture_or_expectation"
        elif "/sources/" in path:
            disposition = "immutable_source_evidence_or_guide"
        elif path.startswith("data/seed/"):
            if source.name == "settings.csv":
                disposition = "seed_settings"
            elif source.name == "users.csv":
                disposition = "seed_user_identity_and_role_assignments"
            elif path.startswith("data/seed/00-institution/"):
                disposition = "seed_institution_identity_or_party_facts"
            else:
                disposition = "sample_transaction_or_party_facts"
        elif path.startswith(("docs/spec/", "specs/regimes/")):
            disposition = "specification_policy_and_authority_review"
        elif ".schema." in path or "/db/schema/" in path:
            disposition = "schema_structure_and_constraints"
        else:
            disposition = "site_scan"
        files.append({"repository": repo, "path": path,
                      "sha256": sha256(raw).hexdigest(), "bytes": len(raw),
                      "disposition": disposition})
        if disposition in {"test_fixture_or_expectation", "seed_institution_identity_or_party_facts",
                           "sample_transaction_or_party_facts"}:
            continue
        if disposition == "seed_user_identity_and_role_assignments":
            import io
            for number, record in enumerate(csv.DictReader(io.StringIO(raw.decode("utf-8"))), 2):
                if "roles" in record:
                    rows.append(_row(repo, path, f"row:{number}:roles", "seed_role_assignment",
                                     record["roles"], owner="los.db.loader._load_users", name="roles"))
            continue
        if disposition == "immutable_source_evidence_or_guide":
            # Large reference tables keep byte-level identity and column choices.
            if source.suffix.lower() == ".csv":
                import io
                table = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
                header = next(table, [])
                for column, name in enumerate(header, 1):
                    rows.append(_row(repo, path, f"header:{column}",
                                     "source_table_column", name, name=name))
            continue
        suffix = source.suffix.lower()
        if suffix not in {".py", ".csv", ".yaml", ".yml", ".json", ".sql",
                          ".html", ".jinja", ".jinja2", ".j2", ".js", ".ts",
                          ".tsx", ".jsx", ".md", ".txt"}:
            continue  # Exact bytes remain in the file inventory.
        content = raw.decode("utf-8")
        if suffix == ".py":
            rows.extend(_python_rows(repo, path, content))
        elif suffix == ".csv":
            import io
            header = []
            for i, record in enumerate(csv.reader(io.StringIO(content, newline=""))):
                if i == 0:
                    header = record
                for j, cell in enumerate(record):
                    rows.append(_row(repo, path, f"row:{i+1}:column:{j+1}",
                                     "csv_cell", cell, name=header[j] if j < len(header) else ""))
        elif suffix in {".yaml", ".yml", ".json"}:
            parsed = json.loads(content) if suffix == ".json" else yaml.safe_load(content)
            rows.extend(_structured_rows(repo, path, parsed))
        else:
            for i, line in enumerate(content.splitlines(), 1):
                if line.strip():
                    rows.append(_row(repo, path, f"L{i}", "text_line", line))
    return files, rows


def _discover_issues(los, compliance):
    """Enumerate all native open/deferred locators without inventing IDs."""
    found = set()
    for path in sorted((compliance / "specs/regimes/issues").glob("*.md")):
        lines = path.read_text(encoding="utf-8").splitlines()
        for index, line in enumerate(lines):
            if not line.startswith("## "):
                continue
            end = next((n for n in range(index + 1, len(lines))
                        if lines[n].startswith("## ")), len(lines))
            statuses = [m.group(1) for text in lines[index + 1:end]
                        if (m := re.fullmatch(r"Status: (open|deferred)", text))]
            if len(statuses) > 1:
                raise ValueError(f"ambiguous issue status: {path.name}:{index + 1}")
            if statuses:
                found.add(("compliance_poc", path.relative_to(compliance).as_posix(),
                           index + 1, statuses[0]))
    for path in sorted((los / "docs/spec/issues").glob("*.md")):
        lines = path.read_text(encoding="utf-8").splitlines()
        if not lines or lines[0] != "---":
            continue
        end = lines.index("---", 1)
        statuses = [m.group(1) for line in lines[1:end]
                    if (m := re.fullmatch(r"status: (open|deferred)", line))]
        if len(statuses) > 1:
            raise ValueError(f"ambiguous issue status: {path.name}")
        if statuses:
            found.add(("reg-driven-los-poc", path.relative_to(los).as_posix(), 1, statuses[0]))
    return found


def _verify_readers(los, compliance):
    import ast
    cache = {}
    for decision in READER_RESEARCH["decision_readers"].values():
        for repo, root in (("los", los), ("compliance", compliance)):
            for item in decision[repo]:
                key = (repo, item["path"])
                if key not in cache:
                    path = root / item["path"]
                    tree = ast.parse(path.read_text(encoding="utf-8"))
                    cache[key] = {n.name for n in ast.walk(tree)
                                  if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
                if item["symbol"] not in cache[key]:
                    raise ValueError(f"reader symbol missing: {repo}:{item['path']}:{item['symbol']}")
    return READER_RESEARCH


def _identified_configurations(los, compliance):
    """Tie selected prose and seed discoveries to checked native locators."""
    specifications = [
        ("demo clock", los, "los", "data/seed/00-institution/settings.csv", "demo_now"),
        ("seed clock and optional settings loader", los, "los", "src/los/db/loader.py", "def _load_settings("),
        ("seed role assignments", los, "los", "src/los/db/loader.py", "def _load_users("),
        ("flood notice lead time", los, "los", "docs/spec/regulation-driven-loan-origination-requirements.md", "Flood notice lead time"),
        ("prompt decision notice target", los, "los", "docs/spec/regulation-driven-loan-origination-requirements.md", '"Prompt" decision notice'),
        ("business-day calendar choice", los, "los", "docs/spec/regulation-driven-loan-origination-requirements.md", "The observed day is closed for BD-G"),
        ("auditor policy and severities", compliance, "compliance", "specs/regimes/auditor.md", "audit-policy.yaml"),
    ]
    found = []
    for label, root, repo, path, anchor in specifications:
        lines = (root / path).read_text(encoding="utf-8").splitlines()
        match = next((i for i, line in enumerate(lines, 1) if anchor in line), None)
        if match is None:
            raise ValueError(f"identified configuration missing: {repo}:{path}:{label}")
        found.append({"configuration": label, "repository": repo, "path": path,
                      "locator": f"L{match}", "line_sha256": _digest(lines[match - 1])})
    return found


def build_census(los: Path, compliance: Path, reference: Path) -> tuple[dict, list[dict]]:
    """Build a reproducible, digest-only census from the two pinned trees."""
    import subprocess
    los, compliance, reference = Path(los), Path(compliance), Path(reference)
    for repo, root in (("los", los), ("compliance", compliance)):
        head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], check=True,
                              stdout=subprocess.PIPE, text=True).stdout.strip()
        if head != PINS[repo]:
            raise ValueError(f"wrong {repo} pin: {head}")
    differences = reconcile_seed(reference / "baseline.csv", los, compliance)
    if differences:
        raise ValueError("; ".join(differences))
    counts = baseline_counts(los, compliance)
    issue_counts = recount_issues(reference / "issues.csv", los, compliance)
    actual = _discover_issues(los, compliance)
    expected = set()
    for issue in read_csv(reference / "issues.csv"):
        parsed = urlparse(issue["pinned_issue"])
        prefix = f"/dullroar/{issue['repository']}/blob/"
        relative = parsed.path.removeprefix(prefix).split("/", 1)[1]
        expected.add((issue["repository"], relative, int(parsed.fragment[1:]), issue["baseline_status"]))
    if len(expected) != len(read_csv(reference / "issues.csv")):
        raise ValueError("duplicate issue locator in seed")
    if actual != expected:
        raise ValueError(f"native issue locators differ: {len(actual - expected)} new, {len(expected - actual)} missing")
    decisions = read_csv(los / "docs/institution/decisions.csv")
    decision_hashes = {row["id"]: _digest(row) for row in decisions}
    files_los, rows_los = _scan("los", los)
    files_compliance, rows_compliance = _scan("compliance", compliance)
    rows = rows_los + rows_compliance
    research = _verify_readers(los, compliance)
    result = {"pins": PINS.copy(), "counts": counts,
              "seed_counts": seed_counts(reference / "baseline.csv"),
              "issue_counts": [{"repository": repo, "path": path, "status": status, "count": n}
                               for (repo, path, status), n in issue_counts.items()],
              "decision_hashes": decision_hashes, "files": files_los + files_compliance,
              "readers": research["decision_readers"], "traces": research["traces"],
              "identified_configurations": _identified_configurations(los, compliance),
              "candidate_counts": dict(sorted(Counter(r["classification"] for r in rows).items())),
              "scope": "Tracked product roots, specifications, seeds and tests. Test, transaction, identity and source evidence files are held by digest; seed settings and roles are scanned. Site classifications and unresolved units require review; other tracked files are outside this scan."}
    return result, rows
