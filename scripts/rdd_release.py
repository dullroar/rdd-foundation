#!/usr/bin/env python3
# Run me when: I build, verify or reproduce an offline RDD foundation release.
"""Build and verify a local RDD suite data bundle."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from foundation.release import check, export  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--export', metavar='DIR')
    modes.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.export:
        result = export(ROOT, args.export)
    else:
        result = check(ROOT)
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        print(f'Release failed: {exc}', file=sys.stderr)
        sys.exit(1)
