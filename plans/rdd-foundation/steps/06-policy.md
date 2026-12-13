---
id: 06-policy
status: done
depends_on: [05-regulatory]
touches:
  - config/lending.yaml
  - inventory/policy.csv
  - inventory/dispositions.csv
  - foundation/reconcile.py
  - tests/test_policy.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_policy && PYTHONPATH=tests python3 -m unittest -v test_regulatory
requirements: [R2]
claimed_by: codex gpt-6.1-terra
claimed_at: "2026-12-13T20:52:39Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Migrate decisions of the fictional lender

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Fold all policy and synthetic settings into that same file. Map OI and P decisions, identity and unknowns, reporting entity, permissions and delegations, lending base and exposure, stock, pricing assumptions, YBS attribution, notices, risk scoring, retention, office rules, deadlines, warning colors, audit comparisons, evidence and exceptions. Distinguish P-16 operating marks, S-1 to S-4, guidance and actual duties. Resolve conflicts with citations or mark for review. Keep the 10-day flood target separate. Require every site to be a managed key, immutable source, runtime fact, algorithm or documented invariant. Add a check that rejects unexplained exclusions. Include any newly identified values from the two consumer inventories via an amended and re-cut release. Do not allow consumer-only YAML.

## Acceptance

Every decision, pack setting and census site has a disposition, consumer path and test. Mutate representative policy values one at a time. Reject an attempt to disable MI-2, waive legal deadlines or bypass dual control. Prove no second editable settings file.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

Named native values and pack leaves have individual dispositions, including dated
historical replay and the TRID legal links. The dated legal source snapshot does
not establish native historical coverage or a live shared consumer projection.

The census retains 114,233 sites in `review_required`; their ID, digest, owner
and native locator are accounted for, but their substantive role is not yet
established. Actor-scoped delegation requires a protected identity resolver.
Future consumer projection and reviewer work must resolve those holds without
weakening legal clocks, MI-2 or dual control. Run the step gate after changes.

The lead independently ran all 13 policy tests and the retained 24 regulatory
tests on the exact step revision with both frozen consumer pins. The lead
also checked the Closing Disclosure and tolerance-refund readers against
the existing dated legal rows. The 10-day flood target stays independent of
the force-placement period. The scorecard probe uses the pinned native
parameter reader and evaluator with synthetic inputs.

The lead accepted the named baseline policy migration and the frozen census
ledger. The remaining generic review entries need evidence-level coverage
before release. A separate review step will test the live reader boundary
after the dated lender decisions are in place.
