# Template baseline

The input is the published template revision `00d7c0921182509e9b17d184227c50b2ca451674`.
The [context job for template PR 12](https://github.com/dullroar/repo-template/actions/runs/48994395225/job/150696064877)
completed in about 9 seconds after scheduling. The pinned controls install
took 5 seconds. The test command ran only the shortcut report tests.
The tracked-file and commit-range secret checks have distinct inputs.

On a local Linux host with the pinned controls cached,
`python3 -m unittest discover -s tests` passed 91 tests without skips in
one sample of 10.32 seconds. Three focused runs of
`python3 -m unittest discover -s tests -p test_prit.py` passed 38 tests
each in 3.75, 3.82 and 3.70 seconds (wall median 3.75 seconds).
These are local warm-cache samples, not hosted comparisons.
The fixture constructs a bare remote, seeds it, and clones a worktree
for each PR script test. Measure the seed setup count and keep each test's
mutable refs and fake host state isolated when reusing the seed.
