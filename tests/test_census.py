"""Tests for the baseline reconciliation core."""

import csv
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import yaml

from foundation.census import baseline_counts, recount_issues, reconcile_seed


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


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


if __name__ == "__main__":
    unittest.main()
