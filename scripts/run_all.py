"""Rebuild the investigation offline from archived inputs, then validate it."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys

from corpus import ROOT


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="smoke run; replaces full statistical results with lower-resolution ones")
    args = parser.parse_args()
    commands = [["scripts/corpus.py"], ["scripts/spatial.py"], ["scripts/structure.py"],
                ["scripts/cipher_models.py"], ["scripts/wheel_constraints.py"], ["scripts/deck_model.py"],
                ["scripts/construction.py"],
                ["-m", "unittest", "discover", "-s", "tests", "-v"]]
    if args.quick:
        commands[2] += ["--trials", "100", "--spatial-trials", "10", "--isomorph-trials", "10"]
        commands[6] += ["--trials", "100"]
    for command in commands:
        print("Running: " + " ".join([sys.executable, *command]), flush=True)
        subprocess.run([sys.executable, "-X", "utf8", *command], cwd=ROOT, check=True)
    outputs = sorted((ROOT / "results").glob("*")) + sorted((ROOT / "data/derived").glob("*"))
    hashes = {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in outputs if p.is_file() and p.name != "reproduction.json"}
    reproduction = {"python": platform.python_version(), "quick": args.quick,
                    "commands": commands, "output_sha256": hashes}
    (ROOT / "results/reproduction.json").write_text(json.dumps(reproduction, indent=2) + "\n", "utf-8", newline="\n")
    print("All experiments and verification passed.")


if __name__ == "__main__":
    main()
