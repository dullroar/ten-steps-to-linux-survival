# Baseline: local static checks

Candidate: `57662843f9aa9b9af83920a129f60ac3d4e361ab`. Run from the repository root on Linux 6.6.87.2 WSL2 x86_64, Python 3.12.3, Git 2.43.0. These are successive warm runs, not cold-cache measurements. No dependency installation was performed. Runtime logs are outside the checkout; they are not durable evidence. The first execution includes Python process startup, not machine or dependency setup.

| Command | elapsed seconds, runs 1 / 2 / 3 | Result |
| --- | --- | --- |
| `python3 course/test_check.py -v` | 0.26 / 0.27 / 0.27 | exit 0 on all runs |
| `python3 course/check.py all` | 0.08 / 0.07 / 0.07 | exit 0 on all runs |
| `python3 exercises/linux/check_inventory.py` | 0.17 / 0.17 / 0.16 | exit 0 on all runs |
| `bash exercises/linux/test_workspace.sh` | 0.11 / 0.10 / 0.10 | exit 0 on all runs |
| `python3 exercises/linux/coverage/test_check.py -v` | 0.20 / 0.20 / 0.20 | exit 0 on all runs |
| `python3 exercises/linux/coverage/check.py audit all` | 0.16 / 0.15 / 0.16 | exit 0 on all runs |
| `python3 exercises/linux/test_verify.py -v` | 1.45 / 1.43 / 1.40 | exit 0 on all runs |

All commands used `PYTHONDONTWRITEBYTECODE=1` and `TMPDIR=/tmp`. Workspace test has two passes and tests a temporary home and a path containing spaces; reset and removal are confined to its `mktemp` tree. Inventory self-test mutates a temporary TSV. Verifier self-tests use synthetic cases, a temporary book and isolated HOME; the deliberate `sudo true` case tests refusal and the sleep case tests timeout. Course and coverage tests use disposable fixtures. No live network, Docker, sudo, or machine operation was run. Static coverage audit reported 1,158 rows; inventory reported 283 entries. No skips were reported.

## Measured trace boundary

Instrumentation wrapped Python functions, builtins.open, and subprocess.run in the checker process. It counts calls, not OS-level reads, bytes, hashing, or time per operation; it does not trace inside Git subprocesses. Counts below describe one invocation on this candidate, not the unit-test subprocess trees.

- `course/check.py all`: 43 read opens (29 distinct paths), 36 `read_text`, 46 `headings`, 14 `load_guide` calls. Each of seven guides is opened three times; each shard is parsed once via `Ctx._shards`. The guide and curriculum checks both parse guide structures; heading lookups are separately cached in `Ctx._heads`.
- `check_inventory.py`: three `all_blocks` passes, 75 `git show` subprocesses (25 baseline source files per pass), five inventory TSV parses (three original, two temporary mutation copies), and 483 calls to rebuild exercise-ID sets. The passes enforce the real inventory and independent missing/duplicate negative controls; reuse must retain those controls and avoid reusing mutated rows.
- `coverage/check.py audit all`: seven shard reads, seven chapter-group reads, seven inventory parses, 14 Git baseline subprocesses, seven validation and coverage passes, and 42 candidate enumerations. The inventory is the repeated file read; current and baseline candidate enumeration has distinct inputs. No hash operation appears in these checker paths.

The `course` checker consumes Markdown curriculum and guide sources and catalog TSVs, not publishing YAML. The publishing checker owns YAML and edition outputs and needs its own trace. Course maps unit IDs and ranges to bound catalog IDs and checks guide links, headings, lab fields and curriculum module references. Coverage audit maps each shard row ID and locator to current chapter candidates, legacy inventory IDs and baseline source; it validates dispositions and completeness. Inventory maps legacy block/image IDs from baseline sources to exercise IDs and owners. These contracts overlap on source and ID consistency, but their inputs, failure effects and layers differ; no assertion is proven redundant by this trace. Candidate setup reuse must preserve current/baseline distinction, missing/duplicate controls, platform exclusions, independent results checks and fixture isolation. A complete per-ID ownership map is still required before assertion removal.

## Boundary and outstanding evidence

- `verify.py --all` executes real lesson commands; it was not run on the host without a case-by-case safety review. Docker lab, results replay and machine tests were not run. This is not a full release gate.
- The publishing subprocess and source inputs are described below. The root `README.md` is a generated reader edition. `check_book.py` requires it to match the tracked Markdown edition and the fresh build byte for byte.
- Vendored reveal.js tests and bundled CI are a separate upstream surface. A cold local dependency install was outside these measurements.
- Workspace shell case names and full verbose unittest IDs follow. `subTest` cases are not separately named by the runner; the workspace test repeats its named checks twice.

## Collected unittest IDs

### course_test

