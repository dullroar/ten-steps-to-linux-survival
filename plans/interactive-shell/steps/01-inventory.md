---
id: 01-inventory
status: done
depends_on: []
touches:
  - exercises/linux/inventory.tsv
  - exercises/linux/check_inventory.py
lane: none
gate: python3 exercises/linux/check_inventory.py
requirements: [R1, R2]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:37:59Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Map each worked example to its source

Start at book commit `8fa3620`. Read the Makefile input lists and chapter headings. Inventory prompt/output blocks, key-by-key sessions, scripts, screenshot-like demonstrations and teaching images across Step-1, 00–10 and the appendices. Compare Slides and samples/setup for drift. Record a stable ID, source and heading, purpose, fixture, observable result and owning chapter. Mark narrative, reference, artwork, slide duplicates and intentionally failing examples with reasons. Map every worked block to an exercise or a justified shared exercise. Give exceptions to interactive coverage per item.

Make the checker independently enumerate source blocks from the baseline and detect missing or duplicate IDs, unknown sources and unclassified examples. Test a deliberately omitted entry in a temporary copy. Record discovered defects, including the Step04 introduction's file/find mix-up and shell-glob versus regex explanation. The Merv photos and license badge serve other purposes.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
