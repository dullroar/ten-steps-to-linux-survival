"""Exercise the preflight CLI and its static comparison rules.

Run me when: I changed how preflight parses steps or detects latent conflicts.
"""
from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "plan_preflight.py"
FIXTURES = ROOT / "tests" / "fixtures" / "plan_preflight"
sys.path.insert(0, str(SCRIPT.parent))
from plan_preflight import Finding, Step, analyze, overlaps, parse_step


def run(*args: str | Path, cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *(str(arg) for arg in args)],
        cwd=cwd, text=True, capture_output=True, check=False, timeout=30,
    )


class PreflightCliTests(unittest.TestCase):
    def check_fixture(self, name: str, expected: int, *flags: str) -> list[str]:
        path = FIXTURES / name
        result = run(path, *flags)
        self.assertEqual(result.returncode, expected, result.stderr + result.stdout)
        self.assertEqual(result.stderr, "")
        return result.stdout.splitlines()

    def test_clean_and_done_fixtures_pass(self):
        for name in ("clean", "done-steps"):
            with self.subTest(name=name):
                path = FIXTURES / name
                self.assertEqual(self.check_fixture(name, 0), [f"{path}: 0 error(s), 0 note(s)"])

    def test_overlap_fails_with_gate_of_one_member(self):
        path = FIXTURES / "latent-overlap"
        self.assertEqual(self.check_fixture("latent-overlap", 1), [
            f"{path}: error: s2 and s3 can be ready together while the gate of s2 runs the controls; "
            "touches overlap 'docs/issues/**' / 'docs/issues/s3-*.md'",
            "  fix: add one of them to depends_on of the other, or order both after s2",
            f"{path}: 1 error(s), 0 note(s)",
        ])

    def test_lane_fails_with_gate_of_independent_step(self):
        path = FIXTURES / "latent-lane"
        self.assertEqual(self.check_fixture("latent-lane", 1), [
            f"{path}: error: s2 and s3 can be ready together while the gate of s4 runs the controls; "
            "share lane 'integration'",
            "  fix: add one of them to depends_on of the other, or order both after s4",
            f"{path}: 1 error(s), 0 note(s)",
        ])

    def test_note_is_counted_but_visible_only_on_request(self):
        path = FIXTURES / "lane-safe"
        summary = f"{path}: 0 error(s), 1 note(s)"
        self.assertEqual(self.check_fixture("lane-safe", 0), [summary])
        self.assertEqual(self.check_fixture("lane-safe", 0, "--notes"), [
            f"{path}: note: s2 and s3 can be ready together, but no controls gate can see them; "
            "share lane 'integration'",
            summary,
        ])

    def test_all_checks_only_active_folders_with_steps(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            plans = root / "plans"
            shutil.copytree(FIXTURES / "clean", plans / "clean")
            shutil.copytree(FIXTURES / "latent-overlap", plans / "latent-overlap")
            shutil.copytree(FIXTURES / "latent-lane", plans / "archive" / "ignored")
            (plans / "empty-folder").mkdir()
            result = run("--all", cwd=root)
            self.assertEqual(result.returncode, 1, result.stderr)
            clean = f"{Path('plans/clean')}: 0 error(s), 0 note(s)"
            overlap = f"{Path('plans/latent-overlap')}: 1 error(s), 0 note(s)"
            lines = result.stdout.splitlines()
            self.assertIn(clean, lines)
            self.assertIn(overlap, lines)
            self.assertLess(lines.index(clean), lines.index(overlap))
            self.assertNotIn("ignored", result.stdout)
            self.assertNotIn("empty-folder", result.stdout)

    def test_bad_input_exits_two(self):
        for args in ((), ("--all", FIXTURES / "clean"), (FIXTURES / "absent",)):
            with self.subTest(args=args):
                result = run(*args)
                self.assertEqual(result.returncode, 2)
                self.assertIn("error" if not args or args[0] == "--all" else "expected a plan folder",
                              result.stderr)
        with tempfile.TemporaryDirectory() as temp:
            plan = Path(temp)
            steps = plan / "steps"
            steps.mkdir()
            (steps / "missing.md").write_text("# No metadata\n", encoding="utf-8")
            missing = run(plan)
            self.assertEqual(missing.returncode, 2)
            self.assertIn("missing step front matter", missing.stderr)
            (steps / "missing.md").unlink()
            (steps / "unreadable.md").write_bytes(b"\xff")
            unreadable = run(plan)
            self.assertEqual(unreadable.returncode, 2)
            self.assertIn("unreadable.md", unreadable.stderr)


class GraphTests(unittest.TestCase):
    def test_segment_overlap(self):
        cases = (
            ("docs/issues/**", "docs/issues/a-*.md", True),
            ("src/a.py", "src/b.py", False),
            ("src/**", "tests/x.py", False),
            ("src/*/x.py", "src/web/*", True),
            ("**", "src/x.py", True),
            ("data/x.csv", "data/x.csv", True),
            ("docs/**/index.md", "docs/index.md", True),
            ("docs/**/index.md", "docs/one/two/index.md", True),
            ("docs/**/index.md", "docs/one/two/end.md", False),
            ("src/*.py", "src/web/x.py", False),
            ("src/**/a.py", "src/web/**/b.py", False),
            ("src/**/**/a.py", "src/**/a.py", True),
            ("src/[ab].py", "src/a.py", True),
            ("src/[ab].py", "src/c.py", False),
            ("src/[ab].py", "src/[cd].py", True),  # Conservative when both are globs.
            ("src/example.py", "SRC/example.py", False),
        )
        for a, b, expected in cases:
            with self.subTest(a=a, b=b):
                self.assertEqual(overlaps(a, b), expected)
                self.assertEqual(overlaps(b, a), expected)

    def test_block_inline_and_quoted_values_parse_the_same(self):
        block = """---
id: 'sample'
status: "pending"
depends_on:
  - s1
  - 's2'
touches:
  - 'src/[a,b].py'
  - "docs/one,two.md"
lane: integration
gate: 'printf "it''s valid"'
---
# Body
"""
        inline = """---
id: sample
status: pending
depends_on: [s1, "s2"]
touches: [src/[a,b].py, 'docs/one,two.md']
lane: 'integration'
gate: printf "it's valid"
---
"""
        expected = Step("sample", "pending", ("s1", "s2"), ("src/[a,b].py", "docs/one,two.md"),
                        "integration", 'printf "it\'s valid"')
        self.assertEqual(parse_step(block), expected)
        self.assertEqual(parse_step(inline), expected)

    def test_transitively_ordered_pairs_are_ignored(self):
        steps = {
            "s1": Step("s1", "pending", (), ("src/**",), "same", "python3 scripts/check_context.py"),
            "s2": Step("s2", "pending", ("s1",), ("tests/x.py",), "none", "test -s fixture"),
            "s3": Step("s3", "pending", ("s2",), ("src/a.py",), "same", "test -s fixture"),
        }
        self.assertEqual(analyze(steps), [])

    def test_ancestor_of_only_one_member_cannot_witness_a_conflict(self):
        for relation in ("ancestor", "descendant"):
            with self.subTest(relation=relation):
                steps = {
                    "s1": Step("s1", "pending", ("s3",) if relation == "ancestor" else (),
                               ("src/a.py",), "same", "test -s fixture"),
                    "s2": Step("s2", "pending", (), ("src/b.py",), "same", "test -s fixture"),
                    "s3": Step("s3", "pending", ("s1",) if relation == "descendant" else (),
                               ("src/c.py",), "", "python3 scripts/check_context.py"),
                }
                self.assertEqual(analyze(steps), [Finding("s1", "s2", "share lane 'same'")])

    def test_done_or_unknown_dependencies_do_not_connect_live_steps(self):
        steps = {
            "s1": Step("s1", "pending", (), ("src/a.py",), "", "python3 scripts/check_context.py"),
            "s2": Step("s2", "done", ("s1",), ("src/a.py",), "", "test -s fixture"),
            "s3": Step("s3", "pending", ("s2", "missing"), ("src/a.py",), "", "test -s fixture"),
        }
        self.assertEqual(analyze(steps), [Finding("s1", "s3", "touches overlap 'src/a.py' / 'src/a.py'", "s1")])

    def test_dependency_cycle_gets_a_diagnostic(self):
        steps = {
            "s1": Step("s1", "pending", ("s2",), (), "none", "test -s fixture"),
            "s2": Step("s2", "pending", ("s1",), (), "none", "test -s fixture"),
        }
        with self.assertRaisesRegex(ValueError, "dependency cycle"):
            analyze(steps)


if __name__ == "__main__":
    unittest.main()