```text
test_missing_chapter (__main__.CannotRun.test_missing_chapter)
test_missing_shard (__main__.CannotRun.test_missing_shard)
test_subprocess_exit_codes (__main__.CannotRun.test_subprocess_exit_codes)
test_unknown_group (__main__.CannotRun.test_unknown_group)
test_usage (__main__.CannotRun.test_usage)
test_book_name_for_offline_readers (__main__.CurriculumBroken.test_book_name_for_offline_readers)
test_book_order (__main__.CurriculumBroken.test_book_order)
test_evidence_log_needs_filled_example (__main__.CurriculumBroken.test_evidence_log_needs_filled_example)
test_missing_capstone (__main__.CurriculumBroken.test_missing_capstone)
test_missing_capstone_rubric (__main__.CurriculumBroken.test_missing_capstone_rubric)
test_missing_chapter_module (__main__.CurriculumBroken.test_missing_chapter_module)
test_missing_curriculum_and_all (__main__.CurriculumBroken.test_missing_curriculum_and_all)
test_missing_estimate (__main__.CurriculumBroken.test_missing_estimate)
test_module_lab_without_action (__main__.CurriculumBroken.test_module_lab_without_action)
test_module_without_lab (__main__.CurriculumBroken.test_module_without_lab)
test_modules_out_of_order (__main__.CurriculumBroken.test_modules_out_of_order)
test_rubric_needs_passing_score (__main__.CurriculumBroken.test_rubric_needs_passing_score)
test_unresolved_link (__main__.CurriculumBroken.test_unresolved_link)
test_unresolved_unit_reference (__main__.CurriculumBroken.test_unresolved_unit_reference)
test_wrong_reading_heading (__main__.CurriculumBroken.test_wrong_reading_heading)
test_wrong_unit_anchor (__main__.CurriculumBroken.test_wrong_unit_anchor)
test_all_fails_without_curriculum (__main__.CurriculumLink.test_all_fails_without_curriculum)
test_bad_anchor_into_existing_curriculum_fails_in_guide_mode (__main__.CurriculumLink.test_bad_anchor_into_existing_curriculum_fails_in_guide_mode)
test_guide_mode_defers_missing_curriculum (__main__.CurriculumLink.test_guide_mode_defers_missing_curriculum)
test_guide_mode_still_fails_other_missing_target (__main__.CurriculumLink.test_guide_mode_still_fails_other_missing_target)
test_appendix_practice_needed (__main__.GuideBroken.test_appendix_practice_needed)
test_bad_anchor_and_duplicate_id (__main__.GuideBroken.test_bad_anchor_and_duplicate_id)
test_chapter_of_other_group (__main__.GuideBroken.test_chapter_of_other_group)
test_host_command_in_container_block (__main__.GuideBroken.test_host_command_in_container_block)
test_incorrect_chapter_anchor (__main__.GuideBroken.test_incorrect_chapter_anchor)
test_incorrect_chapter_heading (__main__.GuideBroken.test_incorrect_chapter_heading)
test_lab_needs_container_block_and_directory (__main__.GuideBroken.test_lab_needs_container_block_and_directory)
test_link_to_built_file (__main__.GuideBroken.test_link_to_built_file)
test_missing_curriculum_link (__main__.GuideBroken.test_missing_curriculum_link)
test_missing_field (__main__.GuideBroken.test_missing_field)
test_missing_guide_file (__main__.GuideBroken.test_missing_guide_file)
test_missing_unit (__main__.GuideBroken.test_missing_unit)
test_out_of_group_id (__main__.GuideBroken.test_out_of_group_id)
test_range_counts_rows_between_ends (__main__.GuideBroken.test_range_counts_rows_between_ends)
test_self_check_needs_answer (__main__.GuideBroken.test_self_check_needs_answer)
test_trace_needs_id (__main__.GuideBroken.test_trace_needs_id)
test_unknown_coverage_id (__main__.GuideBroken.test_unknown_coverage_id)
test_unknown_range_end (__main__.GuideBroken.test_unknown_range_end)
test_unlabeled_fence (__main__.GuideBroken.test_unlabeled_fence)
test_unmapped_row (__main__.GuideBroken.test_unmapped_row)
test_unresolved_anchor (__main__.GuideBroken.test_unresolved_anchor)
test_unresolved_link (__main__.GuideBroken.test_unresolved_link)
test_headings_skip_fences_and_dedupe (__main__.Helpers.test_headings_skip_fences_and_dedupe)
test_slug_matches_pandoc (__main__.Helpers.test_slug_matches_pandoc)
test_colophon_needs_no_unit_but_its_rows_need_mapping (__main__.Valid.test_colophon_needs_no_unit_but_its_rows_need_mapping)
test_readme_module_is_valid (__main__.Valid.test_readme_module_is_valid)
test_readme_unit_is_valid (__main__.Valid.test_readme_unit_is_valid)
test_valid_curriculum_and_all (__main__.Valid.test_valid_curriculum_and_all)
test_valid_guide_groups (__main__.Valid.test_valid_guide_groups)
```

