# Lending value model

The editable registry is `config/lending.yaml`. Steps 05 and 06 populate it.
The registry does not establish legal correctness. The source archive and the
decision inventory establish which references exist. The caller must supply
their exact ID sets to `load_registry(path, allowed_source_ids,
allowed_decision_ids)`. The loader rejects an ID outside the applicable set.
Law, interpretation, guidance and reference data use source IDs. Adoption,
policy, synthetic and unresolved records use decision IDs. The caller must also check citations,
source bytes, review status and the mapping from each duty to its settings.
The registry cannot infer that mapping or discover an omitted legal floor.

Use `reference_data` for published data such as a dated FHFA loan limit or
an external county table. It is a distinct kind, not law, interpretation or
guidance. A legal rule can select a dataset, but the dataset cannot serve as
a binding legal floor. For a large table, an object can record its digest,
format and selector details. The registry checks the object shape only. The
caller must verify the digest against the archived bytes and validate the
table's selectors and contents before use. An unknown dataset or a date gap
requires review; do not substitute a different dataset or year.

## Structure

The schema is `schemas/lending.schema.json`. The root contains quoted version
`"1"` and a `settings` list. Each setting has a unique `key`, `kind`, `type`,
`unit`, `selector`, `scope`, `reference`, nonempty `consumers` and `tests`,
and a nonempty `rows` list. A row has a unique `id`, inclusive `start`,
exclusive `end`, `status`, `rationale`, `review` and `predecessor`. A row may
override the setting's `reference` with another ID of the same reference kind.
Use this for annual sources or amended decisions under one stable key. The
loader checks the default and each override against the applicable ID set.
Lookup returns the selected reference. Use an empty string for no predecessor.
A predecessor names another row of the same setting and must end no later than
the successor starts. Chains cannot cycle. Use `known` with `value`, or `unknown` without
`value`. Keep unknown evidence and its rationale; do not invent a value.
Use a distinct setting for each scope. Keep review state
separate from kind. Use a source record and citation in the archive for each
authority; a setting reference alone is not proof of a legal conclusion.

All scalar values are strings. Quote dates, numbers, booleans and version in
YAML. Implicit non-string scalars, duplicate keys, merge keys, aliases and
uncontrolled tags fail. Unknown schema keys fail. Decimal and integer values
use plain decimal notation, not floats, exponents or separators. Optional
`minimum`, `maximum` and `operator` define numeric bounds and comparison.
Choices need an explicit `choices` list. A calendar is a list of distinct ISO
dates. A table is an ordered list of maps; an object is a map. Nested values
are strings, lists or maps. Domain readers must validate the columns, order,
semantics and completeness of each table or object; this model does not
execute a rule language. Consumers must use exact decimal arithmetic.

```yaml
version: "1"
settings:
  - key: example.limit
    kind: law
    type: decimal
    unit: USD
    selector: event_date
    scope: loan
    reference: SRC-example
    consumers: [los, review]
    tests: [example-boundary]
    operator: le
    minimum: "0"
    rows:
      - id: example-2026
        start: "2026-01-01"
        end: "2027-01-01"
        status: known
        value: "350000.00"
        rationale: Synthetic example only
        review: example
        predecessor: ""
```

## Dates and selection

Rows for one setting cannot overlap. Order does not select a row. Gaps are
allowed and return `review_required`; no value carries forward. Set `end` to
`ongoing` only when the source or decision expressly has no end date. It is an
explicit open end, not a default for a missing end or unsupported period. A
missing `end` is invalid. A later row cannot overlap an ongoing row; amend the
earlier end when evidence establishes the change. `lookup(key,
selector, as_of, scope)` takes an explicit ISO date, matching selector and
scope. It returns `known` with value, row, kind and reference, or `review_required` with
a reason. A missing setting, wrong scope or selector, unknown row or unresolved
kind requires review. Selectors are `recorded_date`, `effective_date`,
`event_date`, `review_date`, `application_date`, `receipt_date`,
`decision_date`, `rate_set_date`, `consummation_date`, `origination_date`,
`settlement_date` and `booking_date`. Use the concrete event selector when
the duty names that event. The caller must obtain the correct date for
the duty. It must not substitute another clock. For an event instant,
`event_local_date` requires an offset and an IANA time zone. Convert an LOS
inclusive end with `inclusive_end_to_exclusive`; it handles leap and year
boundaries and rejects overflow.

## Authority and policy

Keep a legal setting and a lender policy as distinct keys. A policy or
adoption may declare `floor` as a law or official interpretation key and `restriction` as
`minimum`, `maximum` or `required`. They must have the same type, unit, scope
and date selector. In every overlapping known window, the loader rejects a
weaker policy. At lookup a policy also requires a known floor for that date;
a gap or unresolved floor requires review. `minimum` means the policy value
must be at least the authority value; `maximum` means at most. `required`
means a true legal duty cannot be set to false. Use these only where that
comparison expresses the specific duty. Guidance and institution adoption
are separate from binding legal floors. Record guidance separately and use
an explicit adoption or policy when the lender elects to follow it. More stringent policy keeps its
policy label. Synthetic scenarios do not override authority or policy.

Mandatory safeguards also stay in consumer code. The reserved keys
`control.mi2` and `control.dual_control`, when present and known, cannot be
false. This check does not make the presence of those keys or other safeguards
optional. Steps 05 and 06 must reconcile each applicable obligation, attach
the correct floor where a comparison is valid, and test that the consumers
enforce mandatory controls even when a setting is absent or unknown.

`convert_rate` converts basis points and percentage points exactly. Percent
is a separate quantity from a rate difference and cannot be converted to a
percentage point by this function. No money, time or other implicit unit
conversion is supported. A caller must not compare values with different
units or assume that the same number has the same meaning in different scopes.
Supported units also include `month`, `count` and `ratio`. These names do not
define a conversion between calendar months, days or other units.

Lookup returns a copy of a structured value. The `data` and `settings`
properties also return independent copies for projection. Changes to these
copies cannot change the validated registry. Validate a new registry after
any intended edit.
