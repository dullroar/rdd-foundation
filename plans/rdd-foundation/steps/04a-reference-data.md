---
id: 04a-reference-data
status: done
depends_on: [04-registry]
touches:
  - foundation/settings.py
  - schemas/lending.schema.json
  - tests/test_settings.py
  - docs/value-model.md
lane: none
gate: PYTHONPATH=tests python3 -m unittest -v test_settings
requirements: [R2]
claimed_by: codex gpt-6.1-terra
claimed_at: "2026-12-13T19:03:42Z"
evidence: gate passed 2026-12-13 (driver-verified)
---

# Validate published reference data

The regulatory migration found a type gap. The existing schema rejects
`reference_data` at `/settings/6/kind`. Published FHFA limit tables are
dated reference data. Legal rules select the applicable table and read it.

Add the `reference_data` kind to the existing schema, parser and value model.
Require an allowed source ID and preserve per-row source overrides and date
selectors. Preserve the existing law and policy kinds and all their checks.
Keep legal floors limited to law and official interpretation. A reference
dataset must not stand in for a legal floor.

Run the exact gate. Add focused acceptance fixtures for a dated FHFA amount
and a content-addressed table reference. Show that an unknown source, a
decision used as the source or a reference dataset used as a floor fails.
Retain the existing registry tests and context checks.

## Resume notes

None yet.
