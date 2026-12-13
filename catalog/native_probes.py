"""Run the synthetic split and electronic-consent probes at the Compliance pin.

Run from the pinned Compliance root with its tests on PYTHONPATH. The cases
are independent native fixtures, not one joined loan or shared evidence.
"""

import json

from test_atr_evaluator import DROP, make as atr_case
from test_ecoa_evaluator import denial
from test_esign_evaluator import case as esign_case
from test_trid_evaluator import case as trid_case
from test_vmi_evaluator import case as vmi_case
from compliance_mcp.atr import evaluate_atr
from compliance_mcp.ecoa import evaluate_ecoa
from compliance_mcp.esign import evaluate_esign
from compliance_mcp.trid import evaluate_trid
from compliance_mcp.vmi import evaluate_vmi


def outcome(record, rule):
    return next(item["outcome"] for item in record["rule_results"] if item["rule_id"] == rule)


def summary(record):
    return [record[key] for key in ("final_classification", "determination_status", "compliance_result")]


def main():
    trid = evaluate_trid(trid_case())
    atr = evaluate_atr(atr_case(consummation_date="2026-06-12", review_date="2026-06-30", determination__date="2026-06-01", income_or_assets_considered=DROP))
    ecoa = evaluate_ecoa(denial())
    vmi = evaluate_vmi(vmi_case(evaluation_date="2024-03-31", principal_residence=False, hmda_reportable=False, monitoring={}))
    before_case = esign_case()
    after_case = esign_case(withdrawal={"withdrew": True, "received_date": "2026-03-03", "effective_date": "2026-03-05"})
    assert before_case["electronic_records"] == after_case["electronic_records"]
    before, after = evaluate_esign(before_case), evaluate_esign(after_case)
    result = {
        "revision": "2878a0cb6e3abfe352712c4ed22a962b335e15ef",
        "scope": "independent synthetic native cases; not a joined loan",
        "trid": {"summary": summary(trid), "TRID-LE-3DAY": outcome(trid, "TRID-LE-3DAY"), "TRID-CD-3DAY": outcome(trid, "TRID-CD-3DAY")},
        "atr": {"summary": summary(atr), "ATR-CONSIDER-INCOME": outcome(atr, "ATR-CONSIDER-INCOME")},
        "ecoa": {"summary": summary(ecoa), "ECOA-NOTICE-TIMING": outcome(ecoa, "ECOA-NOTICE-TIMING"), "ECOA-NOTICE-CONTENT": outcome(ecoa, "ECOA-NOTICE-CONTENT")},
        "vmi": {"summary": summary(vmi), "VMI-COVERAGE": outcome(vmi, "VMI-COVERAGE")},
        "esign_before": {"summary": summary(before), "ESIGN-CONSENT-NOT-WITHDRAWN": outcome(before, "ESIGN-CONSENT-NOT-WITHDRAWN")},
        "esign_after": {"summary": summary(after), "ESIGN-CONSENT-NOT-WITHDRAWN": outcome(after, "ESIGN-CONSENT-NOT-WITHDRAWN")},
        "electronic_records_unchanged": True,
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
