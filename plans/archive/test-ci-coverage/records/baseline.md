# Test and CI baseline

## Candidate and environment

- Commit `d00e28d8d730afc78acf6b2aa59ab09a815a1db9`, clean before measurement, branch `work/test-ci-coverage`.
- Linux WSL2 6.6.87.2, x86_64, Python 3.12.3, Git 2.43.0. Commands run from repository root. Raw output and instrumentation are outside Git.
- Controls pin `651543baf8d308ec4e0ca0e69fb12a52fb0d6848`; cached environment was ready before runs. Control version 0.1.0, revision `a07e574cb116246e`. No local cold installation was run. Hosted setup below is a separate cold-run observation.
- Prit tests use a temporary bare local remote and fake `gh`; smoke tests export Git history to temporary repositories. No live publish, authenticated API, or real merge was used in these runs.

## Repeated local commands

Three sequential warm runs on the same clean tree; seconds from `/usr/bin/time`, all exits 0. The suite used the pinned environment Python, matching the workflow PATH after setup. Other commands used system `python3`.

| Command | Run 1 | Run 2 | Run 3 |
| --- | ---: | ---: | ---: |
| `python3 scripts/secret_guard.py --tracked` | 0.11 | 0.10 | 0.11 |
| `<pinned-python> -m deterministic_controls check --root . --profile ci --format json` | 0.15 | 0.13 | 0.14 |
| `python3 scripts/plan_preflight.py --all` | 0.02 | 0.03 | 0.03 |
| `<pinned-python> -m unittest discover -v -s tests` | 10.76 | 10.73 | 10.65 |
| `python3 scripts/check_context.py` | 0.16 | 0.16 | 0.16 |

Each suite run: 99 tests, zero skips, no failures. The sum of the four hosted-equivalent local commands is 11.04, 10.99, 10.93 seconds; it is not a separately timed gate. Local shim is an additional entry point. `--range` is PR-only and needs the actual PR base and head; it was not run locally here. It has distinct historical-commit inputs from `--tracked`.

The seven controls were `context.index-freshness`, `markdown.local-links`, `plans.graph`, `plans.schema`, `repo.forbidden-artifacts`, `security.personal-data`, and `security.secrets`; all passed. The shim renders its grouped results and invokes the same CI profile in a child process. Profile and shim are separate entry points, not two workflow steps.

## Hosted contract and observation

`.github/workflows/context.yml` is the only workflow. It runs for pull requests, pushes to `main`, and manual dispatch. Its `context` job uses `ubuntu-latest`, read-only contents permission, exact PR head or event SHA, full checkout history, and no persisted checkout credentials. It runs tracked guard, PR-only range guard, pinned controls setup, CI profile, preflight, smoke prerequisite import, full unittest discovery and always uploads the controls report. Checkout is pinned at `11d5960a326750d5838078e36cf38b85af677262`; artifact upload at `ea165f8d65b6e75b540449e92b4886f43607fa02`. There is no deploy job in this workflow. Main ruleset 27997380 requires strict `context`; local and manual invocations are not hosted required checks.