### coverage_test

```text
test_audit_all_requires_seven_shards (__main__.AuditTests.test_audit_all_requires_seven_shards)
test_baseline_candidate_without_row (__main__.AuditTests.test_baseline_candidate_without_row)
test_blocked_row_is_reported_and_needs_a_decision (__main__.AuditTests.test_blocked_row_is_reported_and_needs_a_decision)
test_bsd_platform_exclusion_with_evidence (__main__.AuditTests.test_bsd_platform_exclusion_with_evidence)
test_command_hidden_as_syntax_reference (__main__.AuditTests.test_command_hidden_as_syntax_reference)
test_duplicate_id (__main__.AuditTests.test_duplicate_id)
test_duplicate_locator (__main__.AuditTests.test_duplicate_locator)
test_falsely_excluded_by_wide_output_row (__main__.AuditTests.test_falsely_excluded_by_wide_output_row)
test_falsely_excluded_linux_command (__main__.AuditTests.test_falsely_excluded_linux_command)
test_falsely_excluded_marker (__main__.AuditTests.test_falsely_excluded_marker)
test_genuine_platform_exclusion_passes (__main__.AuditTests.test_genuine_platform_exclusion_passes)
test_grep_output_is_not_a_decorated_prompt (__main__.AuditTests.test_grep_output_is_not_a_decorated_prompt)
test_legacy_link_must_exist_and_be_complete (__main__.AuditTests.test_legacy_link_must_exist_and_be_complete)
test_linux_command_hidden_as_platform_exclusion (__main__.AuditTests.test_linux_command_hidden_as_platform_exclusion)
test_missing_fence (__main__.AuditTests.test_missing_fence)
test_missing_inline_try (__main__.AuditTests.test_missing_inline_try)
test_missing_inline_variation (__main__.AuditTests.test_missing_inline_variation)
test_missing_row_for_last_command_of_block (__main__.AuditTests.test_missing_row_for_last_command_of_block)
test_missing_row_in_mixed_block (__main__.AuditTests.test_missing_row_in_mixed_block)
test_missing_shard_fails_audit (__main__.AuditTests.test_missing_shard_fails_audit)
test_output_only_row (__main__.AuditTests.test_output_only_row)
test_platform_exclusion_needs_evidence (__main__.AuditTests.test_platform_exclusion_needs_evidence)
test_removed_baseline_text_needs_a_removed_row (__main__.AuditTests.test_removed_baseline_text_needs_a_removed_row)
test_stale_anchor_same_line_number (__main__.AuditTests.test_stale_anchor_same_line_number)
test_stale_baseline_locator (__main__.AuditTests.test_stale_baseline_locator)
test_stale_locator_after_chapter_edit (__main__.AuditTests.test_stale_locator_after_chapter_edit)
test_unknown_group_and_group_table (__main__.AuditTests.test_unknown_group_and_group_table)
test_unknown_kind_and_bad_binding (__main__.AuditTests.test_unknown_kind_and_bad_binding)
test_cli_with_a_real_group_name (__main__.EndToEndCli.test_cli_with_a_real_group_name)
test_candidates_are_enumerated_from_source (__main__.GoodCase.test_candidates_are_enumerated_from_source)
test_good_audit_and_results_pass (__main__.GoodCase.test_good_audit_and_results_pass)
test_duplicate_result (__main__.ResultsTests.test_duplicate_result)
test_error_masked_by_later_success (__main__.ResultsTests.test_error_masked_by_later_success)
test_error_needs_a_diagnostic (__main__.ResultsTests.test_error_needs_a_diagnostic)
test_failed_and_skipped_status (__main__.ResultsTests.test_failed_and_skipped_status)
test_key_only_action_needs_the_literal_key (__main__.ResultsTests.test_key_only_action_needs_the_literal_key)
test_missing_report_exits_2 (__main__.ResultsTests.test_missing_report_exits_2)
test_missing_result (__main__.ResultsTests.test_missing_result)
test_one_scenario_binds_many_rows (__main__.ResultsTests.test_one_scenario_binds_many_rows)
test_pass_with_zero_assertions (__main__.ResultsTests.test_pass_with_zero_assertions)
test_report_cannot_relax_the_expectation (__main__.ResultsTests.test_report_cannot_relax_the_expectation)
test_scenario_binding_and_order (__main__.ResultsTests.test_scenario_binding_and_order)
test_stale_current_source_fails_results (__main__.ResultsTests.test_stale_current_source_fails_results)
test_unknown_row_in_report (__main__.ResultsTests.test_unknown_row_in_report)
test_unrelated_command (__main__.ResultsTests.test_unrelated_command)
test_wrong_error_status (__main__.ResultsTests.test_wrong_error_status)
```

