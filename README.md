# rdd-foundation

The Farm Credit regulation-driven development suite uses a shared foundation so that origination and file review can evaluate the same rules against the same dated sources and lender decisions.

## Plan

The [foundation plan](./plans/rdd-foundation/plan.md) defines the shared release for [compliance_poc](https://github.com/dullroar/compliance_poc) and [reg-driven-los-poc](https://github.com/dullroar/reg-driven-los-poc). Implementation is pending.

## Layout

| Path | Purpose |
| --- | --- |
| [AGENTS.md](./AGENTS.md) | Rules for agents. `CLAUDE.md` points to it. |
| [docs/](./docs/README.md) | Documents for humans. |
| [memory/](./memory/AGENTS.md) | Facts for agents. One file for each fact. |
| [plans/](./plans/AGENTS.md) | Work plans, run by agents. |
| [scripts/](./scripts/AGENTS.md) | Scripts for agents and CI. |
| `Dockerfile` | Ubuntu environment for the project. Delete it for Windows-only projects. |

## Checks

```bash
python3 scripts/build_indexes.py   # rebuild the generated indexes
python3 scripts/check_context.py   # run all checks
```

## Run the plans

Use [ralph-looper](https://github.com/dullroar/ralph-looper). See [docs/ralph-looper.md](./docs/ralph-looper.md).

## License

MIT. See [LICENSE](./LICENSE).

## Acknowledgement

Some ideas here were taken from [Ponytail](https://github.com/DietrichGebert/ponytail) with great gratitude.
