---
id: 18-combined-replay
status: done
depends_on: [11-lab-start, 12-lab-files, 13-lab-search, 14-lab-editor, 15-lab-network, 16-lab-operations, 17-lab-admin]
touches:
  - exercises/linux/env/*
  - exercises/linux/labs/*
  - exercises/linux/README.md
  - exercises/linux/container-verification.md
  - exercises/linux/coverage/catalog/*
  - Step*.md
  - Appendices.md
  - Colophon.md
  - exercises/linux/cases/*
lane: none
gate: python3 exercises/linux/coverage/check.py audit all && bash exercises/linux/env/docker.sh smoke && bash exercises/linux/env/docker.sh test && bash exercises/linux/env/docker.sh check all
requirements: [R1, R2, R3]
claimed_by: ""
claimed_at: ""
evidence: "2026-12-02: literal gate (python3 exercises/linux/coverage/check.py audit all && bash exercises/linux/env/docker.sh smoke && bash exercises/linux/env/docker.sh test && bash exercises/linux/env/docker.sh check all) exits 0 (audit ok 1156 rows; smoke PASS; test PASS incl. 15 verifier tests, 91 legacy cases in 12 groups, dispatcher self-test with the reader machine test; check all PASS, 12m55s). check all was then run twice more on the final tree (image tsl-reader:733e64daf32f00df, admin layer tsl-lab-admin:f72ea3aca8268832): PASS, PASS (6m13s, 5m45s); smoke PASS again on the final tree. Totals: 1156 catalog rows, 1100 bound rows replayed and passing, 41 intended errors, 56 rows with no action. Two reader sessions, different order, concurrent (check all vs seven single-group checks admin..start): 1100 rows each, 0 differences in status, assertions, expected and observed status, command, scenario. Live PTY shell: 15 of 15 steps; docker.sh root admin once. Reader machine test (env/reader_machine_test.py, in selftest): before the repair the machine stayed exited with status 129 after sudo reboot; after, running boot 2, re-entry, halt stays down with 130, machine down cleans up. Repairs: network Samba share group (myuser's group is mygroup); setsid restart supervisor; per-user per-checkout default machine name; unknown machine subcommand no longer removes the machine; one peer per name for shell all; stale selftest premise; smoke /home expectation (learner and myuser); Step07 stand-in note (locators moved 4 lines). Review and sample: see exercises/linux/container-verification.md. Addendum 2026-12-02 (lab reset): typing lab reset inside ~/practice printed getcwd/chdir errors because the shell stood in the deleted directory. In the learner interactive shell lab is now a function (env/learner.bashrc) that runs the reset from / and returns the shell to the same directory, else ~/practice; lab.sh reset also starts from / so the script form (bash -c, replay, prepare) prints no error. Smoke now types lab reset on a real PTY from ~/practice, a removed subdirectory and a kept subdirectory (no error text, rc 0, valid pwd, Foo and Invoices rebuilt). Literal gate re-run on the final tree: audit ok, smoke PASS, test PASS, check all PASS (12m54s). Housekeeping: 96 stale tsl-reader and tsl-lab image tags removed (196 to 100 images, 23.7 GB to 20.0 GB reported size), no container, network or volume of the lab left. Host checks: check_inventory ok (283), coverage test_check OK, course test_check OK (50), check_context ok. check_book.py not run (no xelatex here)."
---

# Replay every Linux example from the integrated image

Rebuild from the merged sources. Run at least two independent reader sessions, in different orders, and verify cleanup and stable results. Run all chapter actions and the legacy case suite in the built image. Check for competing service names, shared ports, wrong cwd, stale image selection and lessons that rely on a prior chapter without saying so. Exercise a live interactive shell from the documented entry point. Repair integration defects in shared image setup or lab code.

Review the final book sections against the baseline catalog independently of the group authors. Catch any lost command, invented exclusion or printed snippet that has drifted. Add new current-source obligations to group bindings without deleting baseline obligations. If the catalog missed an original action, add the missing obligation with a source citation, implement its replay, and keep the original catalog rows intact. Repair corresponding chapter or case defects here and rerun the affected suites. Record baseline/current totals and dispositions, successful replay count, intended-error count, tool/image IDs, and unresolved items in the verification record. An unresolved item fails this step.

## Resume notes

Done. Nothing pending.
