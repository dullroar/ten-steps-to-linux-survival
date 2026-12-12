# Assertion ownership for inventory snapshot

No assertion or test was removed. The change shares source setup only. The existing command and negative controls retain their own row inputs and checks.

| Existing assertion or control | Invariant and fixture boundary | Retained owner and consuming gates | Evidence |
| --- | --- | --- | --- |
| `check(TSV)` source IDs, lines, kinds, owners, exercise links and completeness | Real current inventory TSV against the 25 files at historical commit `8fa3620` | `check`; `python3 exercises/linux/check_inventory.py`, documented container verification | Both versions exit 0 with identical full output `inventory ok: 283 entries` |
| `self_test`: first row removed | Missing source entry must fail; separately written and parsed temporary TSV | `self_test` calls `check` on its own copy; same inventory command | Both versions report `missing entry for Step-1-i01 (Step-1.md line 2)` in independent changed-input check |
| `self_test`: first row duplicated | Duplicate ID must fail; independently rewritten and parsed temporary TSV | `self_test` calls `check` on its own copy; same inventory command | Both versions report `line 285: duplicate id Step-1-i01` in independent changed-input check |
| `check(path)` missing path | Missing input reports an error; no persistent cache | `check` public caller; same inventory command | Both report `inventory file is missing`; scratch file was removed between calls |

The source block snapshot is reused only during a single `main` call. The two negative files are parsed separately after each write. Calling `check(path)` or `self_test()` without the optional arguments still constructs fresh inputs. The implementation does not share mutable rows between real and negative checks. It leaves exercise-ID set construction unchanged: moving it before row validation could change malformed-row failures.

Course unit and curriculum assertions, publishing edition assertions, coverage audit/results, workspace controls, local metadata checks and plan-preflight protect different inputs or boundaries. They remain separate; no equivalent assertion removal was established. Localized and platform-specific labs and vendored reveal.js remain independent. Full gate, edition builds and machine replay evidence remain the responsibility of final verification; sharing the baseline blocks does not replace any of them.
