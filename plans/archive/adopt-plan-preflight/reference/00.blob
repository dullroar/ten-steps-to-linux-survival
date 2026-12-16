#!/usr/bin/env python3
"""Find latent touch overlaps and shared lanes in repository plans.

Run me when: I wrote or changed a plan, before its first run, and in CI.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from fnmatch import fnmatchcase
from functools import cache
from itertools import combinations
import json
from pathlib import Path
import re
import sys


LIST_KEYS = {"depends_on", "touches"}
STEP_KEYS = {"id", "status", "depends_on", "touches", "lane", "gate"}
FIELD = re.compile(r"([a-zA-Z_][\w-]*)\s*:\s*(.*)")
ITEM = re.compile(r"\s*-\s+(.+)")
WILDCARDS = frozenset("*?[")


@dataclass(frozen=True)
class Step:
    id: str
    status: str
    depends_on: tuple[str, ...]
    touches: tuple[str, ...]
    lane: str
    gate: str

    @property
    def runs_controls(self) -> bool:
        return "check_context.py" in self.gate or "deterministic_controls" in self.gate


@dataclass(frozen=True, order=True)
class Finding:
    a: str
    b: str
    detail: str
    gate: str = ""

    def line(self, plan: Path) -> str:
        pair = f"{self.a} and {self.b} can be ready together"
        if self.gate:
            return (f"{plan}: error: {pair} while the gate of {self.gate} runs the controls; "
                    f"{self.detail}")
        return f"{plan}: note: {pair}, but no controls gate can see them; {self.detail}"


def scalar(text: str) -> str:
    text = text.strip()
    if text.startswith('"'):
        value = json.loads(text)
        if not isinstance(value, str):
            raise ValueError("expected a string")
        return value
    if text.startswith("'"):
        if not text.endswith("'") or len(text) == 1:
            raise ValueError("unclosed single quote")
        return text[1:-1].replace("''", "'")
    return text


def inline_list(text: str) -> list[str]:
    """Split a single-line list without splitting commas in quotes or globs."""
    if not text.startswith("[") or not text.endswith("]"):
        raise ValueError("expected a bracketed list")
    text = text[1:-1]
    items: list[str] = []
    start = i = brackets = 0
    quote = ""
    while i < len(text):
        char = text[i]
        if quote:
            if quote == '"' and char == "\\":
                i += 2
                continue
            if char == quote:
                if quote == "'" and text[i + 1:i + 2] == "'":
                    i += 2
                    continue
                quote = ""
        elif char in {"'", '"'} and not text[start:i].strip():
            quote = char
        elif char == "[":
            brackets += 1
        elif char == "]" and brackets:
            brackets -= 1
        elif char == "," and not brackets:
            items.append(scalar(text[start:i]))
            start = i + 1
        i += 1
    if quote:
        raise ValueError("unclosed quote in list")
    if text[start:].strip():
        items.append(scalar(text[start:]))
    if any(not item for item in items):
        raise ValueError("empty list item")
    return items


def parse_step(text: str) -> Step:
    lines = text.splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError("missing step front matter")
    values: dict[str, str | list[str]] = {}
    active = ""
    for line in lines[1:lines.index("---", 1)]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        field = FIELD.fullmatch(line)
        if field:
            active, raw = field.groups()
            if active not in STEP_KEYS:
                continue
            if active in values:
                raise ValueError(f"duplicate field {active}")
            if active in LIST_KEYS:
                values[active] = inline_list(raw.strip()) if raw.strip() else []
            else:
                values[active] = scalar(raw)
            continue
        item = ITEM.fullmatch(line)
        if item and active in LIST_KEYS:
            value = values[active]
            assert isinstance(value, list)
            entry = scalar(item[1])
            if not entry:
                raise ValueError(f"empty list item in {active}")
            value.append(entry)
            continue
        if active in STEP_KEYS:
            raise ValueError(f"unsupported front matter for {active}")

    missing = STEP_KEYS - values.keys()
    if missing:
        raise ValueError(f"missing fields {', '.join(sorted(missing))}")
    strings = [values[key] for key in ("id", "status", "lane", "gate")]
    if any(not isinstance(value, str) for value in strings):
        raise ValueError("id, status, lane and gate must be strings")
    sid, status, lane, gate = strings
    if not sid or not status or not gate:
        raise ValueError("id, status and gate must not be empty")
    if gate in {"|", ">", "|-", ">-", "|+", ">+"}:
        raise ValueError("gate must use a single-line value")
    return Step(sid, status, tuple(values["depends_on"]), tuple(values["touches"]), lane, gate)


def overlaps(a: str, b: str) -> bool:
    """Return a conservative overlap on slash-separated path patterns."""
    left = a.rstrip("/").split("/")
    right = b.rstrip("/").split("/")

    @cache
    def match(i: int, j: int) -> bool:
        if i == len(left):
            return all(part == "**" for part in right[j:])
        if j == len(right):
            return all(part == "**" for part in left[i:])
        x, y = left[i], right[j]
        if x == "**":
            # Match zero segments or absorb one from the other pattern.
            return match(i + 1, j) or match(i, j + 1)
        if y == "**":
            return match(i, j + 1) or match(i + 1, j)
        segments_overlap = (x == y or fnmatchcase(x, y) or fnmatchcase(y, x)
                            or (not WILDCARDS.isdisjoint(x) and not WILDCARDS.isdisjoint(y)))
        return segments_overlap and match(i + 1, j + 1)

    return match(0, 0)


def analyze(steps: dict[str, Step]) -> list[Finding]:
    live = {name: step for name, step in steps.items() if step.status != "done"}
    active: set[str] = set()

    @cache
    def ancestors(name: str) -> frozenset[str]:
        if name in active:
            raise ValueError(f"dependency cycle at {name}")
        active.add(name)
        result: set[str] = set()
        for dep in live[name].depends_on:
            if dep in live:
                result.add(dep)
                result.update(ancestors(dep))
        active.remove(name)
        return frozenset(result)

    names = sorted(live)
    relatives = {name: ancestors(name) for name in names}
    gates = [name for name in names if live[name].runs_controls]

    def ordered(a: str, b: str) -> bool:
        return a in relatives[b] or b in relatives[a]

    found: list[Finding] = []
    for a, b in combinations(names, 2):
        if ordered(a, b):
            continue
        gate = next((g for g in gates if g in (a, b) or (not ordered(g, a) and not ordered(g, b))), "")
        for pa in sorted(set(live[a].touches)):
            for pb in sorted(set(live[b].touches)):
                if overlaps(pa, pb):
                    found.append(Finding(a, b, f"touches overlap '{pa}' / '{pb}'", gate))
        lane = live[a].lane
        if lane and lane != "none" and live[b].lane == lane:
            found.append(Finding(a, b, f"share lane '{lane}'", gate))
    return sorted(found)


def read_plan(path: Path) -> dict[str, Step]:
    directory = path / "steps"
    if not directory.is_dir():
        raise ValueError("expected a plan folder with steps/")
    steps: dict[str, Step] = {}
    for file in sorted(directory.glob("*.md")):
        try:
            step = parse_step(file.read_text(encoding="utf-8"))
            if step.id in steps:
                raise ValueError(f"duplicate step ID {step.id}")
        except (OSError, ValueError) as exc:
            raise ValueError(f"steps/{file.name}: {exc}") from exc
        steps[step.id] = step
    return steps


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plans", nargs="*", type=Path, metavar="PLAN_DIR")
    parser.add_argument("--all", action="store_true", help="check plans/*/ with steps/, except plans/archive/")
    parser.add_argument("--notes", action="store_true", help="show harmless overlaps and shared lanes")
    args = parser.parse_args(argv)
    if args.all == bool(args.plans):
        parser.error("supply either --all or one or more PLAN_DIR arguments")

    try:
        plans = args.plans
        if args.all:
            plans = [path for path in Path("plans").glob("*")
                     if path.name != "archive" and (path / "steps").is_dir()]
        reports = []
        for plan in sorted(set(plans)):
            try:
                reports.append((plan, analyze(read_plan(plan))))
            except ValueError as exc:
                raise ValueError(f"{plan}: {exc}") from exc
    except (OSError, ValueError) as exc:
        print(f"plan_preflight: {exc}", file=sys.stderr)
        return 2

    result = 0
    for plan, findings in reports:
        errors = sum(bool(finding.gate) for finding in findings)
        for finding in findings:
            if finding.gate or args.notes:
                print(finding.line(plan))
            if finding.gate:
                print(f"  fix: add one of them to depends_on of the other, or order both after {finding.gate}")
        print(f"{plan}: {errors} error(s), {len(findings) - errors} note(s)")
        if errors:
            result = 1
    return result


if __name__ == "__main__":
    sys.exit(main())
