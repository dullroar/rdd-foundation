---
id: 06b-reader-coverage
status: done
depends_on: [06a-lender]
touches:
  - config/lending.yaml
  - foundation/reconcile.py
  - inventory/dispositions.csv
  - inventory/policy.csv
  - inventory/regulatory.csv
  - tests/test_reader_coverage.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_reader_coverage && PYTHONPATH=tests python3 -m unittest -v test_policy && PYTHONPATH=tests python3 -m unittest -v test_regulatory && PYTHONPATH=tests python3 -m unittest -v test_lender
requirements: [R1, R2]
claimed_by: codex gpt-6.1-terra
claimed_at: "2026-12-13T21:27:59Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Verify live setting readers against the census

Read the repository agent contract, the goal, specification and suite
decisions. Use the pinned consumer checkouts and the source and policy
inventories from the earlier steps. Preserve their verified evidence.

Start with the 114,233 census entries held for review in step 06. Verify
the actual setting reader boundary in both consumers. Trace native parameter
lookups, pack field use, readers that iterate keys or follow symbolic names,
table choice, and settings consumed by notice, deadline, permission, reports
and workflow paths. Classify source-bounded native values, protected
invariants, structure, runtime facts and algorithms by positive evidence.
Make the site ID, digest, reader and test reproducible from the frozen
inputs. Keep each applicable source or event gap tied to the exact site or
verified cohort, its owner, the missing evidence and the resulting hold.

Account for newly found live settings in the registry or give an explicit
unused or review disposition. Show how each related native pack or table is
read. Keep actor-scoped delegation, unknown facts, statutory constraints
and earlier replay windows intact. An AST role, file name or source label
alone cannot establish that a site is outside the settings scope. The data
release must reject an unexplained omission, including in dynamic readers.

Test that a missing live parameter or pack field, a stale digest, an
unbound reader, or an unsupported exclusion fails reconciliation. Check a
real dynamic reader and a dated reader with an independent expected result.
Retain the existing policy, regulatory and lender gates. Keep scope or
authority issues explicit before the release build.

## Resume notes

The lead verified worker commit `f57ae1a` with both frozen consumer pins.
The unchanged gate passed all 55 tests. Context and whitespace checks
also passed.

The reader guard checks 205 records. The pinned recheck recomputes 113
LOS parameter values, 45 Compliance manifest aliases and 8,711 fields
in the target files. The native LOS replay checks a dynamic deadline and
its date selection. The native Compliance replay changes a synthetic
creditor-open weekday and verifies the independent precise-day clocks.

The remaining 114,188 census sites stay in 4,954 review cohorts. Some
loaded fields still need individual call-path evidence. Keep the original
flood loan amount and term, actor-scoped delegation, disputed source
windows and missing APOR observations as explicit review items. The
release verifier must retain these holds.
