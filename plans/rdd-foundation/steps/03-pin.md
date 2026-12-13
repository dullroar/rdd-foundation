---
id: 03-pin
status: pending
depends_on: [02-sources]
touches:
  - authorities/**
  - inventory/acquisition.csv
lane: none
gate: python3 scripts/rdd_sources.py --check
requirements: [R1]
agent: operator
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Stage and verify actual sources and dated reference files

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Operator only. Acquire authoritative public bytes for gaps in the request ledger where allowed. Use the source access memory. Stage them in RDD_SOURCE_STAGE with retrieval and reuse records. Run python3 scripts/rdd_sources.py --import on the plan branch against that directory and the two baselines. Preserve all original bytes and manifests as immutable history. Check official citation landing pages. Require the new Reg B text and interpretations before coding that duty. If a release year is missing keep its cells explicitly unsupported. Record reason, rights and dated follow-up. No scraped substitute or unverified quote. Commit approved bytes and ledger then resume. Include the D25 memorandum and FAQ, YBS bookletter and pricing sources in the acquisition record. Distinguish acquired text from a secondary report. Track source and applicability gaps individually.

## Acceptance

All 158 original raw paths resolve to 143 verified distinct hashes at baseline. Preserve the 20 remaining manifest entries, including policy, as historical inputs. Every request is accounted for. Missing required authority blocks the affected release gate. The offline check rehashes and verifies every mapping.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

None yet.
