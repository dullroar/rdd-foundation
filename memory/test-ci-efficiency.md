---
gist: "Read me when: you change test setup, CI coverage or merge evidence."
---

# Test and CI efficiency

These practices apply to this repository.

- Profile the complete path before you remove work or claim a speedup. Separate
  local samples from hosted results and note changes in test coverage.
- Reuse immutable setup once per meaningful scope. Copy mutable state for each
  case. Check that refs, files and fake service state cannot leak between cases.
- Preserve assertions when you replace a test command. Map retired checks to
  their retained assertions. Keep gates that have distinct inputs or producers.
- Require successful evidence from the trusted workflow and named jobs for the
  current revision. Reject missing, stale, skipped or failed evidence. Recheck
  the candidate before merge. Do not reuse cached passes for a new revision.
- Run the complete suite with the commands in `AGENTS.md`, "Local and hosted
  verification". Without the pinned controls library on `PATH`, tests skip. Run
  `python3 scripts/check_context.py` and `python3 scripts/plan_preflight.py --all`
  for context and plan checks. Use `python3 scripts/secret_guard.py --tracked`
  for tracked files; the PR commit-range scan has a different input.
- Full template history and the pinned controls library are needed for all
  smoke tests. A new repository can lack the template adoption history.
