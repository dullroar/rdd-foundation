"""Exercise archive integrity, request status and historical mappings offline."""

import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import yaml

from foundation import sources
from scripts import rdd_sources


class SourcesTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.baseline = self.root / "baseline"
        self.stage = self.root / "stage"
        self.archive = self.root / "archive"
        self.baseline.mkdir()
        self.stage.mkdir()
        self.archive.mkdir()
        (self.root / "data/reference/parameters").mkdir(parents=True)
        (self.root / "data/reference/annual_tables.csv").write_text("year,value\n2026,1\n")
        (self.root / "data/reference/parameters/example.csv").write_text("key,value\na,1\n")
        self.ledger = [{"id": "duty", "required": "yes"}, {"id": "future", "required": "no"}]
        self.entries = [{"request_id": "duty", "status": "acquired", "path": "duty.txt",
                         "sha256": hashlib.sha256(b"text").hexdigest(), "citation": "citation",
                         "url": "https://example.org", "issuer": "issuer", "issue_date": "unknown",
                         "retrieval_date": "2026-01-01", "legal_effective_date": "unknown",
                         "format": "text", "rights": "local use only", "aliases": ["duty-v1"], "supersedes": []},
                        {"request_id": "future", "status": "unsupported", "reason": "not published",
                         "follow_up": "review after publication"}]
        (self.stage / "duty.txt").write_bytes(b"text")
        self.write_stage()
        paths = []
        for domain in range(19):
            items = []
            for i in range(178):
                if i % 19 != domain:
                    continue
                name = f"compliance_mcp/d{domain}/pack/" + (f"sources/{i}.xml" if i < 158 else f"input{i}.yaml")
                path = self.baseline / name
                path.parent.mkdir(parents=True, exist_ok=True)
                data = f"raw {i % 143}".encode() if i < 158 else f"policy {i}".encode()
                path.write_bytes(data)
                items.append({"id": f"source-{i}", "local_path": name, "sha256": sources.digest(data), "type": "regulatory", "citation": "example"})
                if i < 158:
                    paths.append(name)
            (self.baseline / f"compliance_mcp/d{domain}/pack/manifest.yaml").write_text(yaml.safe_dump({"sources": items}))
        builders = self.baseline / "builders"
        builders.mkdir()
        (builders / "sources.yaml").write_text(yaml.safe_dump({"domains": {"d": {"sources": [{"snapshot": p} for p in paths]}}}))
        (builders / "sources.lock.yaml").write_text(yaml.safe_dump({"sources": {str(i): {"domain_snapshot": p, "normalized_sha256": "0" * 64} for i, p in enumerate(paths[:143])}}))

    def write_stage(self):
        (self.stage / "manifest.json").write_text(json.dumps({"version": 1, "requests": self.entries}))

    def build(self):
        return sources.build(self.root, self.baseline, self.stage, self.ledger)

    def write_archive(self, index, objects):
        (self.archive / "objects").mkdir(exist_ok=True)
        for key, data in objects.items():
            (self.archive / "objects" / key).write_bytes(data)
        sources.verify(index, self.archive, self.ledger)

    def test_full_mapping_and_integrity(self):
        index, objects = self.build()
        self.assertEqual(len(index["records"]), 178)
        self.assertEqual(len({r["sha256"] for r in index["records"] if "/sources/" in r["path"]}), 143)
        self.write_archive(index, objects)
        (self.archive / "objects" / index["records"][0]["sha256"]).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            sources.verify(index, self.archive, self.ledger)

    def test_changed_or_empty_stage_is_rejected(self):
        for content in (b"changed", b""):
            (self.stage / "duty.txt").write_bytes(content)
            with self.subTest(content=content), self.assertRaises(ValueError):
                self.build()

    def test_missing_required_and_failed_fetch_never_pinned(self):
        self.entries[0] = {"request_id": "duty", "status": "unavailable", "reason": "fetch failed", "follow_up": "retry"}
        self.write_stage()
        index, objects = self.build()
        (self.archive / "objects").mkdir()
        for key, data in objects.items():
            (self.archive / "objects" / key).write_bytes(data)
        with self.assertRaisesRegex(ValueError, "required authority unavailable"):
            sources.verify(index, self.archive, self.ledger)
        self.entries[0]["sha256"] = "0" * 64
        self.write_stage()
        with self.assertRaisesRegex(ValueError, "cannot be pinned"):
            self.build()

    def test_unsafe_path_and_alias_conflict(self):
        self.entries[0]["path"] = "../escape"
        self.write_stage()
        with self.assertRaisesRegex(ValueError, "unsafe path"):
            self.build()
        self.entries[0]["path"] = "duty.txt"
        second = dict(self.entries[0], request_id="future", path="other.txt", sha256=sources.digest(b"other"))
        (self.stage / "other.txt").write_bytes(b"other")
        self.entries[1] = second
        self.write_stage()
        with self.assertRaisesRegex(ValueError, "conflicting alias"):
            self.build()

    def test_manifest_mapping_is_checked(self):
        index, objects = self.build()
        self.write_archive(index, objects)
        index["records"][0]["source"]["id"] = "different"
        with self.assertRaisesRegex(ValueError, "mappings differ"):
            sources.verify(index, self.archive, self.ledger)

    def test_duplicate_yaml_and_symlink_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate YAML key"):
            sources.load_yaml("id: one\nid: two\n")
        (self.stage / "link.txt").symlink_to(self.stage / "duty.txt")
        self.entries[0]["path"] = "link.txt"
        self.write_stage()
        with self.assertRaisesRegex(ValueError, "symlink"):
            self.build()

    def test_failed_install_rolls_back_only_its_ledger(self):
        staged = self.root / "staged"
        staged.mkdir()
        (staged / "index.json").write_text("original")
        archive, ledger = self.root / "installed", self.root / "acquisition.csv"
        with patch.object(rdd_sources, "rename_noreplace", side_effect=OSError("injected")):
            with self.assertRaisesRegex(OSError, "injected"):
                rdd_sources.install_archive(staged, archive, ledger, b"ledger")
        self.assertFalse(ledger.exists())
        self.assertFalse(archive.exists())
        self.assertEqual((staged / "index.json").read_text(), "original")
        ledger.write_text("prior")
        with self.assertRaises(FileExistsError):
            rdd_sources.install_archive(staged, archive, ledger, b"replacement")
        self.assertEqual(ledger.read_text(), "prior")
        self.assertFalse(archive.exists())
        ledger.unlink()
        archive.mkdir()
        (archive / "prior").write_text("untouched")
        with self.assertRaises(FileExistsError):
            rdd_sources.install_archive(staged, archive, ledger, b"replacement")
        self.assertEqual((archive / "prior").read_text(), "untouched")
        self.assertFalse(ledger.exists())
        (archive / "prior").unlink()
        archive.rmdir()
        rdd_sources.install_archive(staged, archive, ledger, b"new ledger")
        self.assertEqual((archive / "index.json").read_text(), "original")
        self.assertEqual(ledger.read_bytes(), b"new ledger")
        self.assertFalse(staged.exists())

    def test_inventory_reconciles_original_manifests_and_sources(self):
        index, objects = self.build()
        self.write_archive(index, objects)
        rows = [{"repository": "compliance", "path": r["path"], "sha256": r["sha256"]}
                for r in index["records"]]
        rows.extend({"repository": "compliance", "path": r["path"], "sha256": r["sha256"]}
                    for r in index["auxiliary"] if r["path"].endswith("/pack/manifest.yaml"))
        census = self.root / "baseline.json"
        census.write_text(json.dumps({"files": rows}))
        sources.check_baseline_inventory(index, census)
        rows[-1]["sha256"] = "0" * 64
        census.write_text(json.dumps({"files": rows}))
        with self.assertRaisesRegex(ValueError, "manifests differ"):
            sources.check_baseline_inventory(index, census)

    def test_check_without_active_plan(self):
        index, objects = self.build()
        self.write_archive(index, objects)
        (self.archive / "index.json").write_text(json.dumps(index))
        inventory = self.root / "inventory"
        inventory.mkdir()
        rows = [{"repository": "compliance", "path": r["path"], "sha256": r["sha256"]}
                for r in index["records"]]
        rows.extend({"repository": "compliance", "path": r["path"], "sha256": r["sha256"]}
                    for r in index["auxiliary"] if r["path"].endswith("/pack/manifest.yaml"))
        (inventory / "baseline.json").write_text(json.dumps({"files": rows}))
        request_file = inventory / "source-requests.csv"
        request_file.write_text("id,required,category,citation,url,scope\n"
                                "duty,yes,authority,citation,https://example.org,scope\n"
                                "future,no,reference,citation,https://example.org,scope\n")
        acquisition = inventory / "acquisition.csv"
        acquisition.write_bytes(rdd_sources.acquisition(index["requests"]))
        with patch.object(rdd_sources, "ROOT", self.root), patch.object(rdd_sources, "ARCHIVE", self.archive), \
             patch.object(rdd_sources, "LEDGER", request_file), patch.object(rdd_sources, "ACQUISITION", acquisition), \
             patch("sys.argv", ["rdd_sources.py", "--check"]):
            rdd_sources.run()


if __name__ == "__main__":
    unittest.main()
