#!/usr/bin/env python3
"""The actions and gates of the child plan adopt-plan-preflight. Standard library only.

Run it from the top of the target checkout. The verify actions need RALPH_RUNNER (the tested driver).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe  # noqa: E402

PLAN = Path("plans/adopt-plan-preflight")
DOC = Path("docs/plan-preflight.md")
DOC_TEXT = """# Plan preflight

Run the checker before the first run of a plan and after each change of its steps.

```bash
python3 scripts/plan_preflight.py plans/<plan>
```

CI runs `python3 scripts/plan_preflight.py --all`. Exit 0 is a pass. Exit 1 is a conflict.
"""
ROUTED_DOC_HEAD = '---\ngist: "Read when: you run or change the plan preflight checker of this repository."\n---\n\n'
WORKFLOW_TEXT = """name: plan-preflight
on: [pull_request, push]
permissions:
  contents: read
jobs:
  preflight:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4.4.0
        with:
          persist-credentials: false
      - run: python3 scripts/plan_preflight.py --all
"""


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _body(text: str) -> list[str]:
    """Lines without comments and blank lines. Tabs are not valid YAML indentation."""
    lines = (line.split(" #")[0].rstrip() for line in text.splitlines())
    return [line for line in lines if line.strip() and not line.lstrip().startswith("#")]


def _block(lines: list[str], index: int) -> list[str]:
    """The lines that are indented deeper than the line at `index`."""
    base, found = _indent(lines[index]), []
    for line in lines[index + 1:]:
        if _indent(line) <= base:
            break
        found.append(line)
    return found


def workflow_triggers(text: str) -> dict[str, list[str]]:
    """The events of `on:`, each with the lines of its filter block. Stdlib only, so the parser is simple."""
    lines = _body(text)
    for index, line in enumerate(lines):
        match = re.fullmatch(r"""["']?on["']?:\s*(.*)""", line) if _indent(line) == 0 else None
        if not match:
            continue
        inline = match.group(1).strip()
        if inline:
            names = inline.strip("[]").split(",") if inline.startswith("[") else [inline]
            return {name.strip().strip("\"'"): [] for name in names if name.strip()}
        block = _block(lines, index)
        if not block:
            return {}
        top = min(_indent(item) for item in block)
        events: dict[str, list[str]] = {}
        current = ""
        for item in block:
            stripped = item.strip()
            if _indent(item) == top:
                current = re.sub(r"^-\s*", "", stripped).split(":")[0].strip("\"'")
                events[current] = []
            elif current:
                events[current].append(stripped)
        return events
    return {}


def workflow_writes(text: str) -> bool:
    """True if any `permissions` setting of the workflow, at any level, grants write access."""
    lines = _body(text)
    for index, line in enumerate(lines):
        match = re.fullmatch(r"\s*permissions:\s*(.*)", line)
        if not match:
            continue
        if match.group(1).strip() == "write-all" or re.search(r"\bwrite\b", match.group(1)):
            return True
        if not match.group(1).strip() and any(re.fullmatch(r"\s*[\w-]+:\s*write", item)
                                              for item in _block(lines, index)):
            return True
    return False


def workflow_qualifies(text: str) -> bool:
    """True if the workflow runs on pull requests (or on every push) and needs no write permission.

    A filter on `paths` can skip the run, so it disqualifies the event. A filter on `branches`
    disqualifies `push` only.
    """
    if workflow_writes(text):
        return False
    events = workflow_triggers(text)

    def has(event: str, *filters: str) -> bool:
        return event in events and not any(item.split(":")[0] in filters for item in events[event])

    return has("pull_request", "paths", "paths-ignore") or has("push", "paths", "paths-ignore", "branches",
                                                              "branches-ignore", "tags")


def fail(message: str):
    raise SystemExit(f"child: {message}")


def target() -> dict:
    return json.loads((PLAN / "reference/target.json").read_text(encoding="utf-8"))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""


def indexes() -> None:
    if Path("scripts/build_indexes.py").is_file():
        subprocess.run([sys.executable, "scripts/build_indexes.py"], check=True)


def routed_builder() -> str:
    """The index builder of the routed-docs layout, or an empty string for any other layout."""
    return target().get("routed", {}).get("builder", "")


def routed_gist_ok(text: str) -> bool:
    """True if the text starts with front matter that has the line `gist: "Read when: ..."`."""
    if not text.startswith("---\n") or "\n---" not in text[4:]:
        return False
    block = text[4:text.find("\n---", 4)]
    return any(re.fullmatch(r"gist:\s*([\"']?)Read when: \S.*\1", line.strip()) for line in block.splitlines())


def record(name: str, data: dict) -> None:
    path = PLAN / "records" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def audit_facts() -> dict:
    info = target()
    base = info["base_sha"]
    if subprocess.run(["git", "merge-base", "--is-ancestor", base, "HEAD"]).returncode != 0:
        fail("HEAD does not descend from the pinned base")
    for path in info["workflows"]:
        if not Path(path).is_file():
            fail(f"a workflow of the pinned base is missing: {path}")
    before = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{base}:{probe.CHECKER}"],
                            capture_output=True, text=True).stdout.strip() or None
    if before != info["checker_before"]:
        fail("the checker at the base differs from the audit of the parent")
    return {"pin": info["pin"], "base_sha": base, "checker_before": before, "workflows": info["workflows"],
            "project_check": "scripts/check_context.py" if info["context_check"] else "none"}


