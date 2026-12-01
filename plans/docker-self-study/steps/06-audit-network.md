---
id: 06-audit-network
status: pending
depends_on: [01-coverage-contract]
touches:
  - exercises/linux/coverage/catalog/network.tsv
lane: none
gate: python3 exercises/linux/coverage/check.py audit network
requirements: [R1, R3]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Inventory the reader actions in Step07.md

Read `Step07.md` at the planning baseline and the current sources. Apply the contract in `exercises/linux/coverage/README.md`. Read each section including tables and prose. Trace ping, traceroute/tracepath, DNS, whois, permission denial, browsing, file transfer, mail, SSH, SCP, rsync and interface examples. Audit commands previously marked reference, including smbclient on Linux. List the real client, protocol, endpoint and success/error signals for each.

Write one catalog shard. For each runnable action record the printed sequence, reader-visible setup, tools/services, expected effect or error, and which existing case actually proves it. List gaps, dependencies and difficult cases explicitly. Record an explanation for each exclusion. Run the audit gate and include counts by disposition and one difficult row in evidence. This gate proves an inventory exists. Execution evidence belongs to the lab steps.

## Resume notes

Record the last verified result and the next action here if interrupted.