The [main push run](https://github.com/dullroar/repo-template/actions/runs/49005886254/job/150733239776) at the candidate SHA succeeded. The run was created and started at 17:47:09 UTC on 2026-12-12. The job was created at 17:47:10 and started at 17:47:11, two seconds after run creation and one second after job creation. These queue estimates have one-second timestamp resolution. Job setup began at 17:47:12, the job ended at 17:47:32, and the run was updated at 17:47:33. Checkout took about 1 second, pinned setup 4 seconds, tests 13 seconds (99 in 12.785 seconds, no skips), and report upload 1 second. Other stages each rounded to zero seconds. The range guard was skipped by its push-event condition. The uploaded `controls-report` records profile `ci`, schema 1, exact candidate revision and seven passing controls. Hosted and local measurements are separate; do not extrapolate between them. No deploy or publish event was triggered.

## Trace and coverage boundaries

An instrumented separate full discovery counted one `test_prit.setUpModule` seed initialization and 45 `copy_fixture` calls: 44 test-local setups plus one extra isolation copy. The seed holds a local bare remote and fake service. Every Prit case receives mutable state in its own copy. Full discovery loads the shared `test_prit` module once, including `Merge.test_refuses_bad_workflow_evidence` once; its 11 subcases execute within that test. The two fresh and old template smoke cases both ran without skips. Fresh export checks clean, injected bad plan and restored clean state. Old-history export checks the prior scripts, applies adoption in a temporary copy, and compares clean and bad-plan behavior. History and controls cache are prerequisites.

A separate instrumented `Path.read_text` trace of the four active plan step files found, per file, four reads in the shim child: one Markdown-link scan, one `plans.schema` load, one `plans.graph` load and one personal-data scan. The plan loads each parse front matter once; those checks validate distinct schema and graph invariants. Standalone preflight reads and parses each active step once in its own process, for latent future overlaps that differ from the live graph check. The shim starts one controls child; that child starts seven Git subprocesses in this trace. The preflight trace started none. The trace counts these selected file reads and process starts, not all filesystem activity. The controls library also computes a SHA-256 config digest and secret fingerprints for matches; no claim of duplicate content hashing is made. These are candidate shared immutable reads, not evidence that assertions can be deleted.

| Candidate | Input and layer | Observable invariant / environment | Decision for step 02 |
| --- | --- | --- | --- |
| Plan schema and graph loads | Same active Markdown steps, controls child | Schema validity versus current dependency graph | Evaluate reuse inside library boundary; preserve both checks and their separate findings. |
| Preflight versus graph | Same steps, separate local/CI process | Latent concurrency and gates versus live graph | Preserve both; no cross-process cache without correct invalidation. |
| Prit evidence cases | Fake PR/workflow/jobs and local Git, test process | Exact head, provenance, attempts, job identity and no merge on bad evidence | Keep all cases; mutations cover distinct failure boundaries. |
| Guard versus controls secrets | Tracked tree or PR commit range, separate commands | Current tracked content, historical PR commits, and controls profile | Preserve all producers and input scopes. |
| Smoke clean/bad plan | Fresh export versus old export and adoption | Starter behavior and migration parity | Preserve both environments and fail/pass transitions. |

Shortcut marker negative tests, skill-copy parity, bad-plan fixtures, archived plans and all workflow paths remain unchanged. Full suite, context shim, standalone preflight, tracked guard, controls profile and workflow are the comparison inventory. Step 02 should profile before adding abstraction; the existing shared Prit seed already avoids repeat initialization.

## Test IDs

All IDs below ran once in each full discovery. The runner reports successful subtests only as part of the parent test. Exact parameter inputs and expected values are the executable lists in `tests/test_plan_preflight.py`, `tests/test_prit.py`, and `tests/test_secret_guard.py`; these files are part of this baseline and must remain comparison inputs. In particular preflight covers two clean fixtures, three CLI bad-input forms, 16 symmetric glob pairs, and two ancestor relations; Prit covers 11 invalid evidence mutations and two new-attempt statuses. Secret guard enumerates rule, line and fixture-name cases in its four `subTest` loops.

```text
test_check_context.RenderTests.test_failed_group_lists_findings_from_failed_checks_only
test_check_context.RenderTests.test_success_preserves_group_order
test_check_context.RenderTests.test_twenty_line_limit_applies_to_the_whole_group
test_check_context.RenderTests.test_ungrouped_failed_check_and_missing_finding_keys
test_list_shortcuts.ShortcutReportTests.test_mutation_and_malformed_markers
test_list_shortcuts.ShortcutReportTests.test_rejects_paths_outside_repository
test_list_shortcuts.ShortcutReportTests.test_skips_tracked_symlinks_and_symlinked_parents
test_list_shortcuts.ShortcutReportTests.test_skips_untracked_ignored_binary_and_other_extensions
test_list_shortcuts.ShortcutReportTests.test_valid_sorted_filters_and_clean_tree
test_plan_preflight.GraphTests.test_ancestor_of_only_one_member_cannot_witness_a_conflict
test_plan_preflight.GraphTests.test_block_inline_and_quoted_values_parse_the_same
test_plan_preflight.GraphTests.test_dependency_cycle_gets_a_diagnostic
test_plan_preflight.GraphTests.test_done_or_unknown_dependencies_do_not_connect_live_steps
test_plan_preflight.GraphTests.test_segment_overlap
test_plan_preflight.GraphTests.test_transitively_ordered_pairs_are_ignored
test_plan_preflight.PreflightCliTests.test_all_checks_only_active_folders_with_steps
test_plan_preflight.PreflightCliTests.test_bad_input_exits_two
test_plan_preflight.PreflightCliTests.test_clean_and_done_fixtures_pass
test_plan_preflight.PreflightCliTests.test_lane_fails_with_gate_of_independent_step
test_plan_preflight.PreflightCliTests.test_note_is_counted_but_visible_only_on_request
test_plan_preflight.PreflightCliTests.test_overlap_fails_with_gate_of_one_member
test_prit.Check.test_clean_tree_exit_0
test_prit.Check.test_dirty_tree_exit_3_with_groups
test_prit.Check.test_fixture_state_is_isolated
test_prit.Check.test_plan_end_candidate
test_prit.Check.test_refuses_default_branch
test_prit.Cleanup.test_also_refuses_unmerged_branch
test_prit.Cleanup.test_deletes_after_squash_merge
test_prit.Cleanup.test_keeps_branch_with_commits_newer_than_the_merged_pr
test_prit.Cleanup.test_linked_worktree_not_removed_without_flag
test_prit.Cleanup.test_refuses_without_merged_pr
test_prit.Install.test_claude_copy_is_real_file_not_link
test_prit.Install.test_installers_are_not_copied_and_doc_has_gist
test_prit.Install.test_installs_and_is_idempotent
test_prit.Install.test_refuses_to_overwrite_a_different_file
test_prit.Install.test_update_replaces_older_copy_but_plain_install_refuses
test_prit.Merge.test_api_failure_and_malformed_json_refuse_merge
test_prit.Merge.test_base_must_be_ancestor
test_prit.Merge.test_conflicts_block_merge
test_prit.Merge.test_error_reply_and_no_merge_fails
test_prit.Merge.test_error_reply_but_merge_finished_is_success
test_prit.Merge.test_failing_checks_block_merge
test_prit.Merge.test_failing_commit_status_blocks_merge
test_prit.Merge.test_new_attempt_during_verification_refuses_merge
test_prit.Merge.test_no_commit_checks_refuses_after_retries
test_prit.Merge.test_no_pr
test_prit.Merge.test_pending_checks_block_merge
test_prit.Merge.test_populated_pr_association
test_prit.Merge.test_refuses_bad_workflow_evidence
test_prit.Merge.test_squash_merge_without_admin_or_delete
test_prit.Merge.test_stale_pr_head_blocks_merge
test_prit.Merge.test_uses_rest_only
test_prit.OpenPr.test_creates_then_reuses
test_prit.OpenPr.test_rejects_long_body
test_prit.OpenPr.test_requires_push_first
test_prit.Prune.test_also_deletes_remote_and_local
test_prit.Prune.test_branch_at_default_tip_without_a_pr_is_kept
test_prit.Prune.test_branch_with_open_pr_is_kept
test_prit.Prune.test_does_not_list_or_delete_branch_with_newer_commits
test_prit.Prune.test_lists_without_deleting
test_prit.Prune.test_local_copy_in_another_worktree_is_kept_but_remote_goes
test_prit.Prune.test_remove_worktree_flag_is_rejected
test_prit.Push.test_never_forces_when_remote_has_extra_commits
test_prit.Push.test_pushes_then_is_idempotent
test_prit.Push.test_refuses_dirty
test_prit.SkillCopies.test_agents_and_claude_copies_are_identical_real_files
test_secret_guard.TestExceptions.test_allow_entry_needs_reason
test_secret_guard.TestExceptions.test_fingerprint_allow
test_secret_guard.TestExceptions.test_inline_allow_needs_reason
test_secret_guard.TestFiles.test_binary_file
test_secret_guard.TestFiles.test_forbidden_names
test_secret_guard.TestFiles.test_large_file
test_secret_guard.TestFiles.test_npmrc_with_token
test_secret_guard.TestFiles.test_unreadable_file
test_secret_guard.TestModes.test_bad_range_and_not_a_repo
test_secret_guard.TestModes.test_history
test_secret_guard.TestModes.test_new_ref
test_secret_guard.TestModes.test_range_added_and_removed
test_secret_guard.TestModes.test_range_forbidden_file_and_spaces
test_secret_guard.TestModes.test_staged
test_secret_guard.TestModes.test_tracked
test_secret_guard.TestRedaction.test_secret_never_printed
test_secret_guard.TestRules.test_each_rule
test_secret_guard.TestRules.test_generic_formats
test_secret_guard.TestRules.test_generic_needs_length_and_entropy
test_secret_guard.TestRules.test_placeholders
test_secret_guard.TestRules.test_private_key_kinds
test_template_smoke.FreshCopyTest.test_fresh_copy_passes_fails_and_passes_again
test_template_smoke.OldCopyTest.test_old_copy_matches_after_adopt_apply
test_workflow.WorkflowRules.test_ci_profile
test_workflow.WorkflowRules.test_full_head_and_complete_suite
test_workflow.WorkflowRules.test_guard_steps
test_workflow.WorkflowRules.test_job_name
test_workflow.WorkflowRules.test_no_continue_on_error
test_workflow.WorkflowRules.test_no_paths_filter
test_workflow.WorkflowRules.test_pinned_uses
test_workflow.WorkflowRules.test_plan_preflight_follows_controls
test_workflow.WorkflowRules.test_read_only
test_workflow.WorkflowRules.test_triggers
```
