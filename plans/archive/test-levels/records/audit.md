# Audit record

base-commit: f73071b5583f1fe706a024455854af774b797d6f
python-version: 3.12.3
suite-command: python3 -c "import io,sys,unittest; s=io.StringIO(); r=unittest.TextTestRunner(stream=s,verbosity=2).run(unittest.defaultTestLoader.discover('tests', pattern='test*.py')); sys.stdout.write(s.getvalue()); sys.exit(not r.wasSuccessful())"
id-format: unittest-verbose
runs: 3
ci-command: context.yml: python3 scripts/secret_guard.py --tracked
ci-command: context.yml: python3 scripts/secret_guard.py --range "$BASE_SHA..$HEAD_SHA"
ci-command: context.yml: python3 -c 'from scripts.check_context import pinned, ensure_environment; print(ensure_environment(*pinned()).parent)' >> "$GITHUB_PATH"
ci-command: context.yml: python3 -m deterministic_controls check --root . --profile ci --format json --report "$RUNNER_TEMP/controls.json"
ci-command: context.yml: python3 scripts/plan_preflight.py --all
ci-command: context.yml: python3 -m pip install -r requirements-build.txt
ci-command: context.yml: python3 -c 'import deterministic_controls'
ci-command: context.yml: python3 -m unittest discover -s tests
run-1-seconds: 70.4
run-1-exit: 0
run-1-ids: 246
run-1-id-hash: d6626e093ca8ae0d
run-2-seconds: 70.4
run-2-exit: 0
run-2-ids: 246
run-2-id-hash: d6626e093ca8ae0d
run-3-seconds: 71.8
run-3-exit: 0
run-3-ids: 246
run-3-id-hash: d6626e093ca8ae0d
report-split: no
median-seconds: 70.4
ids-equal: yes
result: pass

## Notes

- This record replaces the record of step f01-audit. Step f02-declare ran the audit again on its own commit, after it added `tests/test_levels_parity.py` (10 tests). The first record had 236 IDs (hash `b536ba4559821a29`, median 74.2 seconds, base commit `c2b812dfcc991d9f66af4a98761ee77a3cfb76f5`). The 10 added IDs are the tests of `test_levels_parity`. Nothing else changed in the suite.
- The first audit of f01 used the documented suite command with `-v`: `python3 -m unittest discover -v -s tests`. It reported `report-split: yes` (exit 2) and `ids not read`. The suite command above is the buffered form. It prints the runner report after the suite. Both commands use the same discovery (start dir `tests`, pattern `test*.py`). The hosted workflow runs `python3 -m unittest discover -s tests` without `-v`.
- Tests that hosted CI does not run: none. The hosted command and the audit command find the same tests.
- Commands not run on the host: `python3 scripts/secret_guard.py --range "$BASE_SHA..$HEAD_SHA"` (pull request only, needs real base and head commits), the controls install that writes to `$GITHUB_PATH`, and `python3 -m pip install -r requirements-build.txt`. The audit does not run them. They are not part of the suite.
