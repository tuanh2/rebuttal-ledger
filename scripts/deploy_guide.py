"""Deployment helper for RebuttalLedger on GenLayer StudioNet."""

import subprocess
import sys


def main() -> int:
    cmds = [
        ["genvm-lint", "check", "contracts/RebuttalLedger.py"],
        ["pytest", "tests", "-v"],
        ["genlayer", "network", "info"],
        ["genlayer", "deploy", "--contract", "contracts/RebuttalLedger.py"],
    ]
    for cmd in cmds:
        print(f"Running: {' '.join(cmd)}")
        res = subprocess.run(cmd)
        if res.returncode != 0:
            return res.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
