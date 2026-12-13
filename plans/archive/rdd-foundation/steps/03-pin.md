---
id: 03-pin
status: done
depends_on: [02-sources]
touches:
  - authorities/**
  - inventory/acquisition.csv
lane: none
gate: python3 scripts/rdd_sources.py --check
requirements: [R1]
agent: operator
claimed_by: operator
claimed_at: "2026-12-13T18:36:34Z"
evidence: gate passed 2026-12-13 (operator step, driver-verified)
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

On 2026-12-13 the operator imported the exact staged bytes and checked the
archive offline. The archive has 218 objects. It preserves 178 native source
mappings, including 158 raw paths with 143 distinct byte digests and 20
additional pack inputs. The original manifests, the builder records and the
LOS source tables remain separately addressable. The archive index SHA-256 is
`f57be11897ae80453e4bf47870106a9255d38effc97c40aa5e9e1cb9c96edeb7`.

Of 29 acquisition requests, 24 have verified local bytes. They include the
Regulation B valuation-copy text and interpretations, the dated 2026 and 2027
HPML rules, FHFA national and 2027 county limits, and the 2026 and 2027 filing
guides. The new records carry a local archive and verification reuse decision.

Two FCA PDF requests remain unavailable. Keep open the affected parts of D06
and D25 until the original revised BL-040 and HVCRE memorandum can be verified.
The archive contains the FCA FAQs as separate sources. February 2027 APOR
observations remain unsupported until published. The legacy APOR tables and
secondary Cornell copy have unresolved reuse rights. The acquisition ledger
records each reason and follow-up. Keep these limits visible in derived data.

Git reports original whitespace in the source objects. Their byte digests
verify against the source records. The authored index, ledger and step text
pass the whitespace check. The staged secret guard found zero findings and
reported eleven objects as binary. The offline archive check rehashed all
eleven objects.
