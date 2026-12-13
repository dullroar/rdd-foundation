#!/usr/bin/env python3
# Run me when: I want to review annotated shortcuts in tracked source files.

"""List shortcut comments in tracked UTF-8 source files."""

import argparse
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import subprocess
import sys


COMMENT_FOR_SUFFIX = {
    ".py": "#", ".sh": "#", ".bash": "#", ".ps1": "#",
    ".js": "//", ".jsx": "//", ".ts": "//", ".tsx": "//",
    ".java": "//", ".c": "//", ".h": "//", ".cc": "//",
    ".cpp": "//", ".hpp": "//", ".cs": "//", ".go": "//",
    ".rs": "//", ".swift": "//", ".kt": "//",
}
MARKER = re.compile(r"^shortcut\s*:", re.IGNORECASE)
VALID = re.compile(r"^shortcut\s*:\s*(.*?)\s*\|\s*revisit\s*:\s*(.*?)\s*$", re.IGNORECASE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if a marker is malformed")
    parser.add_argument("paths", nargs="*", help="repository-relative files or directories")
    args = parser.parse_args()
    try:
        root = Path(subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"], stderr=subprocess.PIPE, text=True
        ).strip()).resolve()
        filters = []
        for value in args.paths:
            path = PurePosixPath(value)
            if path.is_absolute() or PureWindowsPath(value).drive or ".." in path.parts or "\\" in value:
                parser.error(f"path must be repository-relative: {value}")
            filters.append(path.as_posix().rstrip("/") or ".")
        tracked = subprocess.check_output(["git", "-C", str(root), "ls-files", "-z"])
        malformed = False
        for name in sorted(p.decode("utf-8", "surrogateescape") for p in tracked.split(b"\0") if p):
            if filters and not any(f == "." or name == f or name.startswith(f + "/") for f in filters):
                continue
            comment = COMMENT_FOR_SUFFIX.get(Path(name).suffix.lower())
            if comment is None:
                continue
            path = root / name
            # Do not read a symlink or follow a locally replaced parent directory.
            if any((root / Path(*Path(name).parts[:i])).is_symlink()
                   for i in range(1, len(Path(name).parts) + 1)):
                continue
            if not path.resolve().is_relative_to(root) or not path.is_file():
                continue
            data = path.read_bytes()
            if b"\0" in data:
                continue
            try:
                lines = data.decode("utf-8").splitlines()
            except UnicodeDecodeError:
                continue
            for number, line in enumerate(lines, 1):
                stripped = line.lstrip()
                if not stripped.startswith(comment):
                    continue
                content = stripped[len(comment):].strip()
                if not MARKER.match(content):
                    continue
                match = VALID.fullmatch(content)
                if not match or not all(part.strip() for part in match.groups()):
                    print(f"{name}:{number}: malformed shortcut marker")
                    malformed = True
                else:
                    limitation, revisit = (part.strip() for part in match.groups())
                    print(f"{name}:{number}: {limitation} | revisit: {revisit}")
        return 1 if args.check and malformed else 0
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"list_shortcuts: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
