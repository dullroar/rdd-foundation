---
id: 01-census
status: pending
depends_on: []
touches:
  - foundation/__init__.py
  - foundation/census.py
  - scripts/rdd_census.py
  - inventory/baseline.json
  - inventory/candidates.csv
  - tests/test_census.py
  - requirements-build.txt
  - scripts/AGENTS.md
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_census && python3 scripts/rdd_census.py --check
requirements: [R1]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Freeze the comparison and discover configuration

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Trace one AR-05 request and one AR-14 request through both trees. Read the frozen inputs named in handoff.md, including the LOS transfer inventory, Compliance regaudit decisions, outstanding issues and builders. Record SHAs. Build a deterministic discovery command that reads only those trees. Extend reference/baseline.csv with every table and leaf, policy text, UI default, hardcoded comparison, scope flag and fallback found in source. Scan Python AST, CSV, YAML, JSON, templates, schemas, SQL and prompts. Include the auditor policy even though it is a manifest source, and distinguish data from algorithms and test expectations. Produce stable site IDs, units, paths, owners and counts. Add negative tests and refresh indexes. Read the frozen issues.csv. Recount by native file and status at the pins, flag later changes separately and locate the readers for D01–D25. Do not assign new identities by re-sorting.

## Acceptance

Reconcile 113 LOS rows, 106 names, 35 decision IDs, 19 manifests and 178 source entries at the pins. A new literal, changed decision and omitted table fail the census. Commit the inventory without private paths. For a sandbox that cannot read both baselines, the operator stages clean exports and the lead runs the command before dispatch.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

Partial work only. The census command and inventory outputs are not implemented.
The reconciliation core checks the original seed against native parameter rows,
decision IDs and manifest entries. It verifies each declared source digest. It
also checks each issue seed at its native file and line, without reassigning IDs.
At the pins it found 113 parameter rows, 106 names, 35 decision IDs, 19
manifests and 178 source entries. The seeded issues are 173 open and 150 deferred
in Compliance, and 9 open and 54 deferred in LOS. The core does not yet detect
an issue absent from the seed. It does not detect a changed decision body.

The auditor manifest lists `audit-policy.yaml` as a separate policy source.
The LOS parameter reader is `src/los/params.py`; annual values and territory
also enter there. AR-05 uses a hardcoded 12-month bridge rule and an amount
fallback order. The Compliance HPML and YBS readers are
`compliance_mcp/hpml/rules.py` and `compliance_mcp/ybs/rules.py`. LOS has
corresponding `src/los/rules/ar05_hpml.py` and `ar14_ybs.py` readers. The
institution decisions file contains source links to real institutions. Do not
copy those identifiers into tracked output.

- Failing command: `PYTHONPATH=tests python3 -m unittest -v test_census && python3 scripts/rdd_census.py --check` (exit 2, `scripts/rdd_census.py` is missing).
- Working revision: `245ee7c25a2f` plus the partial work in this step branch.
- Observed phase: implementation.
- Saved work: `foundation/census.py`, `foundation/__init__.py`, `tests/test_census.py` and `requirements-build.txt`.
- Missing permission or path: none. The discovery implementation remains incomplete.
- Next verification: implement the full discovery and the command, then run the exact gate.

Remaining work includes the complete configuration-site scan and classification,
the two inventory artifacts, stable site IDs and units, discovery of unseeded
issues, decision-body change detection, reader paths for D01–D25, complete
AR-05 and AR-14 traces, and the specified new-literal and omitted-table negative
tests. Do not treat the five core tests as the census gate.
