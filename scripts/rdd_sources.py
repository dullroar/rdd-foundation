#!/usr/bin/env python3
"""Import and check the offline authority archive.

Run me when: I stage or verify the RDD authority archive.
"""

import argparse
import csv
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from foundation import sources

PINS = {"RDD_LOS_BASE": "a6524b643334cd856f5235e09a86f9e7f846d0db",
        "RDD_COMPLIANCE_BASE": "2878a0cb6e3abfe352712c4ed22a962b335e15ef"}
LEDGER = ROOT / "inventory/source-requests.csv"
ARCHIVE = ROOT / "authorities"
ACQUISITION = ROOT / "inventory/acquisition.csv"


def baseline(variable, pin):
    value = os.environ.get(variable, "")
    if not value or not Path(value).is_absolute():
        raise ValueError(f"{variable} must name an absolute baseline")
    root = Path(value).resolve(strict=True)
    def git(*args):
        return subprocess.run(["git", "-C", str(root), *args], check=True,
                              capture_output=True, text=True).stdout.strip()
    if git("rev-parse", "HEAD") != pin or git("status", "--porcelain", "--untracked-files=all"):
        raise ValueError(f"{variable} must be clean at its pinned revision")
    return root


def acquisition(entries):
    out = io.StringIO(newline="")
    fields = ["request_id", "status", "sha256", "reason", "follow_up"]
    writer = csv.DictWriter(out, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for entry in sorted(entries, key=lambda e: e["request_id"]):
        writer.writerow({key: entry.get(key, "") for key in fields})
    return out.getvalue().encode()


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check-requests", action="store_true")
    mode.add_argument("--import", dest="do_import", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    ledger = sources.read_requests(LEDGER)
    if args.check_requests:
        print(f"Validated {len(ledger)} source requests.")
        return
    if args.do_import:
        if ARCHIVE.exists() or ACQUISITION.exists():
            raise ValueError("archive or acquisition ledger exists; silent replacement is forbidden")
        roots = [baseline(k, v) for k, v in PINS.items()]
        stage = os.environ.get("RDD_SOURCE_STAGE", "")
        if not stage or not Path(stage).is_absolute():
            raise ValueError("RDD_SOURCE_STAGE must name an absolute directory")
        index, objects = sources.build(*roots, stage, ledger)
        sources.check_seed(index, ROOT / "plans/rdd-foundation/reference/baseline.csv")
        with tempfile.TemporaryDirectory(dir=ROOT, prefix=".sources-") as temp:
            temp = Path(temp)
            (temp / "objects").mkdir()
            for sha, data in sorted(objects.items()):
                (temp / "objects" / sha).write_bytes(data)
            (temp / "index.json").write_text(json.dumps(index, sort_keys=True, indent=2, default=str) + "\n", encoding="utf-8")
            # Validate integrity even when required acquisitions remain open.
            sources.verify(index, temp, ledger, require_complete=False)
            data = acquisition(index["requests"])
            temp.rename(ARCHIVE)
            try:
                ACQUISITION.write_bytes(data)
            except OSError:
                # Never silently reuse a partially installed archive.
                raise ValueError("archive installed but acquisition ledger write failed; inspect before retry")
        print(f"Imported {len(index['records'])} historical mappings and {len(index['requests'])} requests.")
        return
    index = sources.load_json(sources.safe_file(ARCHIVE, "index.json").read_text(encoding="utf-8"))
    sources.verify(index, ARCHIVE, ledger)
    sources.check_seed(index, ROOT / "plans/rdd-foundation/reference/baseline.csv")
    if ACQUISITION.read_bytes() != acquisition(index["requests"]):
        raise ValueError("acquisition ledger differs from archive index")
    print("Archive and source requests verified offline.")


if __name__ == "__main__":
    try:
        run()
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        print(f"Source archive failed: {exc}", file=sys.stderr)
        sys.exit(1)
