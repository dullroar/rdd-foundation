---
id: 01-census
status: done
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
claimed_by: codex gpt-6.1-terra
claimed_at: "2026-12-13T18:20:27Z"
evidence: gate passed 2026-12-13 (driver-verified)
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

The census core now scans the tracked product roots and tests at both pins. It
checks the frozen seed, source hashes and all native open or deferred issue
locators. It hashes the full LOS decision rows. It records the reviewed readers
for D01–D25 and both request traces, and checks each reader symbol in the source.
The scan covers Python AST, CSV, YAML, JSON, templates, schemas, SQL and prompts.
It records source values as digests. It records tests and immutable source files
by file digest, and records CSV column choices for source tables. Site categories
are review queues, not final dispositions. Unresolved units need review. Files
outside the selected product roots are not scanned.

The native pins have 113 parameter rows, 106 parameter names, 35 decision IDs,
19 manifests and 178 source entries. The issue locators match the 386 seed rows.
The scan found 146,528 sites in 1,928 tracked files. The two later local consumer
heads each add one plan installation commit. The Git differences contain only
plan files. The two frozen baselines remain the inputs to the census.

`inventory/baseline.json` and `inventory/candidates.csv` extend the census.
The original planning CSV stays as the frozen reconciliation seed. The command
rejects a dirty baseline before it writes or checks these files. On 2026-12-13
the exact gate ran 13 tests with no skips and rebuilt both files byte for byte
with the staged pins. The independent driver gate supplies the final result.

The LOS seed loader makes settings optional. Its `set_clock` option controls
whether `demo_now` is loaded. The census includes settings cells and user role
assignments. It hashes other user, institution, office, party and transaction
seed files as facts. It scans LOS specification and Compliance regime prose.
It marks schema structure, authority files and sample facts separately. The
identified settings include the clock, notice targets, calendar and auditor
policy. Their records name native source locators and hash the source lines.

Boolean, null and selected categorical values have unit `not_applicable`.
Other values retain an inferred unit or `unresolved`. Separate literal sites
preserve scope flags, defaults and policy choices that happen to have the same
value.
