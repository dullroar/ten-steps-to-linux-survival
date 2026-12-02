#!/usr/bin/env python3
"""Replay of the admin group. Run me when: replay.sh calls it (as root, in the lab container).

Usage: run.py REPORT [SCENARIO ...]
Appends one report row for every row of the scenarios (all of them by default).
Exit status 0 when the replay ran; a row that fails is a `fail` row in the report.
"""
import os
import sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import engine  # noqa: E402

BOOK = os.environ.get("LAB_BOOK", "/book")
HOST_ROWS = {"C-Step10-055", "C-Step10-056"}   # replayed on the host: machines/box/replay-host.sh


def main(argv):
    report = argv[1]
    only = set(argv[2:])
    catalog = engine.load_catalog(BOOK + "/exercises/linux/coverage/catalog/admin.tsv")
    checker = engine.load_check(BOOK)
    runner = engine.Runner(report, catalog, checker, lambda m: print("replay: " + m, file=sys.stderr, flush=True))
    scenarios = engine.load_scenarios(os.path.join(here, "scenarios"))
    for sc in scenarios:
        if only and sc.name.split("/", 1)[1] not in only:
            continue
        runner.run_scenario(sc)
    if not only:
        bound = {i for i, r in catalog.items() if r["kind"] in
                 ("exercise", "error", "script", "keys", "variation", "check")}
        bound -= HOST_ROWS
        missing = sorted(bound - runner.covered)
        print("replay: %d pass, %d fail, %d bound rows without a scenario row" % (
            runner.counts["pass"], runner.counts["fail"], len(missing)), file=sys.stderr)
        if missing:
            print("replay: missing: " + " ".join(missing[:40]) + (" ..." if len(missing) > 40 else ""), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
