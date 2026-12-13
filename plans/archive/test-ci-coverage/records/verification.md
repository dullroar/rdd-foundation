# Verification

Compared baseline `d00e28d8d730afc78acf6b2aa59ab09a815a1db9` with guidance candidate `2d52ad580474dedf679b8b4ca8075ddf92603e3d` in separate clean detached local clones. The timed gate ran the tracked secret guard, pinned `ci` controls profile, preflight, smoke prerequisite import, full verbose unittest discovery and local context shim. Both sides used Linux WSL2, Python 3.12.3 and the same ready pinned controls environment. The gate included one uncounted warmup per side and reversed the order in pair 2.

| Pair | Baseline | Candidate |
| --- | ---: | ---: |
| 1 | 11.69 s | 11.88 s |
| 2 | 11.34 s | 11.93 s |
| 3 | 11.29 s | 11.48 s |
| Median | 11.34 s | 11.88 s |

The candidate took longer in all three pairs. Baseline range was 11.29–11.69 seconds and candidate range was 11.48–11.93 seconds. Most of the difference appeared inside unittest discovery. The ranges overlap, and this sample does not distinguish timing variation from the cost of the added records.

The suite executed the same 99 unittest IDs in each run and reported zero skips. The supplemental result logger compared subtest descriptions separately. It normalized the detached checkout root and the callback address in lambda descriptions. All 93 subtests matched and passed on both sides. The same seven controls passed in every timed report. The pinned controls, fixture implementation, tests, prior archived efficiency plan and workflow are byte-identical. The targeted scratch mutation in [the reuse record](reuse.md) makes the current-workflow-attempt check fail for the intended reason.

The existing `context` workflow still covers pull requests, `main` pushes and manual dispatch. It checks out the PR head or event SHA, runs the PR-only tracked commit range when applicable, and uploads `controls-report`. The protection rule requires the same named `context` job. The local timing includes the additional shim entry point and excludes runner setup and artifact upload. The hosted candidate and artifact are checked separately on the exact revision.

The two template-copy smoke tests create repositories from the checked-out history and run controls on the exported files. A separate alternating run of `unittest discover -s tests -p test_template_smoke.py` on the same detached revisions gave 1.23/1.27, 1.23/1.26 and 1.23/1.31 seconds (baseline/candidate), with medians 1.23 and 1.27 seconds. Both tests passed every time. This focused sample measures a small difference and does not account for the entire full-suite timing difference.

## Hosted implementation candidate

[PR #15](https://github.com/dullroar/repo-template/pull/15) had base `d00e28d8d730afc78acf6b2aa59ab09a815a1db9`, implementation head `4a88de9299e7615fec5e97d16030ca17117c4ffc` and synthetic candidate `a29365fc084c48709e4f52c9721a1fd9052e2e21`. The candidate had the recorded base and head parents and its tree matched the head tree.

- `.github/workflows/context.yml` attempt 1 completed with `context` (success). The job log confirms checkout `4a88de9299e7615fec5e97d16030ca17117c4ffc`. [Actions run](https://github.com/dullroar/repo-template/actions/runs/49040917974)

The archive update requires an independent exact-head run before merge. The PR keeps that final hosted result and merge record.
All steps in that `context` job passed, including the PR commit-range guard and full unittest step. The downloaded `controls-report` held the exact checked-out head and matched the baseline report's schema, CI profile, configuration digest, tool and control revision, and seven check statuses.
