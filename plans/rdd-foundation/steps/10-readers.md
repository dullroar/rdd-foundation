---
id: 10-readers
status: pending
depends_on: [09a-issues]
touches:
  - README.md
  - docs/README.md
  - docs/release.md
  - docs/coverage.md
  - AGENTS.md
  - CLAUDE.md
  - memory/**
  - scripts/AGENTS.md
  - scripts/check_rdd_docs.py
  - tests/test_rdd_docs.py
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_rdd_docs && python3 scripts/check_rdd_docs.py && python3 scripts/build_indexes.py --check && python3 scripts/check_context.py
requirements: [R4]
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Explain who chose each rule and keep the guide current

## Inputs and boundaries

Read the root agent contract, this plan's goal, spec and [shared decisions](../reference/contract.md). Use [the review](../reference/assessment.md) and [edge cases](../reference/regimes.md) for this scope. Apply [the issue rules](../reference/alignment.md) and [lender decisions](../reference/lender-decisions.md) to the assigned [seed rows](../reference/issues.csv). The predecessors in the header supply the working files. Confirm their revisions. Trace the listed paths to the reader, generated copies and failure path before editing. If a path or expectation is missing, record the exact amendment needed. Preserve protected tests and all files outside scope.

## Work

Replace template marketing with a plain-language WHY, a law vs policy story, scope and review limits, the entire acronym directory and links to both POCs. Keep build and release instructions in docs. Add a directory checker reusable against each consumer export. Demonstrate a missing heading and wrong hyperlink fail. Update agent routing and memory for sources, review decisions, effective windows and promotion. Inspect CLAUDE.md forwarding and generated indexes. Check all current docs for template residue and archive-safe links. Use the canonical 18-entry list, plus the separate auditor policy. Align AGENTS, memory, indexes, current docs and any counts with the checked release. Distinguish legacy group counts, known limitations, policy decisions and actual tests. Link the current issue and policy evidence. Preserve dated historical records.

## Acceptance

An examiner can find the applicable paragraph and a lender can identify which choice it controls. Validate every expansion and link. All manual and generated indexes agree. No unexplained stale guidance.

The exact Bash gate is in the header. Use isolated temporary files and synthetic data. For a new test module require actual executed assertions. Record any missing verification, remaining risk and next command. Do not claim completion on an empty discovery run. Keep the gate unchanged. Follow the driver for status and evidence.

## Resume notes

None yet.
