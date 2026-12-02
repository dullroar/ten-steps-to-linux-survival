---
id: 01-coverage-contract
status: done
depends_on: []
touches:
  - exercises/linux/coverage/check.py
  - exercises/linux/coverage/test_check.py
  - exercises/linux/coverage/README.md
lane: none
gate: python3 exercises/linux/coverage/test_check.py && python3 exercises/linux/check_inventory.py
requirements: [R1, R3]
claimed_by: ""
claimed_at: ""
evidence: "Gate `python3 exercises/linux/coverage/test_check.py && python3 exercises/linux/check_inventory.py` run from the worktree root on 2026-12-01: 44 tests OK (each protected failure case plus a good case, mutation-checked); inventory ok: 283 entries. Contract in exercises/linux/coverage/README.md; 7 groups, 14 catalog columns, 14 kinds, 10 report columns. check_context.py ok. Addendum 2026-12-01: decorated-prompt false positive on grep -R output (Step04.md 273, 276, 278) fixed; candidates diff for all seven groups removed only those 3 lines; 45 tests OK; audit start ok. Addendum 2 2026-12-01: key-only actions (no word token) now relate by the literal action text; only row affected in the seven shards: C-Step06-033 (vi key $); 46 tests OK; audit all ok."
---

# Define how a printed example earns a passing result

Read the inventory, its checker and the @source, @script and @replace paths in verify.py. Keep the legacy system intact. Implement the coverage check described in R1, with commands `audit GROUP|all` and `results GROUP|all REPORT`. Write the shared TSV/report contract and one worked example. Define the seven group names and source partitions in plan.md. The audit command runs on the host, where Git history is available. The results command must also work in the image with baked current sources and inventory files alone.

Test on temporary synthetic chapters. Require detection of a missing fence, missing inline Try it or variation, missing row in a mixed command/output block, duplicate ID, stale source locator, falsely excluded Linux command, missing result, wrong error, unrelated command, and a passing row that ran zero assertions. Also test a genuine platform exclusion and output-only row. Enumerate candidate input from source independently of case discovery. A machine cannot infer every prose instruction. Define what each audit author must read and what the final reviewer must check.

## Resume notes

Record the last verified result and the next action here if interrupted.
