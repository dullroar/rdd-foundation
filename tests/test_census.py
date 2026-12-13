"""Tests for the baseline reconciliation core."""

import csv
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import yaml

from foundation.census import baseline_counts, recount_issues, reconcile_seed
from scripts import rdd_census


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


class CensusCommandTest(unittest.TestCase):
    def test_renderers_are_stable_and_escape_values(self):
        self.assertEqual(rdd_census.render_baseline({"z": 1, "a": "x"}),
                         b'{\n  "a": "x",\n  "z": 1\n}\n')
        self.assertEqual(rdd_census.render_candidates([{"a": "x,y", "b": "z"}], ("b", "a")),
                         b'b,a\nz,"x,y"\n')

    def test_compare_detects_missing_and_changed_files_without_writing(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "baseline.json").write_bytes(b"old")
            expected = {"baseline.json": b"new", "candidates.csv": b"rows"}
            self.assertEqual(rdd_census.compare_outputs(expected, root),
                             ["baseline.json", "candidates.csv"])
            self.assertEqual((root / "baseline.json").read_bytes(), b"old")
            self.assertFalse((root / "candidates.csv").exists())

    def test_missing_baseline_environment_is_an_error(self):
        with patch.dict(os.environ, {}, clear=True), self.assertRaises(SystemExit) as result:
            rdd_census.main(["--check"])
        self.assertNotEqual(result.exception.code, 0)

    def test_check_reads_exact_outputs_and_does_not_write(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            inventory = root / "inventory"
            inventory.mkdir()
            baseline = inventory / "baseline.json"
            baseline.write_bytes(b"stale\n")
            fake = SimpleNamespace(CANDIDATE_FIELDS=("site",),
                                   build_census=lambda *_: ({"n": 1}, [{"site": "one"}]))
            env = {"RDD_LOS_BASE": temp, "RDD_COMPLIANCE_BASE": temp}
            with patch.dict(os.environ, env), patch.dict(sys.modules, {"foundation.census": fake}), \
                    patch.object(rdd_census, "INVENTORY", inventory), \
                    patch.object(rdd_census.subprocess, "run", return_value=SimpleNamespace(stdout="", returncode=0)):
                self.assertEqual(rdd_census.main(["--check"]), 1)
                self.assertEqual(baseline.read_bytes(), b"stale\n")
                self.assertFalse((inventory / "candidates.csv").exists())
                self.assertEqual(rdd_census.main(["--write"]), 0)
                self.assertEqual(rdd_census.main(["--check"]), 0)

    def test_dirty_checkout_is_rejected_before_build_or_write(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            subprocess.run(["git", "init", "--quiet", str(root)], check=True)
            (root / "untracked.txt").write_text("changed", encoding="utf-8")
            build = Mock()
            fake = SimpleNamespace(CANDIDATE_FIELDS=("site",), build_census=build)
            inventory = root / "inventory"
            env = {"RDD_LOS_BASE": temp, "RDD_COMPLIANCE_BASE": temp}
            with patch.dict(os.environ, env), patch.dict(sys.modules, {"foundation.census": fake}), \
                    patch.object(rdd_census, "INVENTORY", inventory):
                self.assertEqual(rdd_census.main(["--write"]), 1)
                self.assertEqual(rdd_census.main(["--check"]), 1)
            build.assert_not_called()
            self.assertFalse(inventory.exists())


class ReconciliationTest(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.los, self.compliance = root / "los", root / "compliance"
        self.parameters = self.los / "data/reference/parameters/base.csv"
        self.param = dict(parameter="threshold", scope="institution", mark="P",
                          effective_from="2026-01-01", effective_to="", decision="P-1")
        write_csv(self.parameters, list(self.param), [self.param])
        write_csv(self.los / "docs/institution/decisions.csv", ["id", "decision"],
                  [{"id": "P-1", "decision": "synthetic"}])
        self.source = self.compliance / "compliance_mcp/auditor/pack/audit-policy.yaml"
        self.source.parent.mkdir(parents=True)
        self.source.write_text("policy: synthetic\n", encoding="utf-8")
        digest = sha256(self.source.read_bytes()).hexdigest()
        manifest = {"sources": [{"local_path": self.source.relative_to(self.compliance).as_posix(),
                                  "id": "audit-policy", "type": "institution_policy", "sha256": digest}]}
        (self.source.parent / "manifest.yaml").write_text(yaml.safe_dump(manifest), encoding="utf-8")
        self.seed = root / "seed.csv"
        fields = ["kind", "path", "key", "scope_or_source_type", "mark", "from", "through", "decision_or_digest"]
        write_csv(self.seed, fields, [
            dict(kind="los-value", path="data/reference/parameters/base.csv", key="threshold",
                 scope_or_source_type="institution", mark="P", **{"from": "2026-01-01"}, decision_or_digest="P-1"),
            dict(kind="los-decision", path="docs/institution/decisions.csv", key="P-1"),
            dict(kind="compliance-source", path="compliance_mcp/auditor/pack/audit-policy.yaml",
                 key="audit-policy", scope_or_source_type="institution_policy", decision_or_digest=digest),
        ])

    def test_counts_and_matching_seed(self):
        self.assertEqual(baseline_counts(self.los, self.compliance),
                         dict(parameter_rows=1, parameter_names=1, decision_ids=1, manifests=1, source_entries=1))
        self.assertEqual(reconcile_seed(self.seed, self.los, self.compliance), [])

    def test_new_parameter_is_not_silently_ignored(self):
        extra = dict(self.param, parameter="extra")
        write_csv(self.parameters, list(self.param), [self.param, extra])
        self.assertIn("LOS parameter seed differs from native rows",
                      reconcile_seed(self.seed, self.los, self.compliance))

    def test_changed_source_bytes_fail(self):
        self.source.write_text("policy: changed\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "source digest mismatch"):
            baseline_counts(self.los, self.compliance)

    def test_changed_decision_identity_fails(self):
        write_csv(self.los / "docs/institution/decisions.csv", ["id", "decision"],
                  [{"id": "P-2", "decision": "synthetic"}])
        self.assertIn("LOS decision IDs differ from the seed",
                      reconcile_seed(self.seed, self.los, self.compliance))

    def test_issue_status_is_read_from_native_heading(self):
        issue = self.compliance / "specs/regimes/issues/demo.md"
        issue.parent.mkdir(parents=True)
        issue.write_text("# Issues\n\n## Example\n\nStatus: open\n", encoding="utf-8")
        seed = self.seed.parent / "issues.csv"
        fields = ["seed_id", "repository", "baseline_status", "heading_or_file_id", "pinned_issue"]
        write_csv(seed, fields, [{"seed_id": "DEMO-001", "repository": "compliance_poc",
                                 "baseline_status": "open", "heading_or_file_id": "Example",
                                 "pinned_issue": "https://github.com/dullroar/compliance_poc/blob/"
                                 "2878a0cb6e3abfe352712c4ed22a962b335e15ef/specs/regimes/issues/demo.md#L3"}])
        self.assertEqual(recount_issues(seed, self.los, self.compliance),
                         {("compliance_poc", "specs/regimes/issues/demo.md", "open"): 1})
        issue.write_text("# Issues\n\n## Example\n\nStatus: deferred\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "status changed"):
            recount_issues(seed, self.los, self.compliance)


class CensusMutationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        values = [os.environ.get(name) for name in ("RDD_LOS_BASE", "RDD_COMPLIANCE_BASE")]
        if not all(values):
            raise unittest.SkipTest("staged census baseline environment is not set")
        from foundation.census import build_census
        cls.build = staticmethod(build_census)
        cls.temp = TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        root = Path(cls.temp.name)
        cls.los, cls.compliance = root / "los", root / "compliance"
        for source, target in zip(values, (cls.los, cls.compliance)):
            subprocess.run(["git", "clone", "--quiet", "--shared", "--no-checkout",
                            source, str(target)], check=True)
            subprocess.run(["git", "-C", str(target), "checkout", "--quiet", "--detach"],
                           check=True)
        cls.reference = Path(__file__).resolve().parents[1] / "plans/archive/rdd-foundation/reference"
        cls.original = cls.build(cls.los, cls.compliance, cls.reference)

    def test_changed_decision_body(self):
        path = self.los / "docs/institution/decisions.csv"
        data = path.read_bytes()
        try:
            old = b"The fictional institution Demonstration Farm Credit ACA"
            self.assertIn(old, data)
            path.write_bytes(data.replace(old, old + b" changed", 1))
            baseline, _ = self.build(self.los, self.compliance, self.reference)
            self.assertNotEqual(baseline["decision_hashes"]["P-0"],
                                self.original[0]["decision_hashes"]["P-0"])
        finally:
            path.write_bytes(data)

    def test_new_constant(self):
        path = self.los / "src/los/rules/ar05_hpml.py"
        original = path.read_bytes()
        line = original.count(b"\n") + 2
        try:
            with path.open("ab") as stream:
                stream.write(b"\nRDD_CENSUS_NEW_THRESHOLD = 7\n")
            _, candidates = self.build(self.los, self.compliance, self.reference)
            prior_ids = {row["site_id"] for row in self.original[1]}
            new_sites = [row for row in candidates if row["site_id"] not in prior_ids]
            self.assertTrue(any(row["repository"] == "los"
                                and row["path"] == "src/los/rules/ar05_hpml.py"
                                and row["kind"] == "python_literal"
                                and row["locator"] == f"L{line}:C27"
                                for row in new_sites), new_sites[-5:])
        finally:
            path.write_bytes(original)

    def test_removed_table(self):
        path = self.los / "data/reference/parameters/base.csv"
        original = path.read_bytes()
        try:
            path.unlink()
            with self.assertRaisesRegex(ValueError, "LOS parameter seed differs from native rows"):
                self.build(self.los, self.compliance, self.reference)
        finally:
            path.write_bytes(original)


if __name__ == "__main__":
    unittest.main()