def check_install() -> None:
    for path, entry in target()["payload"].items():
        if digest(Path(path)) != entry["sha256"]:
            fail(f"digest mismatch: {path}")
    extra = {p.as_posix() for p in Path(probe.FIXTURES).rglob("*") if p.is_file()} - set(target()["payload"])
    if extra:
        fail(f"files that are not in the pin: {sorted(extra)}")
    probe.cli_probes(Path.cwd())


def install() -> None:
    for path, entry in target()["payload"].items():
        source = PLAN / entry["stored"]
        if digest(source) != entry["sha256"]:
            fail(f"digest mismatch in the seed payload: {entry['stored']}")
        dest = Path(path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(source.read_bytes())
    indexes()


def integrate() -> None:
    """Only for a target without a workflow. Add a focused job and the document."""
    path = Path(target()["workflow"])
    if target()["workflows"]:
        fail("this target has a workflow: the step needs an agent")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(WORKFLOW_TEXT, encoding="utf-8")
    DOC.parent.mkdir(parents=True, exist_ok=True)
    builder = routed_builder()
    DOC.write_text(ROUTED_DOC_HEAD + DOC_TEXT if builder else DOC_TEXT, encoding="utf-8")
    indexes()
    if builder:
        # Write mode: the builder adds the document to the routed index.
        subprocess.run([sys.executable, builder], check=True)


def check_integrate() -> None:
    info = target()
    workflow = Path(info["workflow"])
    if not workflow.is_file() or not probe.ci_invokes([workflow.read_text(encoding="utf-8")]):
        fail(f"CI does not run the checker in {workflow}")
    if not workflow_qualifies(workflow.read_text(encoding="utf-8")):
        fail(f"{workflow} does not run on pull requests, or it has write permission: "
             "put the checker in a read-only workflow that runs on pull_request")
    for path in info["workflows"]:
        if not Path(path).is_file():
            fail(f"an existing workflow was removed: {path}")
    if not DOC.is_file() or "scripts/plan_preflight.py plans/" not in DOC.read_text(encoding="utf-8"):
        fail(f"{DOC} does not give the per-plan command")
    builder = routed_builder()
    if builder:
        if not routed_gist_ok(DOC.read_text(encoding="utf-8")):
            fail(f'{DOC} needs front matter with the line gist: "Read when: ..."')
        if subprocess.run([sys.executable, builder, "--check"]).returncode != 0:
            fail(f"{builder} --check fails: rebuild the routed index with {builder}")
    for config in info.get("lint", {}).get("configs", []):
        text = Path(config).read_text(encoding="utf-8") if Path(config).is_file() else ""
        if probe.CHECKER not in text or probe.TESTS not in text:
            fail(f"{config} does not exclude {probe.CHECKER} and {probe.TESTS} from the linter")


def lint_results() -> dict[str, int]:
    """Run the lint commands that CI of the target runs. A failure or a missing tool fails the step."""
    results = {}
    lint = target().get("lint", {})
    commands = list(lint.get("commands", []))
    if "ruff" in lint.get("tools", []):
        # CI can run ruff inside a wrapper script. Lint the two vendored files directly: --force-exclude
        # makes ruff apply the exclude list to named files, so a pass proves the exclusion.
        files = f"{probe.CHECKER} {probe.TESTS}"
        commands += [f"ruff check --force-exclude {files}", f"ruff format --check --force-exclude {files}"]
    for command in commands:
        args = shlex.split(command)
        if args[0] == "ruff" and not shutil.which("ruff") and shutil.which("uvx"):
            args = ["uvx", *args]
        if args[0] in ("python", "python3"):
            args[0] = sys.executable
        try:
            code, out = probe.run(args, Path.cwd(), dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        except FileNotFoundError:
            fail(f"lint tool not found: {args[0]} (install it, then run the step again)")
        if code != 0:
            fail(f"the lint command of the target fails (exit {code}): {command}\n{out[-2000:]}")
        results[command] = code
    return results


def verify_facts() -> dict:
    runner = os.environ.get("RALPH_RUNNER")
    if not runner or not Path(runner).is_file():
        fail("set RALPH_RUNNER to the tested driver (fanout --child-env RALPH_RUNNER)")
    check_install()
    check_integrate()
    return {"pin": target()["pin"], "cli": probe.cli_probes(Path.cwd()), "lint": lint_results(),
            "driver_launches": probe.driver_probes(Path.cwd(), Path(runner))}


def main(argv: list[str]) -> None:
    action = argv[0] if len(argv) == 1 else ""
    if action == "audit":
        record("audit.json", audit_facts())
        indexes()
    elif action == "check-audit":
        if json.loads((PLAN / "records/audit.json").read_text(encoding="utf-8")) != audit_facts():
            fail("the audit record differs from the checkout")
    elif action == "install":
        install()
    elif action == "check-install":
        check_install()
    elif action == "integrate":
        integrate()
    elif action == "check-integrate":
        check_integrate()
    elif action == "verify":
        facts = verify_facts()
        head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True)
        record("verify.json", dict(facts, target_commit=head.stdout.strip()))
        indexes()
    elif action == "check-verify":
        saved = json.loads((PLAN / "records/verify.json").read_text(encoding="utf-8"))
        commit = saved.pop("target_commit", "")
        if not commit or saved != verify_facts():
            fail("the verification record differs from the observed results")
    else:
        fail("unknown action")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except probe.ProbeError as exc:
        fail(str(exc))
