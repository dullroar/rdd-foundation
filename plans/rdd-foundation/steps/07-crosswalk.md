---
id: 07-crosswalk
status: pending
depends_on: [03-pin]
touches:
  - catalog/**
  - foundation/catalog.py
  - tests/test_directory.py
  - docs/coverage.md
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_directory
requirements: [R3]
claimed_by: ""
claimed_at: ""
evidence: ""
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

The catalog is an incomplete inventory and navigation index. It does not
prove duty equivalence or the step acceptance. Four inventory and navigation
tests ran, but they do not cover the required comparisons.

- Failing command: none; the gate currently passes only the partial tests.
- Working revision: `60d571eb4658` plus the saved work on this branch.
- Observed phase: implementation.
- Saved work: `catalog/`, `foundation/catalog.py`, `tests/test_directory.py`, and `docs/coverage.md`.
- Missing permission or path: none. Live URL checks are assigned to the orchestrator.
- Next verification: finish duty-level mappings and real native regression fixtures, then run `PYTHONPATH=tests python3 -m unittest -v test_directory`.

The inventory has 387 Compliance rows, 458 LOS rows and 27 LOS deferred
reasons. The gap function labels all rows unresolved. It is a triage list,
not an assessment. Replace it with independently evidenced mappings and
distinct one-sided or unsupported states with decision owners. Preserve
identity, fact, timing, basis and test locators. Add the assessment probes,
split and consent-withdrawal cases, report compatibility and authority
checks before claiming acceptance. The future wire contract is owned by 08;
it is not a prerequisite for the catalog's own regression cases.