### verify_test

```text
test_all_reports_one_bad_group (__main__.VerifyTest.test_all_reports_one_bad_group)
test_all_with_no_groups_fails (__main__.VerifyTest.test_all_with_no_groups_fails)
test_home_and_locale_are_isolated (__main__.VerifyTest.test_home_and_locale_are_isolated)
test_intentional_nonzero_exit_passes (__main__.VerifyTest.test_intentional_nonzero_exit_passes)
test_keystrokes_and_saved_artifact (__main__.VerifyTest.test_keystrokes_and_saved_artifact)
test_missing_fixture_fails (__main__.VerifyTest.test_missing_fixture_fails)
test_missing_group_fails (__main__.VerifyTest.test_missing_group_fails)
test_passing_example (__main__.VerifyTest.test_passing_example)
test_privileged_command_refused (__main__.VerifyTest.test_privileged_command_refused)
test_source_must_have_commands (__main__.VerifyTest.test_source_must_have_commands)
test_stale_output_fails (__main__.VerifyTest.test_stale_output_fails)
test_timeout_fails (__main__.VerifyTest.test_timeout_fails)
test_unexpected_exit_fails (__main__.VerifyTest.test_unexpected_exit_fails)
test_unknown_inventory_id_fails (__main__.VerifyTest.test_unknown_inventory_id_fails)
test_zero_cases_fails (__main__.VerifyTest.test_zero_cases_fails)
```

## Workspace runner cases

```text
ok   pass 1 Foo tree
ok   pass 1 truck rows
ok   pass 1 repeated rows
ok   pass 1 truck total
ok   pass 1 combine total
ok   pass 1 tractor total
ok   pass 1 restore fixed
ok   pass 1 restore keeps notes
ok   pass 1 reset clears notes
ok   pass 1 reset rebuilds
ok   pass 2 Foo tree
ok   pass 2 truck rows
ok   pass 2 repeated rows
ok   pass 2 truck total
ok   pass 2 combine total
ok   pass 2 tractor total
ok   pass 2 restore fixed
ok   pass 2 restore keeps notes
ok   pass 2 reset clears notes
ok   pass 2 reset rebuilds
ok   default root
ok   default path
ok   nothing written above the root
ok   sentinel intact
ok   no stray Invoices files in home
ok   reset refuses foreign dir
ok   foreign dir intact
ok   start refuses foreign dir
ok   bad command fails
ALL PASS
```

## Context and hosted gate

In three warm repetitions, `python3 scripts/plan_preflight.py --all` took 0.03, 0.02 and 0.03 seconds. `python3 scripts/check_context.py` took 0.51, 0.52 and 0.53 seconds. `python3 -m unittest discover -s tests -v` took 0.39, 0.44 and 0.41 seconds and passed all 12 tests with zero skips. An edition or book check is outside the hosted job.

The exact [master push run](https://github.com/dullroar/ten-steps-to-linux-survival/actions/runs/49005751578) checked out this baseline SHA and passed `preflight`. The workflow runs on all pushes and pull requests with checkout pinned to `11d5960a326750d5838078e36cf38b85af677262`, persisted credentials disabled and read-only contents permission. It has no artifact or deployment steps. Job startup was approximately 33 seconds after run creation. The job took five seconds, including about two seconds to check out. The preflight command completed within one second. Ruleset `27270349` lists code-owner review and branch protection against deletion and non-fast-forward updates. It has no required status contexts. The plan requires the named hosted preflight.

## Local publishing checks

Pandoc 3.1.3, XeTeX from TeX Live 2026, Make and Poppler were available. The publishing checks ran from the baseline worktree, emitted scratch builds and left the reader files untouched. `course/publishing/check_editions.py` passed in 21.85 seconds. It matched all six shipped artifacts, rebuilt four companion outputs, and verified separate guide and curriculum rebuild dependencies. Its `--self-test` passed 12 tests with zero skips in 22.79 seconds. `exercises/linux/check_book.py` passed in 22.39 seconds, checking fresh Markdown, HTML, EPUB, PDF and Beamer editions. It verified 14 chapter headings, 87 Try it examples, 63 Check lines and output references. The optional KindleGen executable was absent. Kindle generation is outside the check's required target outputs.

The Make recipes pass base `metadata.yaml` first and a volume-specific YAML second, so the latter overrides title, subtitle, date and description. A guide rebuild receives the guide metadata and Markdown sources. A curriculum rebuild receives the curriculum metadata and sources. The fresh output checks and that dependency probe verify different properties. Each Pandoc invocation owns its ordered inputs and format, and the edition checker compares shipped and scratch projections separately. The Pandoc invocations were verified through the documented Make entry points. Their internal read counts were outside the Python instrumentation above.
