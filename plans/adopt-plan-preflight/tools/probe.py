"""Probes of an installed plan checker. Standard library only.

The parent verifier imports this file. The renderer also copies it into each child seed.
"""
from __future__ import annotations

import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CHECKER = "scripts/plan_preflight.py"
TESTS = "tests/test_plan_preflight.py"
FIXTURES = "tests/fixtures/plan_preflight"
# name, expected exit, text that must be in the output (the steps and the witness gate)
CASES = (
    ("clean", 0, ()),
    ("latent-overlap", 1, ("s2 and s3", "gate of s2")),
    ("latent-lane", 1, ("s2 and s3", "gate of s4")),
)


class ProbeError(RuntimeError):
    pass


def clean_env() -> dict[str, str]:
    """Remove agent commands and Git variables, so that a probe cannot start a real agent."""
    drop = ("AGENT_CMD", "LOCAL_AGENT_CMD", "GIT_", "RALPH_", "PYTHON", "MAX_")
    env = {k: v for k, v in os.environ.items() if not k.startswith(drop)}
    env.update(PYTHONDONTWRITEBYTECODE="1", GIT_TERMINAL_PROMPT="0",
               GIT_AUTHOR_NAME="probe", GIT_AUTHOR_EMAIL="probe@example.invalid",
               GIT_COMMITTER_NAME="probe", GIT_COMMITTER_EMAIL="probe@example.invalid")
    return env


def run(args: list[str], cwd: Path, env: dict[str, str] | None = None) -> tuple[int, str]:
    proc = subprocess.run(args, cwd=cwd, env=env or clean_env(), stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300, check=False)
    return proc.returncode, proc.stdout.decode("utf-8", "replace")


def ci_invokes(workflows: list[str]) -> bool:
    """True if a workflow line that is not a comment runs the checker on all plans."""
    return any(f"{CHECKER} --all" in line.split("#")[0] for text in workflows for line in text.splitlines())


def cli_probes(tree: Path) -> dict[str, int]:
    """Run the upstream tests, the three fixtures and the real plans in a checkout."""
    results = {}
    code, out = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests",
                     "-p", "test_plan_preflight.py"], tree)
    if code != 0 or "Ran 0 tests" in out:
        raise ProbeError(f"upstream checker tests failed (exit {code})\n{out[-2000:]}")
    results["unittest"] = code
    for name, expected, texts in CASES:
        code, out = run([sys.executable, "-B", CHECKER, f"{FIXTURES}/{name}"], tree)
        if code != expected or any(text not in out for text in texts):
            raise ProbeError(f"fixture {name}: expected exit {expected} with {texts}, got {code}\n{out}")
        results[name] = code
    code, out = run([sys.executable, "-B", CHECKER, "--all"], tree)
    if code != 0:
        raise ProbeError(f"the repository plans fail the checker (exit {code})\n{out}")
    results["all"] = code
    return results


def driver_probes(tree: Path, runner: Path) -> dict[str, int]:
    """Start the driver on scratch plans. Return the count of worker launches for each fixture."""
    launches = {}
    for name, expected, _ in CASES:
        with tempfile.TemporaryDirectory(prefix="preflight-probe-") as tmp:
            base = Path(tmp).resolve()
            repo, counter, fake = base / "scratch", base / "launches", base / "fake.sh"
            (repo / "scripts").mkdir(parents=True)
            shutil.copy(tree / CHECKER, repo / CHECKER)
            plan = repo / "plans" / "probe"
            shutil.copytree(tree / FIXTURES / name, plan)
            (plan / "loop.yaml").write_text("max_attempts: 1\n", encoding="utf-8")
            fake.write_text(f"echo launch >> {shlex.quote(str(counter))}\n", encoding="utf-8")
            env = clean_env()
            env.update(RALPH_WORK=str(base / "work"), AGENT_CMD=f"bash {shlex.quote(str(fake))}",
                       MAX_ATTEMPTS="1")
            for args in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-q", "-m", "probe"]):
                code, out = run(["git", *args], repo, env)
                if code != 0:
                    raise ProbeError(f"cannot make the scratch repository: {out}")
            code, out = run(["bash", str(runner), "--repo", str(repo), "--plan", "probe",
                             "--agent", "claude", "--max-iterations", "1"], repo, env)
            count = len(counter.read_text().splitlines()) if counter.is_file() else 0
            invoked = "preflight:" in out and "NOT CHECKED" not in out
            if not invoked or (expected == 0 and count < 1) or (expected == 1 and (count or code == 0)):
                raise ProbeError(f"driver probe {name}: exit {code}, {count} launches\n{out[-2000:]}")
            launches[name] = count
    return launches
