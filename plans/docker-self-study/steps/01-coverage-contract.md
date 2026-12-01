---
id: 01-coverage-contract
status: pending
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
evidence: ""
---

# Define how a printed example earns a passing result

Read the inventory, its checker and the @source, @script and @replace paths in verify.py. Keep the legacy system intact. Implement the coverage check described in R1, with commands `audit GROUP|all` and `results GROUP|all REPORT`. Write the shared TSV/report contract and one worked example. Define the seven group names and source partitions in plan.md. The audit command runs on the host, where Git history is available. The results command must also work in the image with baked current sources and inventory files alone.

Test on temporary synthetic chapters. Require detection of a missing fence, missing inline Try it or variation, missing row in a mixed command/output block, duplicate ID, stale source locator, falsely excluded Linux command, missing result, wrong error, unrelated command, and a passing row that ran zero assertions. Also test a genuine platform exclusion and output-only row. Enumerate candidate input from source independently of case discovery. A machine cannot infer every prose instruction. Define what each audit author must read and what the final reviewer must check.

## Resume notes

Record the last verified result and the next action here if interrupted.
