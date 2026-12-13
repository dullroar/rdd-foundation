"""Offline review protocol tests using only synthetic evidence."""

from copy import deepcopy
from decimal import Decimal
from pathlib import Path
import unittest

from foundation import contract


def request(role="examiner"):
    cases = [{"domain": key, "state": "not_run", "reason": "not_built"} for key in contract.DOMAIN_KEYS]
    cases[0] = {"domain": "elig", "state": "ready", "case": {"transaction_date": "2026-06-01"}}
    result = {"version": "1.0", "role": role, "application_ref": "ref-app", "request_ref": "ref-request", "stage": "decision", "as_of": "2026-06-03T12:00:00Z", "time_zone": "America/Denver", "bundle_digest": "a" * 64, "config_digest": "b" * 64, "input_digest": "0" * 64, "cases": cases, "evidence": [{"domain": "elig", "field": "/transaction_date", "subject_ref": "ref-subject", "request_ref": "ref-request", "source_type": "record", "source_ref": "ref-evidence", "source_version": "ref-v1", "effective_at": "2026-06-01T00:00:00Z", "recorded_at": "2026-06-02T00:00:00Z", "event": "decision", "purpose": "business", "meaning": "other", "unit": "none"}]}
    result["input_digest"] = contract.input_digest(result)
    return result


def response(req):
    domains = [{"domain": key, "coverage": "unknown", "state": "not_run", "comparison": "not_run", "reason": "not_built"} for key in contract.DOMAIN_KEYS]
    view = {"kind": "examiner", "summary": "Review is limited.", "findings": [], "comparisons": []} if req["role"] == "examiner" else {"kind": "loan_officer", "summary": "Review is limited.", "actions": [{"category": "do", "actor": "loan_officer", "text": "Review the record.", "link_id": "elig"}]}
    result = {key: req[key] for key in ("version", "role", "application_ref", "request_ref", "as_of", "bundle_digest", "config_digest", "input_digest")}
    result.update(domains=domains, auditor={"state": "not_run"}, operational_state="pending", overflow=False, view=view, decisions_digest=contract.sha256(contract.canonical({})).hexdigest(), comparison_digest=contract.comparison_digest([]), decision_digest="0" * 64)
    result["decision_digest"] = contract.decision_digest(result)
    return result


def validate(req):
    return contract.validate_request(req, "a" * 64, "b" * 64)


def validate_response(res, req):
    return contract.validate_response(res, req, "a" * 64, "b" * 64)


def request_for(domain, case, role="examiner"):
    result = request(role)
    result["as_of"] = "2027-03-03T18:00:00Z"
    result["cases"] = [{"domain": key, "state": "not_run", "reason": "not_built"} for key in contract.DOMAIN_KEYS]
    result["cases"][contract.DOMAIN_KEYS.index(domain)] = {"domain": domain, "state": "ready", "case": deepcopy(case)}
    prototype = result["evidence"][0]
    result["evidence"] = []
    for path in contract._leaves(case):
        item = dict(prototype, domain=domain, field=path, recorded_at="2027-03-03T18:00:00Z")
        field = path.rsplit("/", 1)[-1]
        value = contract._pointer(case, path)
        if field in contract.EVENT_FIELDS and value is not None:
            item.update(event=contract.EVENT_FIELDS[field], effective_at=value + "T12:00:00Z")
        result["evidence"].append(item)
    result["input_digest"] = contract.input_digest(result)
    return result


