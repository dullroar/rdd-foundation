# Shortcut report

Use a standalone source comment to record a deliberate limitation and the
observable condition that should trigger a review. For example:

```python
# shortcut: load all rows | revisit: input exceeds 100 MB
```

Use `#` for Python (`.py`), shell (`.sh`, `.bash`) and PowerShell (`.ps1`).
Use `//` for `.js`, `.jsx`, `.ts`, `.tsx`, `.java`, `.c`, `.h`, `.cc`,
`.cpp`, `.hpp`, `.cs`, `.go`, `.rs`, `.swift` and `.kt`. The marker must
start the comment. Both values must be nonempty. Marker labels ignore case.
Inline comments, block comments and other file types are outside this release.
The scanner checks lines; it does not parse the syntax of each language. A line
that looks like a marker inside a multiline string can therefore be reported.

Run `python3 scripts/list_shortcuts.py` from the target Git repository. The
report uses tracked files and reads their current worktree content. It skips
binary and non-UTF-8 files, missing files, symbolic links and files under
symbolic link directories. Paths that resolve outside the repository are also
skipped. Untracked and ignored files are not scanned. Output is sorted by
relative path and line. No output means that no markers were found in the
selected files.

Add repository-relative file or directory paths to limit the scan, for example
`python3 scripts/list_shortcuts.py src tests/example.py`. A filter with no
tracked source files gives an empty report. Absolute paths, Windows drive
paths and `..` are not accepted. Filters are literal, not glob patterns.

Malformed markers have a location in the report. To make them fail a check,
run `python3 scripts/list_shortcuts.py --check`. This check is opt-in for a
target repository. Exit code 1 means a malformed marker was found; exit code 2
means the scan could not run. A report cannot determine whether a condition is
useful or whether a shortcut still needs review.
