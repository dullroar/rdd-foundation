---
id: 03a-fca-pdfs
status: done
depends_on: [03-pin]
touches:
  - authorities/**
  - inventory/acquisition.csv
lane: none
gate: python3 scripts/rdd_sources.py --check && python3 -c 'import json; from pathlib import Path; records = dict((item["request_id"], item) for item in json.loads(Path("authorities/index.json").read_bytes())["requests"]); assert records["hvcre-memo"]["status"] == records["ybs-bl-040"]["status"] == "acquired"; assert records["hvcre-memo"]["sha256"] == "ca038b2165257323e5f60dcc8013ecae42a6897076478d4a970d3c61b0b8c5be"; assert records["ybs-bl-040"]["sha256"] == "9a68c1731d85c208bc9e2bec1f438e3e3336478285f442ec213f61d403a02ced"'
requirements: [R1]
agent: operator
claimed_by: operator
claimed_at: "2026-12-13T19:01:00Z"
evidence: gate passed 2026-12-13 (operator step, driver-verified)
---

# Add two FCA public source captures

The original FCA PDF endpoint timed out during step 03. Public archives now
supply PDF bytes for the exact two FCA URLs. Record the FCA source URL, the
archive retrieval URL, the date and the verification result.

Rebuild in a separate empty staging destination, then check the archive
offline. Compare the old and new records and object lists. Add exactly the
two PDF objects and update their request status. Preserve every prior object
and native mapping. Retain the distinction between a source acquisition and
a decision about how that source applies.

## Resume notes

The operator rebuilt and checked the candidate archive on 2026-12-13. The
candidate index SHA-256 is
`a023346155e59050ebb6b2100eae8f4eb4bd48f83137717e7045dccefd4dc8ad`.
All 218 original objects and every native mapping matched. The candidate adds
exactly two objects. The original direct endpoints still timed out during
the checks. The staged PDFs came from these public captures.

- [October 16, 2024 HVCRE memorandum](https://web.archive.org/web/20260715155925id_/https://ww3.fca.gov/readingrm/infomemo/Lists/InformationMemorandums/Attachments/303/ImplementationDateHVCREFinalRuleInfoMemo.pdf).
  Verified the title, issue date, two pages and operative text. Independent
  evidence of the direct endpoint's byte digest remains unavailable.
- [December 29, 2023 revised BL-040](https://web.archive.org/web/20250529140755id_/https://ww3.fca.gov/readingrm/Handbook/FCA%20Bookletters/BL-040%20REVISED.pdf).
  The SHA-256 exactly matches the prior audit. The PDF has nine pages.

Keep the HVCRE rule's pre-2025 exclusion separate from the guidance on the
2026 implementation date and material changes. Preserve the BL-040 income
measure and its 2024 transition. Check the application of each source in the
step that uses it.
