"""CLI interaction helper for RebuttalLedger using genlayer CLI."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Interact with deployed RebuttalLedger contract")
    parser.add_argument("--contract", required=True, help="Deployed StudioNet contract address")
    parser.add_argument("--action", choices=["totals", "list", "hash-sample"], default="totals")
    parser.add_argument("--file", default="samples/manuscript_revised.md")
    args = parser.parse_args()

    if args.action == "hash-sample":
        print(json.dumps({"file": args.file, "sha256": hashlib.sha256(Path(args.file).read_bytes()).hexdigest()}, indent=2))
        return
    if args.action == "totals":
        subprocess.run(["genlayer", "call", args.contract, "get_totals"], check=True)
    elif args.action == "list":
        subprocess.run(["genlayer", "call", args.contract, "list_cases"], check=True)


if __name__ == "__main__":
    main()
