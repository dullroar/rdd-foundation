"""Run me when: I changed how the context shim reports check results."""
import importlib.util
from pathlib import Path
import unittest


shim_path = Path(__file__).resolve().parents[1] / "scripts" / "check_context.py"
spec = importlib.util.spec_from_file_location("check_context", shim_path)
assert spec is not None and spec.loader is not None
shim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shim)


def check(check_id, status="passed", findings=()):
    return {"check_id": check_id, "status": status, "findings": list(findings)}


class RenderTests(unittest.TestCase):
    def test_success_preserves_group_order(self):
        results = {"checks": [check("plans.graph"), check("context.index-freshness"), check("z.extra")]}
        self.assertEqual(shim.render(results), (["ok   build_indexes.py", "ok   check_plan.py", "ok   z.extra"], False))

    def test_failed_group_lists_findings_from_failed_checks_only(self):
        first = {"severity": "error", "rule_id": "plans.graph.overlap", "path": "steps/a.md",
                 "line": 7, "message": "Choose a dependency"}
        second = {"severity": "warning", "rule_id": "plans.graph.lane", "path": "", "message": "Shared lane"}
        results = {"checks": [check("plans.schema", findings=[first]), check("plans.graph", "failed", [first, second])]}
        self.assertEqual(shim.render(results), ([
            "FAIL check_plan.py",
            "  [error] plans.graph.overlap steps/a.md:7 Choose a dependency",
            "  [warning] plans.graph.lane - Shared lane",
        ], True))

    def test_twenty_line_limit_applies_to_the_whole_group(self):
        finding = {"severity": "error", "rule_id": "plans.graph.overlap", "message": "Overlap"}
        results = {"checks": [check("plans.schema", "failed", [finding] * 17),
                              check("plans.graph", "failed", [finding] * 8)]}
        lines, failed = shim.render(results)
        self.assertTrue(failed)
        self.assertEqual(lines[1:-1], ["  [error] plans.graph.overlap - Overlap"] * 20)
        self.assertEqual(lines[-1], "  ... 5 more "
                         "(run: python3 -m deterministic_controls check --root . --profile ci --format text)")

    def test_ungrouped_failed_check_and_missing_finding_keys(self):
        results = {"checks": [check("extra.unknown", "failed", [{"message": "Missing keys"}])]}
        self.assertEqual(shim.render(results), (["FAIL extra.unknown", "  [-] - - Missing keys"], True))
