# Verification

Compared baseline `57662843f9aa9b9af83920a129f60ac3d4e361ab` and guidance candidate `afab15096629a39ff9ce87090a2b18f36c15766b` in clean detached local clones. The timed static and synthetic-test gate included plan preflight, context, plan unittest discovery, course self-tests, course `all`, the inventory checker, workspace harness, coverage self-tests, coverage audit `all`, and verifier self-tests. One uncounted warmup ran on each side. Pair 2 reversed the order. Each run used the same Python 3.12.3 and local Linux WSL2 environment.

| Pair | Baseline | Candidate |
| --- | ---: | ---: |
| 1 | 3.39 s | 3.26 s |
| 2 | 3.31 s | 3.25 s |
| 3 | 3.36 s | 3.27 s |
| Median | 3.36 s | 3.26 s |

All three measured pairs were faster. The baseline range was 3.31 to 3.39 seconds and the candidate range was 3.25 to 3.27 seconds. The warmups both took 3.47 seconds. These samples describe this local setup.

All 127 static and synthetic unittest IDs matched. All 23 preflight subtests matched after normalizing the detached checkout paths. The workspace harness, course check, 283-entry inventory and 1,158-row coverage audit passed with the same named outcomes. [Assertion ownership](assertions.md) identifies the existing checks and temporary TSV boundaries. The inventory call trace counted 75 to 25 Git reads and five to three TSV parses. Both independently written negative TSVs still run. A separate scratch patch removed only the duplicate-ID check. The inventory command exited 1 with `self-test: duplicate id was not detected`.

## Publishing verification

| Command | Baseline | Candidate |
| --- | ---: | ---: |
| Companion edition checker | 21.85 s | 21.11 s |
| Companion edition checker self-tests | 22.79 s | 22.85 s |
| Book edition checker | 22.39 s | 22.82 s |

The companion check matched the six shipped artifacts and verified distinct rebuild dependencies. All 12 edition self-tests passed, with expected failure messages from the damaged copies. The book check built all five formats, matched the generated README, and verified the same 14 chapter headings, 87 Try it examples, 63 Check lines and output references. The tracked reader inputs and artifacts remained byte-identical. Publishing ran separately from the static timing pairs with the existing TeX Live 2026, Pandoc 3.1.3 and Poppler installation. The figures are one run per side for each publishing command.

The existing preflight workflow runs on push and pull request. Its checkout pin, permissions, events and named job are identical. The exact PR candidate and archive revision require successful hosted preflight. Live machine replay, Docker labs, optional Kindle generation and vendored reveal.js upstream tests were outside these comparisons. Their check paths and inputs remained in place.

## Hosted implementation candidate

[PR #18](https://github.com/dullroar/ten-steps-to-linux-survival/pull/18) had base `57662843f9aa9b9af83920a129f60ac3d4e361ab`, implementation head `1fae68e09b47e84b4db850b305e781b010bc26f5` and synthetic candidate `f03fcecc29f8aa3ea234eecd5c7e1b233a3260e0`. The candidate had the recorded base and head parents and its tree matched the head tree.

- `.github/workflows/plan-preflight.yml` attempt 1 completed with `preflight` (success). The job log confirms checkout `f03fcecc29f8aa3ea234eecd5c7e1b233a3260e0`. [Actions run](https://github.com/dullroar/ten-steps-to-linux-survival/actions/runs/49043122770)

The archive update requires an independent exact-head run before merge. The PR keeps that final hosted result and merge record.
