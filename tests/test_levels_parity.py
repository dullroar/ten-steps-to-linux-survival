#!/usr/bin/env python3
"""Check that test-levels.toml agrees with the hosted workflow.

Run me when: you change test-levels.toml or a workflow in .github/workflows/.

Standard library only. It does not import runner code.
Known differences between the workflow and the full level (each is allowed):
  1. The full level has more commands than the workflow: the lab replay (Docker), the
     exercise inventory and the course check run on a machine, not in hosted CI.
  2. A workflow command that runs only in hosted CI must be in `ci_only`.
Every other workflow command must be a command of the full level.
"""
import re
import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DECLARATION = ROOT / "test-levels.toml"


def workflow_commands(text):
    """Return the one-line `run:` commands of a workflow."""
    return [m.group(1).strip() for m in re.finditer(r"^\s*(?:-\s+)?run:\s*(\S.*)$", text, re.M)]


def differences(declaration, workflow_text):
    """Return a list of problems. Empty means the declaration and the workflow agree."""
    problems = []
    level = declaration.get("levels", {}).get("full")
    if not isinstance(level, dict):
        return ["levels.full is missing"]
    commands = level.get("commands")
    if not isinstance(commands, list) or not commands:
        return ["levels.full.commands is missing or empty"]
    if "regression" in declaration.get("levels", {}):
        problems.append("levels.regression must not be declared")
    if "ids" in level:
        problems.append("levels.full.ids must not be set")
    ci_only = set(level.get("ci_only", []))
    for command in workflow_commands(workflow_text):
        if command not in commands and command not in ci_only:
            problems.append(f"workflow command is not in the full level: {command}")
    for command in ci_only:
        if command in commands:
            problems.append(f"ci_only command also runs in the full level: {command}")
    return problems


class Parity(unittest.TestCase):
    def setUp(self):
        self.declaration = tomllib.loads(DECLARATION.read_text(encoding="utf-8"))
        self.level = self.declaration["levels"]["full"]
        self.workflow = ""
        if "ci_workflow" in self.level:
            self.workflow = (ROOT / self.level["ci_workflow"]).read_text(encoding="utf-8")

    def test_declaration_and_workflow_agree(self):
        self.assertEqual(differences(self.declaration, self.workflow), [])

    def test_workflow_has_commands(self):
        self.assertTrue(workflow_commands(self.workflow))

    def test_changed_workflow_command_is_found(self):
        changed = self.workflow.replace("plan_preflight.py --all", "plan_preflight.py --none")
        self.assertNotEqual(changed, self.workflow)
        self.assertTrue(differences(self.declaration, changed))

    def test_changed_declaration_is_found(self):
        commands = [c.replace("--all", "--none") for c in self.level["commands"]]
        changed = {"levels": {"full": {**self.level, "commands": commands}}}
        self.assertTrue(differences(changed, self.workflow))

    def test_regression_level_is_found(self):
        changed = {"levels": {"full": self.level, "regression": {"commands": ["true"]}}}
        self.assertTrue(differences(changed, self.workflow))


if __name__ == "__main__":
    sys.exit(0 if unittest.main(exit=False).result.wasSuccessful() else 1)
