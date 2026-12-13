---
id: 07-crosswalk
status: done
depends_on: [03a-fca-pdfs]
touches:
  - catalog/**
  - foundation/catalog.py
  - tests/test_directory.py
  - docs/coverage.md
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_directory
requirements: [R3]
claimed_by: codex gpt-6.1-terra
claimed_at: "2026-12-13T19:12:02Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Map duties and build the business directory

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Use regimes.md, the LOS ID matrix, the 19 specs, audit records and acquisition ledger. Create a directory with stable keys, plain names, acronym headings, authority URLs and pinned revisions. Map every Compliance requirement and LOS implementation tag and numbered row, including deferences, to zero or more peers. Link facts, timing, basis, coverage level, differences, issues and tests. Distinguish legal obligations from test IDs, infrastructure and the policy auditor. Use each actual authority instead of guessing from titles. Add the specific disputed probes in assessment.md. Emit a readable coverage summary. Use the exact aliases and splits in alignment.md. Freeze the 18 keys in regimes.md order and a separate auditor object. Preserve legacy search and report IDs. Map one duty to multiple tags without duplicating events. Include an explicit unsupported state and a reason for each one-sided check.

## Acceptance

A removed domain, omitted ID, fake auditor regulation, unsupported equivalence or missing live target fails. Reconcile baseline counts and list each gap by decision owner. No claim of complete coverage. Test that the two splits can disagree internally and that consent withdrawal changes the electronic evidence result on its own.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

The catalog is an incomplete mapping and navigation index. It does not prove
duty equivalence or the step acceptance. The gate includes native split and
withdrawal replay when the pinned baseline variables are present.

- Failing command: none in the final directory gate.
- Working revision: `81fda7a0d564` plus the saved work on this branch.
- Observed phase: verification.
- Saved work: `catalog/`, `foundation/catalog.py`, `tests/test_directory.py`, and `docs/coverage.md` on this branch.
- Missing permission or path: none. Live URL checks are assigned to the orchestrator.
- Next verification: finish duty-level mappings and real native regression fixtures, then run `PYTHONPATH=tests python3 -m unittest -v test_directory`.

The inventory has 387 Compliance rows, 458 LOS rows and 27 LOS deferred
reasons. It retains the 14 native Compliance rows that name LOS IDs as
unproved trace references in both directions. It also records a specific
one-sided ECOA gap. It does not assess the remaining comparable duties or
prove that unlinked rows lack peers. Replace unresolved states with evidenced
duty-level results and decision owners. Refine fact and timing hooks to the
actual facts and events. The four assessment probes are recorded from the
review but have not been rerun. The split and withdrawal native probes are
independent cases, not a shared loan. Verify public URLs separately. The
future wire contract is owned by 08.

The named HPML, YBS, ATR, TRID, ECOA, VMI, E-SIGN, lending-limit and
borrower-rights paths have sourced facets. The 94 native acceptance cases
are tests, not legal duties. The other 301 previously unclassified rows now
have source-backed role dispositions. Group membership is navigation
evidence only; shared workflow gates remain cross-cutting. Twelve tests pass
with both pinned baseline paths supplied, including offline evaluator replay
and verification of the native defining lines. Peer comparisons remain
unresolved unless the native record proves a link. The four assessment
observations still need their own replay beyond the independent split and
withdrawal probes. The `ybs-bl-040` and `hvcre-memo` archive entries are
available; their legal applicability remains a separate assessment.
