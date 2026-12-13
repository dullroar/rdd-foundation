---
id: 03b-dated-sources
status: done
depends_on: [03a-fca-pdfs]
touches:
  - authorities/**
  - inventory/acquisition.csv
  - inventory/source-requests.csv
lane: none
gate: python3 scripts/rdd_sources.py --check && python3 -c 'import json; from pathlib import Path; ids = set(row["request_id"] for row in json.loads(Path("authorities/index.json").read_bytes())["requests"] if row["status"] == "acquired"); assert {"fhfa-county-2026", "hmda-1003-5", "hmda-1003-5-interpretations", "federal-holidays-6103", "hvcre-ltv-correction-2026"} <= ids'
requirements: [R1]
agent: operator
claimed_by: operator
claimed_at: "2026-12-13T19:36:09Z"
evidence: gate passed 2026-12-13 (operator step, driver-verified)
---

# Add dated limit and reporting sources

Step 05 found that the archive lacked the 2026 FHFA county and unit table
and the controlling HMDA reporting section. Add the published workbook,
the Regulation C text and official interpretations, the legal public
holiday statute and the FCA correction for the HVCRE limit table. Keep the
legal calendar separate from the lender's observed closures.

Rebuild the archive in an empty staging directory. Check it offline. Compare
the candidate with the previous archive. Add exactly the five new source
records and keep every previous request, mapping and source object.

## Resume notes

The rebuilt index SHA-256 is
`da40db05421eb376e5100534a2c2d5e03424172160bdd9dd2bd1b96a6bc25407`.
Its 225 objects include every byte from the 220-object predecessor. All 178
native mappings match. Thirty-one of 34 requests have local source bytes.
The three earlier unsupported requests keep their distinct reasons.

The previous 05 attempt failed on the missing 2026 county workbook. This
step supplies that source and the other dated references. Reopen 05 with
its saved work and rerun its unchanged gate. Preserve missing future APOR
observations, unresolved applicability and the remaining code review.
