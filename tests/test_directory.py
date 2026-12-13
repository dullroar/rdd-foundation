"""Tests for the navigation portion of the foundation catalog."""

import json
import copy
import csv
import os
import re
import subprocess
import sys
from pathlib import Path
import unittest

from foundation.catalog import AUDITOR, DOMAINS, FALLBACK_AUTHORITIES, SUPPLEMENTAL_AUTHORITIES, archived_pack_sources, domains_for_legacy_id, load_mapping, open_mapping_gaps, validate_mapping


class DirectoryTests(unittest.TestCase):
    def test_native_inventory_counts_and_ids(self):
        root = Path(__file__).resolve().parents[1]
        inventory = json.loads((root / "catalog/native-trace.json").read_text())
        self.assertEqual(inventory["status"], "inventory_only_not_crosswalk")
        for name, expected in (("compliance", 387), ("los", 458)):
            rows = inventory[name]
            self.assertEqual(len(rows), expected)
            self.assertEqual(len({row["id"] for row in rows}), expected)
        deferred = json.loads((root / "catalog/los-deferred.json").read_text())["rows"]
        self.assertEqual(len(deferred), 27)
        self.assertTrue(all(row["reason"] for row in deferred))
        self.assertTrue({row["id"] for row in deferred}.issubset(
            {str(int(row["id"])) for row in inventory["los"] if row["id"].isdigit()}
        ))
        gaps = open_mapping_gaps(root)
        self.assertEqual(len(gaps), 845)
        self.assertTrue(all(gap["owner"] and gap["reason"] for gap in gaps))
        self.assertEqual(sum(gap["state"] == "unsupported" for gap in gaps), 27)
        self.assertEqual(sum(gap["state"] == "policy_only" for gap in gaps), 30)

    def test_trace_references_and_rejection_paths(self):
        root = Path(__file__).resolve().parents[1]
        original = load_mapping(root)
        rows = original["rows"]
        comp = [r for r in rows if r["repository"] == "compliance"]
        self.assertEqual(sum(bool(r["links"]) for r in comp), 14)
        determination = next(r for r in comp if r["id"] == "ATR-DETERMINATION")
        self.assertEqual({x["id"] for x in determination["links"]}, {"038", "AR-22"})
        self.assertTrue(all(x["equivalence"] == "unproved" for x in determination["links"]))
        self.assertIn("ecfr-12-cfr-1026-43-2026-12-07", determination["authority_source_ids"])
        for mutation in ("omission", "link", "equivalence", "auditor", "authority"):
            altered = copy.deepcopy(original)
            if mutation == "omission":
                altered["rows"].pop()
            elif mutation == "link":
                next(r for r in altered["rows"] if r["id"] == "ATR-DETERMINATION")["links"][0]["id"] = "FAKE"
            elif mutation == "equivalence":
                next(r for r in altered["rows"] if r["id"] == "ATR-DETERMINATION")["links"][0]["equivalence"] = "equal"
            elif mutation == "auditor":
                next(r for r in altered["rows"] if r["domain"] == "auditor")["basis"] = "regulatory"
            else:
                next(r for r in altered["rows"] if r["id"] == "ATR-DETERMINATION")["authority_source_ids"] = ["fabricated"]
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                validate_mapping(altered, root)

    def test_legacy_report_directory_is_preserved(self):
        root = Path(__file__).resolve().parents[1]
        reports = json.loads((root / "catalog/legacy-reports.json").read_text())
        self.assertEqual(len(reports), 17)
        self.assertEqual(sum(not row["regime_id"] for row in reports), 2)
        self.assertEqual(next(r for r in reports if r["regime_id"] == "hmda")["where"], "/reports/hmda")

    def test_native_independent_outcomes_match_catalog_domains(self):
        root = Path(__file__).resolve().parents[1]
        recorded = json.loads((root / "catalog/native-probes.json").read_text())
        rows = {r["id"]: r for r in load_mapping(root)["rows"] if r["repository"] == "compliance"}
        for domain, ident in (("trid", "TRID-LE-3DAY"), ("atr", "ATR-CONSIDER-INCOME"), ("ecoa", "ECOA-NOTICE-TIMING"), ("vmi", "VMI-COVERAGE"), ("esign", "ESIGN-CONSENT-NOT-WITHDRAWN")):
            self.assertEqual(rows[ident]["domain"], domain)
        self.assertEqual(recorded["trid"]["TRID-LE-3DAY"], "satisfied")
        self.assertEqual(recorded["atr"]["ATR-CONSIDER-INCOME"], "unable_to_determine")
        self.assertEqual(recorded["ecoa"]["ECOA-NOTICE-TIMING"], "satisfied")
        self.assertEqual(recorded["vmi"]["VMI-COVERAGE"], "does_not_apply")
        self.assertTrue(recorded["electronic_records_unchanged"])
        self.assertEqual(recorded["esign_before"]["ESIGN-CONSENT-NOT-WITHDRAWN"], "satisfied")
        self.assertEqual(recorded["esign_after"]["ESIGN-CONSENT-NOT-WITHDRAWN"], "not_satisfied")
        pin = os.environ.get("RDD_COMPLIANCE_BASE")
        if pin:
            env = dict(os.environ, PYTHONPATH=os.pathsep.join((pin, str(Path(pin) / "tests"))))
            actual = subprocess.run([sys.executable, str(root / "catalog/native_probes.py")], cwd=pin, env=env, text=True, capture_output=True, check=True)
            self.assertEqual(json.loads(actual.stdout), recorded)

    def test_pinned_locators_when_baselines_are_supplied(self):
        root = Path(__file__).resolve().parents[1]
        compliance = os.environ.get("RDD_COMPLIANCE_BASE")
        los = os.environ.get("RDD_LOS_BASE")
        rows = load_mapping(root)["rows"]
        if compliance:
            for row in rows:
                if row["repository"] != "compliance":
                    continue
                lines = (Path(compliance) / row["spec"]["path"]).read_text().splitlines()
                start = row["spec"]["line"] - 1
                self.assertEqual(lines[start], "### " + row["id"])
                end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("### ")), len(lines))
                sources = [m.group(1) for line in lines[start:end] if (m := re.match(r"\s*- source:\s*[\"']?([^\s\"']+)", line))]
                self.assertEqual(row["authority_source_ids"], sources)
                for path in row["test_paths"]:
                    self.assertTrue((Path(compliance) / path).is_file(), path)
        if los:
            for row in rows:
                if row["repository"] == "los":
                    for path in row["test_paths"] + row["code_or_data"]:
                        self.assertTrue((Path(los) / path).is_file(), path)
                    if row["kind"] == "acceptance_test":
                        loc = row["nonduty_locator"]
                        line = (Path(los) / loc["path"]).read_text().splitlines()[loc["line"] - 1]
                        self.assertTrue(line.startswith("| " + row["id"] + " |"))

    def test_assessment_probes_and_one_sided_scope(self):
        root = Path(__file__).resolve().parents[1]
        probes = json.loads((root / "catalog/assessment-probes.json").read_text())
        self.assertEqual(len(probes), 4)
        self.assertTrue(all(p["native_ids"] and p["identity_and_clock"] and p["authority_ids"] and p["owner"] and p["next"] for p in probes))
        archive = json.loads((root / "authorities/index.json").read_text())
        source_ids = {r["source"]["id"] for r in archive["records"] if "id" in r.get("source", {})}
        source_ids.update(archive["aliases"])
        self.assertTrue(all(set(p["authority_ids"]) <= source_ids for p in probes))
        gap = json.loads((root / "catalog/assessed-gaps.json").read_text())[0]
        self.assertEqual(gap["state"], "one_sided")
        self.assertTrue(gap["owner"] and gap["next"])
        self.assertIn(gap["authority_source_id"], source_ids)
        los_ids = {r["id"] for r in load_mapping(root)["rows"] if r["repository"] == "los"}
        self.assertTrue(set(gap["los_ids"]) <= los_ids)
        pin = os.environ.get("RDD_COMPLIANCE_BASE")
        if pin:
            text = (Path(pin) / "specs/regimes/ecoa.md").read_text()
            self.assertIn("1002.14 and Appendix A. The pack does not pin them", text)

    def test_high_risk_los_facets_keep_scope_and_clock(self):
        root = Path(__file__).resolve().parents[1]
        rows = {r["id"]: r for r in load_mapping(root)["rows"] if r["repository"] == "los"}
        hpml = rows["AR-05"]["duty_facets"][0]
        self.assertEqual((hpml["domain"], hpml["comparison"], hpml["relationship"]), ("hpml", "HPML-SPREAD", "related_unproved"))
        self.assertIn("rate-set date", hpml["clock"])
        self.assertIn("area limit", hpml["reason"])
        self.assertEqual(hpml["test"], "tests/rules/test_ar05.py")
        ybs = rows["AR-14"]["duty_facets"][0]
        self.assertEqual((ybs["domain"], ybs["comparison"]), ("ybs", "YBS-PERSON-SMALL-INCOME"))
        self.assertIn("primary obligors", ybs["facts"].lower())
        self.assertIn("snapshot", ybs["clock"])
        self.assertEqual({f["domain"] for f in rows["AR-07"]["duty_facets"]}, {"ecoa", "vmi"})
        self.assertIsNone(rows["AR-07"]["domain"])
        for ident in ("DL-01", "DL-02", "DL-03", "DL-04", "DL-05", "DL-06", "DL-07a", "DL-07b"):
            self.assertEqual(rows[ident]["duty_facets"][0]["domain"], "trid")
        for ident in ("DL-13", "DL-14", "DL-14a", "DL-14b"):
            self.assertEqual(rows[ident]["duty_facets"][0]["relationship"], "one_sided")
        self.assertEqual(rows["N-R3"]["duty_facets"][0]["domain"], "esign")
        los = os.environ.get("RDD_LOS_BASE")
        compliance = os.environ.get("RDD_COMPLIANCE_BASE")
        if los and compliance:
            facets = json.loads((root / "catalog/los-duty-facets.json").read_text())
            for facet in facets:
                for field in ("fact_locator", "clock_locator"):
                    path, number = facet[field].rsplit(":", 1)
                    self.assertGreaterEqual(len((Path(los) / path).read_text().splitlines()), int(number))
                self.assertTrue((Path(los) / facet["test"]).is_file(), facet["test"])
                if facet["issue"]:
                    self.assertTrue((Path(los) / facet["issue"]).is_file(), facet["issue"])
                path, number = facet["comparison_locator"].rsplit(":", 1)
                self.assertGreaterEqual(len((Path(compliance) / path).read_text().splitlines()), int(number))

    def test_each_los_row_has_an_assessed_domain_or_nonduty_disposition(self):
        """The trace must distinguish duties from infrastructure and tests."""
        root = Path(__file__).resolve().parents[1]
        rows = [r for r in load_mapping(root)["rows"] if r["repository"] == "los"]
        unclassified = [r["id"] for r in rows if not r["domain"] and not r["duty_facets"] and not r["source_disposition"] and r["kind"] not in {"infrastructure", "acceptance_test"} and r["state"] != "unsupported"]
        self.assertEqual(len(unclassified), 0, f"LOS rows lack a sourced duty or nonduty disposition: {', '.join(unclassified[:20])}")

    def test_source_dispositions_preserve_native_lines_and_unknown_peers(self):
        root = Path(__file__).resolve().parents[1]
        mapping = load_mapping(root)
        rows = [r for r in mapping["rows"] if r["repository"] == "los" and r["source_disposition"]]
        self.assertEqual(len(rows), 301)
        for row in rows:
            disposition = row["source_disposition"]
            self.assertEqual(disposition["peer_state"], "unresolved")
            self.assertTrue(disposition["peer_reason"] and disposition["reason"] and disposition["owner"])
        indexed = {r["id"]: r["source_disposition"] for r in rows}
        for ident, expected_line in (("088", 226), ("081", 210), ("079", 208), ("121", 288)):
            self.assertEqual(indexed[ident]["source_locator"]["line"], expected_line)
            self.assertTrue(indexed[ident]["source_text"].startswith("| " + ident + " |"))
        self.assertEqual(indexed["001"]["type"], "foundational_fact")
        self.assertEqual(indexed["AR-04"]["domains"], ["trid"])
        self.assertEqual(indexed["AR-04"]["peer_state"], "unresolved")
        g03 = next(r for r in rows if r["id"] == "G-03")
        self.assertIsNone(g03["domain"])
        self.assertEqual(g03["source_disposition"]["type"], "workflow_gate")
        los = os.environ.get("RDD_LOS_BASE")
        if los:
            cache = {}
            with (Path(los) / "data/reference/regimes.csv").open(newline="") as stream:
                regimes = list(csv.DictReader(stream))
            for row in rows:
                item = row["source_disposition"]
                for key in ("source_locator", "trace_locator"):
                    locator = item[key]
                    path = locator["path"]
                    if path not in cache:
                        cache[path] = (Path(los) / path).read_text().splitlines()
                    line = cache[path][locator["line"] - 1]
                    if key == "source_locator":
                        self.assertEqual(line, item["source_text"])
                    else:
                        self.assertTrue(line.startswith("| " + row["id"] + " |"))
                for evidence in item["domain_evidence"]:
                    self.assertEqual(evidence["path"], "data/reference/regimes.csv")
                    native = regimes[evidence["line"] - 2]
                    self.assertEqual(native["regime_id"], evidence["native_regime_id"])
                    self.assertIn(row["id"], (native["rules"] + " " + native["deadlines"]).split())

    def test_domain_order_and_separate_auditor(self):
        self.assertEqual(
            [item.key for item in DOMAINS],
            "elig terr llim brr cev ybs hvcre trid atr hpml ecoa vmi hmda fcra esign respa fzd mla".split(),
        )
        self.assertEqual(AUDITOR["kind"], "institution_policy")
        self.assertNotIn(AUDITOR["key"], {item.key for item in DOMAINS})
        self.assertEqual(set(FALLBACK_AUTHORITIES), {item.key for item in DOMAINS})
        self.assertTrue(all(label and url.startswith("https://") for label, url in FALLBACK_AUTHORITIES.values()))
        self.assertEqual(set(SUPPLEMENTAL_AUTHORITIES), {"ecoa", "fcra", "ybs"})
        self.assertIn("USCODE-2024-title15-chap96-subchapI-sec7001.htm", next(x.authority_url for x in DOMAINS if x.key == "esign"))

    def test_historical_groups_resolve_to_separate_domains(self):
        self.assertEqual([x.key for x in domains_for_legacy_id("reg_z_trid")], ["trid", "atr"])
        self.assertEqual([x.key for x in domains_for_legacy_id("ecoa")], ["ecoa", "vmi"])
        self.assertEqual(domains_for_legacy_id("unknown"), ())
        self.assertEqual(domains_for_legacy_id("esign"), ())

    def test_archive_records_are_scoped_by_exact_pack(self):
        root = Path(__file__).resolve().parents[1]
        for key in [item.key for item in DOMAINS] + ["auditor"]:
            records = archived_pack_sources(key, root)
            self.assertTrue(records, key)
            self.assertTrue(all(row["manifest"] == f"compliance_mcp/{key}/pack/manifest.yaml" for row in records))
        with self.assertRaises(KeyError):
            archived_pack_sources("reg_z_trid", root)


if __name__ == "__main__":
    unittest.main()
