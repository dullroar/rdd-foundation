#!/usr/bin/env python3
"""Generate or check the frozen census from the two staged baseline trees.

Run me when: I need to generate or check the RDD foundation census.
"""

import argparse
import csv
import io
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "plans/archive/rdd-foundation/reference"
INVENTORY = ROOT / "inventory"


def render_baseline(baseline):
    """Render stable JSON bytes for the committed baseline."""
    return (json.dumps(baseline, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def render_candidates(candidates, fields):
    """Render stable CSV bytes in the core's declared column order."""
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(candidates)
    return stream.getvalue().encode("utf-8")


def compare_outputs(outputs, destination):
    """Return the names of missing or different outputs without writing them."""
    mismatches = []
    for name, content in outputs.items():
        try:
            actual = (destination / name).read_bytes()
        except FileNotFoundError:
            mismatches.append(name)
        else:
            if actual != content:
                mismatches.append(name)
    return mismatches


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="compare against committed outputs")
    mode.add_argument("--write", action="store_true", help="write generated outputs")
    args = parser.parse_args(argv)
    roots = []
    for variable in ("RDD_LOS_BASE", "RDD_COMPLIANCE_BASE"):
        value = os.environ.get(variable)
        if not value:
            parser.error(f"{variable} must name a staged baseline directory")
        path = Path(value).expanduser().resolve()
        if not path.is_dir():
            parser.error(f"{variable} is not a directory: {path}")
        roots.append(path)

    # Direct execution puts scripts/, rather than the repository root, on sys.path.
    sys.path.insert(0, str(ROOT))
    try:
        for variable, path in zip(("RDD_LOS_BASE", "RDD_COMPLIANCE_BASE"), roots):
            status = subprocess.run(["git", "-C", str(path), "status", "--porcelain",
                                     "--untracked-files=all"],
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if status.returncode:
                raise ValueError(f"{variable} must name a readable Git checkout; "
                                 "stage a clean checkout of the pinned revision")
            if status.stdout:
                raise ValueError(f"{variable} has uncommitted or untracked files; "
                                 "stage a clean checkout of the pinned revision")
        from foundation.census import CANDIDATE_FIELDS, build_census

        baseline, candidates = build_census(*roots, REFERENCE)
        outputs = {"baseline.json": render_baseline(baseline),
                   "candidates.csv": render_candidates(candidates, CANDIDATE_FIELDS)}
        if args.check:
            mismatches = compare_outputs(outputs, INVENTORY)
            if mismatches:
                print("Census mismatch or missing output: " + ", ".join(mismatches), file=sys.stderr)
                return 1
            print("Census outputs match.")
        else:
            INVENTORY.mkdir(parents=True, exist_ok=True)
            for name, content in outputs.items():
                (INVENTORY / name).write_bytes(content)
            print("Census outputs written.")
    except (OSError, ValueError, KeyError, ImportError) as exc:
        print(f"Census failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
