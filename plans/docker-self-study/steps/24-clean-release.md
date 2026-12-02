---
id: 24-clean-release
status: done
depends_on: [23-reader-editions]
touches:
  - exercises/linux/container-verification.md
lane: none
gate: python3 scripts/check_context.py && python3 exercises/linux/check_inventory.py && python3 exercises/linux/coverage/check.py audit all && bash exercises/linux/env/docker.sh smoke && bash exercises/linux/env/docker.sh test && bash exercises/linux/env/docker.sh check all && python3 course/check.py all && python3 course/publishing/check_editions.py && python3 exercises/linux/check_book.py
requirements: [R1, R2, R3, R4, R5, R6]
claimed_by: ""
claimed_at: ""
evidence: "2026-12-02. Gate (literal): python3 scripts/check_context.py && python3 exercises/linux/check_inventory.py && python3 exercises/linux/coverage/check.py audit all && bash exercises/linux/env/docker.sh smoke && bash exercises/linux/env/docker.sh test && bash exercises/linux/env/docker.sh check all && python3 course/check.py all && python3 course/publishing/check_editions.py && python3 exercises/linux/check_book.py. Input revision f673dd988fa0f7bc2c9a7ed25234e37ac312a338 (b30be8b an ancestor). Retry runs on that revision: new scratch clone with empty learner home and plan worktree concurrently, exit 0 and exit 0, 777 s each; scratch clone alone, exit 0, 776 s. The gate ran on f673dd9; only the record and this step file changed afterwards. First pass (revision 5b26590): scratch and driver both exit 0 (793 s); the record commit 0acd443 run had one failure (flaky admin reboot assertion, now repaired). Images: tsl-reader:ba4619c2e7b9bb96 (sha256:a51bcb997f2651a4592a067459cdcd73a5941d93f7403c446de5e87ea475ddb4), tsl-lab-admin:70ce4485b44e69e7, base ubuntu:24.04@sha256:562111b88caa79c71391c0c4d3c2114a7d5c35915c20561fd893cb1e07929e6b. Counts: 1158 catalog rows (start 106, files 386, search 190, editor 151, network 109, operations 95, admin 121); 1100 bound rows passed; 41 intended errors; 58 rows with no action (artwork 2, narrative 15, platform-excluded 8, glossary 2, host-bootstrap 2, output 29); 102 guide units; 28 curriculum modules. Capstone from a fresh session as published, both passes: 20 of 20 (passing 16). Reader walkthrough (first pass) and re-observations of lab reset, the curriculum PDF identifiers, reboot/shutdown and the capstone (second pass) all matched the printed text. Six artifacts at f673dd9: PDFs 223/260/36 pages, 823715/558166/133871 bytes; EPUBs 423478/366256/189026 bytes. Not verified: EPUB validity (no epubcheck), real e-reader layout, the GitHub clone and releases route."
---

# Verify the finished course from a clean checkout

Clone the merged step input locally to scratch with full history and an empty learner home. Run the gate there as well as the driver gate. Follow only the directions available to a PDF/EPUB reader. Start, select a lesson, cause and diagnose an intended error, complete a PTY lesson, access a local network peer and repeat the capstone after reset. Confirm the core replay works with external networking disabled after the images are built. Verify the six tracked downloads and their cross-references. Check the scratch tree for unexpected changes. Remove only this run's resources.

Record the input revision, exact commands, image ID(s), versions, stable counts and exclusions, expected and observed failures, capstone output, six artifact paths and navigation observations. Write a brief result per requirement. Keep verbose logs outside the checkout. A missing prerequisite, unexecuted row or unavailable format is incomplete. If an integration defect needs product edits, return it to the responsible step and retry this gate on the repaired merge.

## Resume notes

Last result 2026-12-02: done. The first pass (revision 5b26590) was blocked by three findings; they were repaired (acd2e94, 2bef9d1 and 3900f4e, f673dd9) and the retry on revision f673dd988fa0f7bc2c9a7ed25234e37ac312a338 passed. Nothing is open. Details, counts, image IDs and per-requirement results: `exercises/linux/container-verification.md`, section "Clean release verification".
