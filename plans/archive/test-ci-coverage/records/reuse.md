# Inventory setup reuse

At input `2731fd239ae80ba19dd116bc3a88fc653154b5f2`, the measured inventory command made 75 Git subprocesses and parsed five TSVs. It enumerated the same 25 historical book/slide sources for the real check and each of two controls. The implementation takes one block snapshot per `main` invocation and parses the original TSV once. It parses each newly written negative TSV afresh. No state survives an invocation. Standalone `check(path)`, `self_test()`, `--dump`, exit codes and normal output remain available.

Python-level wrappers around `subprocess.run` and `read_inventory` counted before 75 Git calls and five TSV parses, after 25 and three. These counts exclude Git internals. Both commands produced the exact full output below and exit 0:

```text
inventory ok: 283 entries
```

Ten alternating warm before/after runs on the same checkout and input, `/usr/bin/time` elapsed seconds, before first in each pair:

```text
before 0.20 0.22 0.20 0.20 0.20 0.19 0.20 0.20 0.18 0.20
after  0.09 0.09 0.09 0.08 0.08 0.08 0.08 0.08 0.08 0.08
```

Both implementations were loaded in separate Python modules with the original script path and independently checked a temporary copy: valid, missing first row, duplicated first row, and then missing file. Results matched, including the exact missing-entry and duplicate-ID messages in the assertion map. The same-process repeated calls prove standalone input refresh for these changes. The existing `self_test` still executes both negative controls on every successful normal command. No installation, Docker, live network or lab command was run. Runtime logs and the instrumenting script are outside the checkout.

Other measured repetitions remain: course `all` loads each guide twice and opens it a third time for headings; coverage audit parses the inventory seven times and enumerates current and historical candidates separately; publishing parses and tests edition-specific data. Their invariants and input boundaries are not equivalent to the inventory baseline. No other producer was changed without a separate proof. Full gate timings, live replay, and final metadata/up-to-date checks remain outstanding and must not be inferred from this targeted measurement.
