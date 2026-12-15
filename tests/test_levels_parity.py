"""Parity test: test-levels.toml against the hosted workflow.

The test uses the standard library only. It does not import runner code.
It checks that the commands of the `full` level match the `run` commands of
the workflow named in `ci_workflow`, after the known differences below.
"""

import re
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CONTROLS_BIN = (
    "controls_bin=$(python3 -c 'from scripts.check_context import pinned, "
    "ensure_environment; print(ensure_environment(*pinned()).parent)') && "
    'PATH="$controls_bin:$PATH" '
)
RUNNER_REPORT = (
    'python3 -c "import io,sys,unittest; s=io.StringIO(); '
    "r=unittest.TextTestRunner(stream=s,verbosity=2).run("
    "unittest.defaultTestLoader.discover('tests', pattern='test*.py')); "
    'sys.stdout.write(s.getvalue()); sys.exit(not r.wasSuccessful())"'
)

# Known differences. Key: the workflow command. Value: the full-level command.
# 1. The hosted job installs the controls into $GITHUB_PATH in an earlier
#    step. A standalone command must put the controls on PATH itself.
# 2. The hosted job writes a report file to $RUNNER_TEMP. The host has none.
# 3. The hosted job runs `unittest discover -s tests`. Its report is not
#    verbose. The full level runs the same discovery (start dir `tests`,
#    pattern `test*.py`) with a buffered verbose report, so that logs of
#    the suite do not break the test IDs.
KNOWN_DIFFERENCES = {
    "python3 -m deterministic_controls check --root . --profile ci --format json"
    ' --report "$RUNNER_TEMP/controls.json"': (
        CONTROLS_BIN
        + "python3 -m deterministic_controls check --root . --profile ci --format json"
    ),
    "python3 -c 'import deterministic_controls'": (
        CONTROLS_BIN + "python3 -c 'import deterministic_controls'"
    ),
    "python3 -m unittest discover -s tests": RUNNER_REPORT,
}


def load_declaration():
    with open(ROOT / "test-levels.toml", "rb") as handle:
        return tomllib.load(handle)


def workflow_commands(text):
    """Return the `run` commands of a workflow, in order.

    This reads the plain layout of the repository workflow: `run: <command>`
    on one line, or `run: |` followed by indented lines.
    """
    commands = []
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        match = re.match(r"^(\s*)(?:- )?run:\s*(.*)$", lines[index])
        index += 1
        if not match:
            continue
        indent, rest = len(match.group(1)), match.group(2).strip()
        if rest in ("|", ">", "|-", ">-"):
            block = []
            while index < len(lines):
                line = lines[index]
                if line.strip() and len(line) - len(line.lstrip()) <= indent:
                    break
                if line.strip():
                    block.append(line.strip())
                index += 1
            commands.extend(block)
        elif rest:
            commands.append(rest)
    return commands


def compare(workflow, full_commands, ci_only):
    """Return a list of differences. An empty list means parity."""
    problems = []
    expected = []
    for command in workflow:
        if any(command.startswith(prefix) for prefix in ci_only):
            continue
        expected.append(KNOWN_DIFFERENCES.get(command, command))
    for command in expected:
        if command not in full_commands:
            problems.append("workflow command missing from full level: " + command)
    for command in full_commands:
        if command not in expected:
            problems.append("full level command not in workflow: " + command)
    for prefix in ci_only:
        if not any(command.startswith(prefix) for command in workflow):
            problems.append("ci_only prefix matches no workflow command: " + prefix)
    return problems


class LevelsParityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.declaration = load_declaration()
        cls.full = cls.declaration["levels"]["full"]
        cls.workflow_text = (ROOT / cls.full["ci_workflow"]).read_text(encoding="utf-8")
        cls.workflow = workflow_commands(cls.workflow_text)

    def test_schema_and_keys(self):
        self.assertEqual(self.declaration["schema_version"], 1)
        for key in ("commands", "ci_workflow", "ci_only", "ids", "timeout_minutes"):
            self.assertIn(key, self.full)
        self.assertGreaterEqual(self.full["timeout_minutes"], 30)

    def test_workflow_has_commands(self):
        self.assertGreaterEqual(len(self.workflow), 5)

    def test_full_level_matches_workflow(self):
        problems = compare(self.workflow, self.full["commands"], self.full["ci_only"])
        self.assertEqual(problems, [])

    def test_known_differences_are_used(self):
        for command in KNOWN_DIFFERENCES:
            self.assertIn(command, self.workflow)
            self.assertIn(KNOWN_DIFFERENCES[command], self.full["commands"])

    def test_ci_only_not_in_commands(self):
        for command in self.full["commands"]:
            for prefix in self.full["ci_only"]:
                self.assertFalse(command.startswith(prefix), command)

    def test_changed_workflow_command_is_found(self):
        changed = [c.replace("--tracked", "--staged") for c in self.workflow]
        problems = compare(changed, self.full["commands"], self.full["ci_only"])
        self.assertTrue(any("--staged" in p for p in problems), problems)
        self.assertTrue(any("--tracked" in p for p in problems), problems)

    def test_new_workflow_command_is_found(self):
        added = self.workflow + ["python3 scripts/new_check.py"]
        problems = compare(added, self.full["commands"], self.full["ci_only"])
        self.assertEqual(problems, ["workflow command missing from full level: python3 scripts/new_check.py"])

    def test_removed_workflow_command_is_found(self):
        removed = [c for c in self.workflow if "plan_preflight" not in c]
        problems = compare(removed, self.full["commands"], self.full["ci_only"])
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("plan_preflight", problems[0])

    def test_escalate_file_paths_exist(self):
        rules = self.declaration["escalate"]
        self.assertGreaterEqual(len(rules), 3)
        for rule in rules:
            self.assertTrue(rule["reason"])
            for path in rule["paths"]:
                if any(char in path for char in "*?["):
                    continue
                self.assertTrue((ROOT / path).is_file(), path)

    def test_regression_level_has_commands(self):
        regression = self.declaration["levels"]["regression"]
        self.assertTrue(regression["commands"])


if __name__ == "__main__":
    unittest.main()