class ContractTest(unittest.TestCase):
    def test_all_native_schemas_are_pinned_and_offline(self):
        for key in (*contract.DOMAIN_KEYS, "auditor"):
            with self.subTest(key=key):
                self.assertIsNotNone(contract._validator(key))
        with self.assertRaises(contract.ContractError):
            contract._schema_safe({"$ref": "https://example.invalid/schema"}, True)

    def test_roles_share_digest_and_select_one_view(self):
        examiner = request()
        officer = request("loan_officer")
        officer["correlation"] = "ref-correlation"
        self.assertEqual(contract.input_digest(examiner), contract.input_digest(officer))
        revised = deepcopy(examiner)
        revised["evidence"][0]["source_version"] = "ref-v2"
        self.assertNotEqual(contract.input_digest(examiner), contract.input_digest(revised))
        self.assertEqual(contract.input_digest(examiner), contract.input_digest(deepcopy(examiner)))
        for req in (examiner, officer):
            validate(req)
            validate_response(response(req), req)
        invalid = response(officer)
        invalid["view"] = {"kind": "examiner", "summary": "Review is limited.", "findings": [], "comparisons": []}
        with self.assertRaisesRegex(contract.ContractError, "cross-role"):
            validate_response(invalid, officer)

    def test_duplicate_unknown_version_and_stale_release(self):
        with self.assertRaises(contract.ContractError):
            contract.loads('{"role":"examiner","role":"loan_officer"}')
        for change in (lambda r: r.update(version="2.0"), lambda r: r.update(config_digest="c" * 64), lambda r: r["cases"].__setitem__(1, deepcopy(r["cases"][0])), lambda r: r.update(extra=True)):
            value = request()
            change(value)
            with self.assertRaises(contract.ContractError):
                validate(value)

    def test_native_shape_and_restricted_input(self):
        value = request()
        value["cases"][0]["case"]["date_of_birth"] = "2000-01-01"
        value["input_digest"] = contract.input_digest(value)
        with self.assertRaisesRegex(contract.ContractError, "restricted"):
            validate(value)
        value = request()
        value["cases"][0]["case"]["unknown"] = True
        value["input_digest"] = contract.input_digest(value)
        with self.assertRaises(contract.ContractError):
            validate(value)
        value = request()
        value["cases"][0]["case"]["transaction_date"] = "2026-99-99"
        value["input_digest"] = contract.input_digest(value)
        with self.assertRaises(contract.ContractError):
            validate(value)

    def test_evidence_is_complete_scoped_and_not_future(self):
        for edit in (lambda r: r["evidence"].clear(), lambda r: r["evidence"][0].update(request_ref="ref-other"), lambda r: r["evidence"][0].update(recorded_at="2027-01-01T00:00:00Z"), lambda r: r["evidence"].append(deepcopy(r["evidence"][0]))):
            value = request()
            edit(value)
            value["input_digest"] = contract.input_digest(value)
            with self.assertRaises(contract.ContractError):
                validate(value)
        future = request_for("ecoa", {"application_received_date": "2028-01-01", "decision_type": "denied"})
        with self.assertRaisesRegex(contract.ContractError, "completed event is after review"):
            validate(future)

    def test_exact_numbers_and_bounds(self):
        self.assertEqual(contract.canonical({"x": Decimal("2.5000")}), b'{"x":2.5}')
        self.assertEqual(contract.loads('{"x":2.50}')["x"], Decimal("2.50"))
        with self.assertRaises(contract.ContractError):
            contract.loads('{"x":NaN}')
        with self.assertRaises(contract.ContractError):
            contract.canonical({"x": 0.1})
        with self.assertRaises(contract.ContractError):
            contract.loads('"' + 'x' * (contract.MAX_BYTES + 1) + '"')

    def test_response_identity_completeness_and_action_link(self):
        req = request("loan_officer")
        for edit in (lambda r: r.update(request_ref="ref-other"), lambda r: r["domains"].pop(), lambda r: r["domains"][1].update(state="satisfied"), lambda r: r["view"]["actions"][0].update(link_id="https://example.invalid"), lambda r: r["view"].update(summary="<script>bad</script>")):
            value = response(req)
            edit(value)
            value["decision_digest"] = contract.decision_digest(value)
            with self.assertRaises(contract.ContractError):
                validate_response(value, req)

    def test_comparison_requires_same_meaning_and_event(self):
        req = request()
        req["cases"][3] = {"domain": "brr", "state": "ready", "case": {"application_date": "2026-06-01", "review_date": "2026-06-02", "requested_amount": 425000, "approved_amount": 400000}}
        for field in ("application_date", "review_date", "requested_amount", "approved_amount"):
            evidence = deepcopy(req["evidence"][0])
            evidence.update(domain="brr", field="/" + field, meaning=field if field in ("requested_amount", "approved_amount") else "other", unit="USD" if field.endswith("amount") else "date")
            req["evidence"].append(evidence)
        req["input_digest"] = contract.input_digest(req)
        value = response(req)
        obs = {"domain": "brr", "field": "/requested_amount", "request_ref": "ref-request", "subject_ref": "ref-subject", "document_ref": "ref-evidence", "purpose": "business", "event": "decision", "at": "2026-06-01T00:00:00Z", "source_version": "ref-v1", "meaning": "requested_amount", "unit": "USD", "value": "425000"}
        other = dict(obs, field="/approved_amount", meaning="approved_amount", value="400000")
        value["domains"][3]["comparison"] = "conflict"
        value["view"]["comparisons"] = [{"domain": "brr", "proof": {"status": "conflict", "left": obs, "right": other}}]
        value["comparison_digest"] = contract.comparison_digest(value["view"]["comparisons"])
        value["decision_digest"] = contract.decision_digest(value)
        with self.assertRaisesRegex(contract.ContractError, "meaning"):
            validate_response(value, req)
        value["domains"][3]["comparison"] = "different_scope"
        value["domains"][3]["reason"] = "different_scope"
        value["view"]["comparisons"] = [{"domain": "brr", "proof": {"status": "different_scope", "left": obs, "right": other, "reason": "different_scope"}}]
        value["comparison_digest"] = contract.comparison_digest(value["view"]["comparisons"])
        value["decision_digest"] = contract.decision_digest(value)
        validate_response(value, req)

    def test_domain_vectors_are_real_native_cases_for_both_roles(self):
        vectors = contract._load(contract.ROOT / "vectors/domain-cases.json")
        self.assertIn("not a paired loan", vectors["scope"])
        self.assertEqual([x["domain"] for x in vectors["domains"]], list(contract.DOMAIN_KEYS))
        catalog = contract._catalog()
        for item in vectors["domains"]:
            key = item["domain"]
            self.assertIn((key, item["catalog_id"]), catalog)
            self.assertIn(item["citation"], catalog[(key, item["catalog_id"])]["citations"].split("; "))
            for variant in ("complete", "changed", "insufficient"):
                with self.subTest(domain=key, variant=variant):
                    vector = item[variant]
                    case = vector.get("case", vector.get("partial_case"))
                    contract._validate(key, case)
                    contract._case_privacy(case, contract._validator(key).schema)
                    if variant != "insufficient":
                        target = vector["target"]
                        if target not in ("final_classification", "compliance_result"):
                            self.assertIn((key, target), catalog)
                        for role in ("examiner", "loan_officer"):
                            req = request_for(key, case, role)
                            validate(req)
                            contract.validate_assembly(response(req), req, "a" * 64, "b" * 64, [], {})
                    else:
                        self.assertEqual((vector["state"], vector["expected"]), ("missing", "not_run"))

    def test_directory_and_split_scenarios(self):
        directory = contract._load(contract.ROOT / "contracts/directory.json")
        self.assertEqual([d["key"] for d in directory["domains"]], list(contract.DOMAIN_KEYS))
        self.assertEqual(directory["auditor"]["key"], "auditor")
        split = contract._load(contract.ROOT / "vectors/split-cases.json")
        for key, case in split["cases"].items():
            with self.subTest(key=key):
                contract._validate(key, case)
                self.assertIn((key, split["expected"][key]["rule"]), contract._catalog())
        self.assertEqual(split["expected"]["trid"]["outcome"], "satisfied")
        self.assertEqual(split["expected"]["atr"]["outcome"], "unable_to_determine")
        self.assertEqual(split["expected"]["ecoa"]["coverage"], "triggered")
        self.assertEqual(split["expected"]["vmi"]["coverage"], "outside_scope")
        req = request_for("trid", split["cases"]["trid"])
        req["cases"] = [{"domain": key, "state": "not_run", "reason": "not_built"} for key in contract.DOMAIN_KEYS]
        req["evidence"] = []
        for key, case in split["cases"].items():
            req["cases"][contract.DOMAIN_KEYS.index(key)] = {"domain": key, "state": "ready", "case": case}
            req["evidence"].extend(request_for(key, case)["evidence"])
        req["input_digest"] = contract.input_digest(req)
        res = response(req)
        for key, coverage, state in (("trid", "triggered", "satisfied"), ("atr", "triggered", "unable_to_determine"), ("ecoa", "triggered", "satisfied"), ("vmi", "outside_scope", "not_applicable")):
            res["domains"][contract.DOMAIN_KEYS.index(key)].update(coverage=coverage, state=state)
        records = {}
        for key in split["cases"]:
            row = res["domains"][contract.DOMAIN_KEYS.index(key)]
            expected = split["expected"][key]
            records[key] = {"decision_ref": "ref-decision", "evaluator_ref": "ref-evaluator", "pack_ref": "ref-pack", "coverage": row["coverage"], "state": row["state"], "rules": [{"rule_id": expected["rule"], "outcome": expected["outcome"]}]}
        res["decisions_digest"] = contract.sha256(contract.canonical(records)).hexdigest()
        res["decision_digest"] = contract.decision_digest(res)
        contract.validate_assembly(res, req, "a" * 64, "b" * 64, [], records)

    def test_untyped_branches_and_strings_fail_closed(self):
        schema = contract._validator("hmda").schema
        with self.assertRaisesRegex(contract.ContractError, "restricted"):
            contract._case_privacy({"lar": {"applicant": {"alias": "private"}}}, schema)
        schema = contract._validator("mla").schema
        with self.assertRaisesRegex(contract.ContractError, "untyped"):
            contract._case_privacy({"evidence": [{"alias": "private"}]}, schema)
        with self.assertRaisesRegex(contract.ContractError, "uncontrolled"):
            contract._case_privacy({"case_id": "consumer"}, contract._validator("atr").schema)

    def test_date_checks_do_not_depend_on_optional_format_plugin(self):
        with self.assertRaises(contract.ContractError):
            contract._formats("2026-02-30", {"format": "date"}, {})
        for invalid in ("2026-01-01T12:00:00+25:00", "2026-01-01T12:00:00+01:99", "2026-01-01T12:00:00", "2026-13-01T12:00:00Z"):
            with self.subTest(invalid=invalid), self.assertRaises(contract.ContractError):
                contract._formats(invalid, {"format": "date-time"}, {})

    def test_private_proof_binds_to_evidence_but_officer_transport_is_minimized(self):
        req = request_for("ecoa", {"application_received_date": "2026-06-01", "decision_type": "denied"})
        trid = {"closed_end": True, "secured_by_real_property_or_cooperative_unit": True, "application_received_date": "2026-06-01", "consummation_date": "2026-06-03"}
        req["cases"][contract.DOMAIN_KEYS.index("trid")] = {"domain": "trid", "state": "ready", "case": trid}
        prototype = req["evidence"][0]
        for field in contract._leaves(trid):
            ev = dict(prototype, domain="trid", field=field)
            name = field.rsplit("/", 1)[-1]
            if name in contract.EVENT_FIELDS:
                ev.update(event=contract.EVENT_FIELDS[name], effective_at=trid[name] + "T12:00:00Z")
            req["evidence"].append(ev)
        for ev in req["evidence"]:
            if ev["field"] == "/application_received_date":
                ev.update(event="receipt", meaning="application_receipt", unit="date")
        req["input_digest"] = contract.input_digest(req)
        obs = {"domain": "ecoa", "field": "/application_received_date", "request_ref": "ref-request", "subject_ref": "ref-subject", "document_ref": "ref-evidence", "purpose": "business", "event": "receipt", "at": "2026-06-01T12:00:00Z", "source_version": "ref-v1", "meaning": "application_receipt", "unit": "date", "value": "2026-06-01"}
        proofs = [{"domain": "ecoa", "proof": {"status": "match", "left": obs, "right": dict(obs, domain="trid")}}]
        exam = response(req)
        exam["domains"][contract.DOMAIN_KEYS.index("ecoa")]["comparison"] = "match"
        exam["view"]["comparisons"] = proofs
        exam["comparison_digest"] = contract.comparison_digest(proofs)
        exam["decision_digest"] = contract.decision_digest(exam)
        contract.validate_assembly(exam, req, "a" * 64, "b" * 64, proofs, {})
        officer_req = deepcopy(req)
        officer_req["role"] = "loan_officer"
        officer = response(officer_req)
        officer["domains"] = deepcopy(exam["domains"])
        officer["comparison_digest"] = exam["comparison_digest"]
        officer["decision_digest"] = contract.decision_digest(officer)
        self.assertEqual(officer["decision_digest"], exam["decision_digest"])
        contract.validate_assembly(officer, officer_req, "a" * 64, "b" * 64, proofs, {})
        contract.validate_response(officer, officer_req, "a" * 64, "b" * 64)
        self.assertNotIn("comparisons", officer["view"])
        corrupted = deepcopy(proofs)
        corrupted[0]["proof"]["right"]["source_version"] = "ref-forged"
        with self.assertRaisesRegex(contract.ContractError, "scope differs"):
            contract.validate_assembly(officer, officer_req, "a" * 64, "b" * 64, corrupted, {})
        corrupt_role = deepcopy(officer)
        corrupt_role["view"]["comparisons"] = proofs
        with self.assertRaises(contract.ContractError):
            validate_response(corrupt_role, officer_req)
        changed_req = deepcopy(req)
        changed_req["cases"][contract.DOMAIN_KEYS.index("trid")]["case"]["application_received_date"] = "2026-06-02"
        changed_req["input_digest"] = contract.input_digest(changed_req)
        conflict = deepcopy(proofs)
        conflict[0]["proof"]["status"] = "conflict"
        conflict[0]["proof"]["right"]["value"] = "2026-06-02"
        changed_res = response(changed_req)
        changed_res["domains"][contract.DOMAIN_KEYS.index("ecoa")]["comparison"] = "conflict"
        changed_res["view"]["comparisons"] = conflict
        changed_res["comparison_digest"] = contract.comparison_digest(conflict)
        changed_res["decision_digest"] = contract.decision_digest(changed_res)
        contract.validate_assembly(changed_res, changed_req, "a" * 64, "b" * 64, conflict, {})
        forged = deepcopy(conflict)
        forged[0]["proof"]["right"]["value"] = "2026-06-03"
        with self.assertRaisesRegex(contract.ContractError, "value differs"):
            contract.validate_assembly(changed_res, changed_req, "a" * 64, "b" * 64, forged, {})

    def test_auditor_matrix_names_distinct_comparison_states(self):
        matrix = contract._load(contract.ROOT / "vectors/auditor-matrix.json")
        self.assertEqual({case["status"] for case in matrix["cases"]}, {"match", "conflict", "missing", "not_run", "different_scope"})
        req = request()
        res = response(req)
        res["domains"][0]["comparison"] = "missing"
        res["domains"][0]["reason"] = "not_recorded"
        res["decision_digest"] = contract.decision_digest(res)
        validate_response(res, req)
        res["auditor"]["state"] = "review_required"
        audit = {"decision_ref": "ref-auditor", "evaluator_ref": "ref-evaluator", "pack_ref": "ref-pack", "coverage": "triggered", "state": "review_required", "rules": [{"rule_id": "AUD-AMOUNT", "outcome": "review_required"}]}
        records = {"auditor": audit}
        res["decisions_digest"] = contract.sha256(contract.canonical(records)).hexdigest()
        res["decision_digest"] = contract.decision_digest(res)
        with self.assertRaisesRegex(contract.ContractError, "requires actual domain decisions"):
            contract.validate_assembly(res, req, "a" * 64, "b" * 64, [], records)
        res["domains"][0].update(state="satisfied", coverage="triggered")
        records["elig"] = {"decision_ref": "ref-elig", "evaluator_ref": "ref-evaluator", "pack_ref": "ref-pack", "coverage": "triggered", "state": "satisfied", "rules": [{"rule_id": "ELIG-COVERAGE", "outcome": "applies"}]}
        res["decisions_digest"] = contract.sha256(contract.canonical(records)).hexdigest()
        res["decision_digest"] = contract.decision_digest(res)
        contract.validate_assembly(res, req, "a" * 64, "b" * 64, [], records)

    def test_invented_finding_is_rejected(self):
        req = request()
        res = response(req)
        res["view"]["findings"] = [{"domain": "elig", "rule_id": "ELIG-INVENTED", "outcome": "not_satisfied", "fact": {"field": "/transaction_date", "value": "2026-06-01"}, "citation": "12 CFR 613.3000", "basis": "regulatory", "source_version": "ref-v1", "evidence_ref": "ref-evidence"}]
        with self.assertRaisesRegex(contract.ContractError, "catalog duty"):
            validate_response(res, req)
        res["view"]["findings"][0].update(rule_id="ELIG-COVERAGE", citation="12 CFR 613.3000(b)")
        validate_response(res, req)
        with self.assertRaisesRegex(contract.ContractError, "not in native decision"):
            contract.validate_assembly(res, req, "a" * 64, "b" * 64, [], {})

    def test_exchange_fixtures_and_canonical_hash_vector(self):
        vectors = contract._load(contract.ROOT / "vectors/exchange.json")
        for role in ("examiner", "loan_officer"):
            pair = vectors[role]
            validate(pair["request"])
            validate_response(pair["response"], pair["request"])
        self.assertEqual(vectors["examiner"]["request"]["input_digest"], vectors["loan_officer"]["request"]["input_digest"])
        self.assertEqual(vectors["examiner"]["response"]["decision_digest"], vectors["loan_officer"]["response"]["decision_digest"])
        for item in vectors["invalid"]:
            with self.subTest(item=item["id"]), self.assertRaises(contract.ContractError):
                if item["kind"] == "request":
                    validate(item["value"])
                else:
                    req = vectors["loan_officer"]["request"] if item["id"] == "cross-role" else vectors["examiner"]["request"]
                    validate_response(item["value"], req)
        hashes = contract._load(contract.ROOT / "vectors/digests.json")
        data = contract.canonical(hashes["canonical_example"])
        self.assertEqual(data.decode(), hashes["canonical_utf8"])
        self.assertEqual(contract.sha256(data).hexdigest(), hashes["sha256"])
        self.assertEqual(hashes["input_digest"], vectors["examiner"]["request"]["input_digest"])


if __name__ == "__main__":
    unittest.main()
