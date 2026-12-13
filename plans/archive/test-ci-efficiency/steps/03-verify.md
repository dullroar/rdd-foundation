---
id: 03-verify
status: done
depends_on: [02-merge-evidence]
touches:
  - memory/test-ci-efficiency.md
  - memory/AGENTS.md
  - plans/test-ci-efficiency/verification.md
lane: none
gate: python3 scripts/check_context.py && python3 scripts/plan_preflight.py --all && python3 scripts/secret_guard.py --tracked
claimed_by: codex gpt-6.1-terra
claimed_at: "2026-12-12T17:07:13Z"
evidence: gate passed 2026-12-12 (driver-verified)
---

# Record coverage, measurements and maintenance rules

Use prior gate evidence and run one full, clean template test discovery.
Record counts, commands, outcomes, named producers and isolated fixture
tests. Record actual baseline and equivalence findings. Distinguish the cost
of running the previously omitted tests from the redundant setup removed.
Write durable agent guidance in memory/ on complete coverage, once-only
immutable setup, isolated mutable state, equivalent assertions, and current
revision merge evidence. Include applicable repository commands and December
2026 scope. Regenerate indexes. Note if a later hosted run is still needed
for timing.

## Evidence

- The clean full-history candidate `46543f262379c8465bd25d2b04745dd32008a3ee`
  passed `python3 -m unittest discover -s tests`: 99 tests, no skips, 11.150
  seconds. See [verification](../verification.md) for counts, retained checks,
  setup isolation, prior measurements and the hosted timing gap.
- Added durable guidance in `memory/test-ci-efficiency.md` and regenerated
  the memory index with `python3 scripts/build_indexes.py`.
