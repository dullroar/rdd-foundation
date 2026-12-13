# Directory work in progress

`foundation.catalog.DOMAINS` is an ordered navigation index. The policy auditor
is separate. `domains_for_legacy_id` maps a historical LOS grouping to zero or
more domain headings. A grouping is not a duty match and cannot determine an
individual result. E-SIGN is cross-cutting and has no single legacy group.

The native trace inventory retains 387 Compliance rows and 458 LOS rows,
including 240 numbered rows and 218 rule-like tags. The separate deferred
inventory retains 27 reasons. These are counts of source rows, not coverage.
The Compliance trace includes 30 policy auditor requirements. The other 357
are domain requirements. The inventory preserves the pinned matrix fields;
it does not establish that a listed LOS reference is an equivalent duty.

This is not a completed crosswalk. Individual fact and timing locators,
verified duty links, gap ownership and regression cases still need work.
Do not use the index to claim coverage or to compare decisions.

The current eCFR landing pages returned an access interstitial in the
orchestrator's environment. `FALLBACK_AUTHORITIES` supplies separately
checked official reader links. The GovInfo links name their dated edition;
they do not replace the archive's pinned legal source. The primary E-SIGN
link uses the 2024 U.S. Code because the earlier House link returned 404.
`SUPPLEMENTAL_AUTHORITIES` lists valuation copies, FCRA section 615 and YBS
guidance. Live access can change and does not establish legal applicability.

`load_mapping(root)` validates all 845 rows against the retained native
inventory and archive. Fourteen Compliance requirements have pinned LOS
references. Each link is a trace reference, with equivalence unproved. The
mapping preserves both directions, native code and test paths. It links each
Compliance requirement to its specification section and its archive source
IDs. Fact, timing, basis and authority locators point to the same native
section until a narrower locator is assessed; they are not extracted facts.
Issue links are domain-level discovery aids, not assertions that every issue
applies to every row.

`open_mapping_gaps(root)` lists 788 unresolved rows, 27 unsupported LOS
deferred rows and 30 separate policy-auditor rows. Owners are initial domain
or implementation leads. These labels do not prove that an unresolved row
has no peer. The individual assessments need evidenced duty-level results.
The historical 17-row report directory is in `catalog/legacy-reports.json`.

`catalog/los-duty-facets.json` adds source-backed duty facets for the named
HPML, YBS, Regulation B, monitoring, ATR, TRID, E-SIGN, lending-limit and
borrower-rights paths. The AR-07 facets keep ECOA and VMI separate. Related
native requirements are candidates, not proven equivalent obligations.
The LOS specification identifies 94 `AT-` rows as acceptance cases; they
are classified as tests rather than legal duties. The remaining 301 rows
have sourced role dispositions in `catalog/los-source-dispositions.json`.
These include shared facts, actions, controls and unresolved scope. They
retain the actual definition, trace, code and test locators. The 34 native
group memberships are navigation evidence, not duty equivalence. A shared
workflow gate remains cross-cutting even when one group lists it.

Role dispositions do not resolve peer duties. In particular, absence of a
peer link does not establish a one-sided legal obligation. Compare the same
subject, act, source, evidence and time before changing the unresolved state.
The FCA YBS bookletter and HVCRE memorandum are now in the archive as
`ybs-bl-040` and `hvcre-memo`; their presence does not settle applicability.

`catalog/assessed-gaps.json` records a separate one-sided ECOA valuation-copy
gap with the source and its owner. `catalog/assessment-probes.json` retains
the four assessment probes and their expected follow-up. They are historical
observations, not new reruns. The independent native split and withdrawal
probes are reproducible with `catalog/native_probes.py` from the pinned
Compliance checkout with that checkout and its tests on `PYTHONPATH`. The
directory test reruns those probes when `RDD_COMPLIANCE_BASE` is set. Without
that variable it checks only the recorded outputs and catalog IDs. It does
not prove that one shared loan produced those independent results.
