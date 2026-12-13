"""Tests for the navigation portion of the foundation catalog."""

import json
from pathlib import Path
import unittest

from foundation.catalog import AUDITOR, DOMAINS, archived_pack_sources, domains_for_legacy_id, open_mapping_gaps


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
        self.assertTrue(all(gap["owner"] and gap["reason"] and not gap["peers"] for gap in gaps))

    def test_domain_order_and_separate_auditor(self):
        self.assertEqual(
            [item.key for item in DOMAINS],
            "elig terr llim brr cev ybs hvcre trid atr hpml ecoa vmi hmda fcra esign respa fzd mla".split(),
        )
        self.assertEqual(AUDITOR["kind"], "institution_policy")
        self.assertNotIn(AUDITOR["key"], {item.key for item in DOMAINS})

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
