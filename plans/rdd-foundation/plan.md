---
gist: "Read me when: you plan or run rdd-foundation for the Farm Credit RDD suite."
---

# One source for regulations and lender decisions

Start in an independent local copy of repo-template at 7e511d2. The owner chooses the eventual remote and license. Use its checks and layout. Keep the product data-only. The small build tools belong here. Compliance already uses PyYAML and jsonschema. Pin compatible versions for these build tasks and keep the consumers independent of new runtime packages. No automatic source refresh.

## Start here

Read [the lead handoff](reference/handoff.md), [goal](goal.md), [agreement](spec.md), [baseline assessment](reference/assessment.md), [technical decisions](reference/contract.md) and the relevant [regimes](reference/regimes.md). [The frozen inventory](reference/baseline.csv) gives baseline keys and hashes. It is a reconciliation seed, never runtime configuration. The [case inventory](reference/case-inputs.csv) lists native top-level inputs at baseline. Check nested, conditional and new fields directly in the pinned schemas.

Read [the catalog and issue rules](reference/alignment.md), [the 25 lender decisions](reference/lender-decisions.md) and [the issue inventory](reference/issues.csv) before assigning work.

## Execution graph

| Step | Observable result | After | Owner |
|---|---|---|---|
| [01-census](steps/01-census.md) | Freeze the comparison and discover configuration | start | worker |
| [02-sources](steps/02-sources.md) | Build the content-addressed authority archive | 01-census | worker |
| [03-pin](steps/03-pin.md) | Stage and verify actual sources and dated reference files | 02-sources | operator |
| [03a-fca-pdfs](steps/03a-fca-pdfs.md) | Add the recovered FCA memorandum and revised bookletter | 03-pin | operator |
| [03b-dated-sources](steps/03b-dated-sources.md) | Add the dated limit and clock sources found during migration | 03a-fca-pdfs | operator |
| [04-registry](steps/04-registry.md) | Type and validate the single YAML | 01-census | worker |
| [04a-reference-data](steps/04a-reference-data.md) | Validate published reference data as its own value kind | 04-registry | worker |
| [05-regulatory](steps/05-regulatory.md) | Migrate values that derive from authority | 03b-dated-sources, 04a-reference-data | worker |
| [06-policy](steps/06-policy.md) | Migrate decisions of the fictional lender | 05-regulatory | worker |
| [06a-lender](steps/06a-lender.md) | Adopt the 25 lender decisions with dated controls | 06-policy | worker |
| [06b-reader-coverage](steps/06b-reader-coverage.md) | Verify live setting readers against the census | 06a-lender | worker |
| [07-crosswalk](steps/07-crosswalk.md) | Map duties and build the business directory | 03a-fca-pdfs | worker |
| [08-wire](steps/08-wire.md) | Specify the local review exchange and independent answers | 07-crosswalk | worker |
| [09-export](steps/09-export.md) | Build reproducible release files and drift checks | 06b-reader-coverage, 08-wire | worker |
| [09a-issues](steps/09a-issues.md) | Freeze the issue inventory and reconciliation format | 09-export | worker |
| [10-readers](steps/10-readers.md) | Explain who chose each rule and keep the guide current | 09a-issues | worker |
| [11-verify](steps/11-verify.md) | Verify the complete foundation before export | 10-readers | script |

## Scheduling and checks

Only the independent rows may overlap. Each step owns its output paths. Use directory grants narrowly for the relevant changes named in the step. Review all new paths before starting a worker. Shared tables, indexes and final artifacts have ordered writers. The lead can lower concurrency without changing dependencies. Use isolated scratch, databases and browsers. Run `python3 scripts/build_indexes.py` for changed plan, script or memory surfaces and `python3 scripts/check_context.py` after context changes. Generated reader artifacts belong to their named steps. Confirm the actual generator and derived diff before dispatch. New gates that refer to future files are deliverables of that step or a predecessor. Do not try to run them when installing these plans.

The step header supplies the editable files and exact Bash gate. The work and acceptance sections supply the callers, fixtures, expected result and protected behavior. Plan for roughly one to five minutes per focused gate after dependency setup, up to twice that under load. Allow the full timeout for a combined suite. These are scheduling estimates. Check the first timings and adjust concurrency before increasing cost. Use the driver's pause and amendment procedure if another path is required. Rebuild indexes, preflight and preview after each change. Run checks against the final merged revision, not old step worktrees.
