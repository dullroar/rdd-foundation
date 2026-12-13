# Verification

## Local candidate and coverage

On 2026-12-12, the clean integrated candidate was
`46543f262379c8465bd25d2b04745dd32008a3ee`. `git status --porcelain`
was empty and `git rev-parse --is-shallow-repository` returned `false`.
On that candidate, `python3 -m unittest discover -s tests` passed 99 tests
in 11.150 seconds with no skips. This is one local sample, not a hosted run.

The published baseline revision is `00d7c0921182509e9b17d184227c50b2ca451674`.
Its hosted context job ran `python3 tests/test_list_shortcuts.py`, which has
five tests. The file is unchanged at the candidate. Discovery retains those
five tests and their assertions. Baseline local discovery ran 91 tests. Thus
86 baseline tests were outside the old hosted test command, and eight tests
were added in this plan. The 99-test suite includes both groups. Test counts
do not measure the number of assertions or the cost of each test.

Discovery covers shortcut, preflight, workflow, /prit, secret guard, context
shim, and fresh and old copy smoke tests. The trusted `context` workflow and
its named `context` job produce the required current-head evidence. The
tracked-file and PR commit-range secret scans have different inputs. Pinned
CI controls, plan preflight and the controls report remain separate checks
or outputs. The full head checkout keeps history and does not persist credentials.

The full template history and pinned controls permit both smoke classes to
run. A new repository can lack the adoption history and skip the old-copy
test. Step 01 recorded one such skip in a scratch new-repository simulation;
verify that path separately when the template adoption history is unavailable.

## Setup and timing

Step 01 replaced repeated bare remote initialization, seed clone, commit,
push and work clone with one immutable module seed. Each test copies the seed
to a temporary directory without shared Git object hard links. The isolation
test changes a copied remote and fake host state, then checks the seed and a
second copy. The fake host and mutable refs remain per case.

Three warm local focused samples of
`python3 -m unittest discover -s tests -p test_prit.py` passed 38 baseline
tests in 3.75, 3.82 and 3.70 seconds, median 3.75 seconds. After the fixture
change, they passed 39 tests in 2.97, 2.87 and 2.91 seconds, median 2.91
seconds. The latter includes the new isolation test. These samples precede
the merge-evidence tests and are not timings for the final 99-test suite.
The local baseline full suite took 10.32 seconds for 91 tests; the final
sample adds coverage, so the difference does not isolate setup savings.

The old hosted context job took about 9 seconds after scheduling, including
5 seconds for pinned controls installation. It ran only the five shortcut
tests. A hosted run of the integrated candidate is still needed to measure
the complete workflow and confirm its exact current-head evidence. No hosted
speed improvement is established. See [baseline](baseline.md) and
[step 01 evidence](steps/01-ci-fixtures.md) for the original samples and limits.
