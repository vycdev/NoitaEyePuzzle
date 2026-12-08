#!/usr/bin/env python3
"""Mutation control for run_property_2319.py.

Copies pairreplay.py, breaks one rule at a time, and expects the randomised
differential test to fail.  A test that passes on a broken program proves
nothing, so each mutant is a required control.  All mutants are written to the
ignored generated area; the real program is never modified.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GEN = HERE / "generated" / "mutants"
SOURCE = (HERE / "pairreplay.py").read_text(encoding="utf-8")
PROPERTY = HERE / "run_property_2319.py"

MUTANTS = {
    "global-removal": (
        "                occurrences[wid].discard(pair)\n",
        "                for _other in occurrences:\n"
        "                    occurrences[_other].discard(pair)\n",
    ),
    "no-widening": (
        "                    span[1] = min(span[1], pair[1])\n"
        "                    span[3] = min(span[3], pair[3])\n"
        "                    span[4] = max(span[4], pair[1] + 1)\n"
        "                    span[5] = max(span[5], pair[3] + 1)\n",
        "                    pass\n",
    ),
    "ignore-declared-loss": (
        "        if lost != declared:\n",
        "        if False:\n",
    ),
}


def main() -> int:
    GEN.mkdir(parents=True, exist_ok=True)
    rows = [("mutant", "rule broken", "expected", "observed", "verdict")]
    ok_all = True
    for name, (old, new) in MUTANTS.items():
        if old not in SOURCE:
            rows.append((name, "patch target", "present", "MISSING", "ERROR"))
            ok_all = False
            continue
        target = GEN / f"pairreplay_{name}.py"
        target.write_text(SOURCE.replace(old, new, 1), encoding="utf-8")
        env = dict(os.environ, PAIRREPLAY=str(target))
        proc = subprocess.run([sys.executable, str(PROPERTY)], env=env,
                              capture_output=True, text=True)
        summary = dict(
            line.split("\t") for line in proc.stdout.strip().splitlines() if "\t" in line
        )
        failed = int(summary.get("fail", "0"))
        caught = proc.returncode != 0 and failed > 0
        rows.append((name, old.strip().splitlines()[0][:44], "test fails",
                     f"exit {proc.returncode}, {failed}/{summary.get('cases', '?')} cases fail",
                     "PASS" if caught else "FAIL"))
        ok_all = ok_all and caught
    table = HERE / "controls_mutants_2319.tsv"
    table.write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
    # Restore the clean suite table, so the order of runs cannot leave mutant
    # results in controls_property_2319.tsv.
    env = {k: v for k, v in os.environ.items() if k != "PAIRREPLAY"}
    restore = subprocess.run([sys.executable, str(PROPERTY)], env=env,
                             capture_output=True, text=True)
    ok_all = ok_all and restore.returncode == 0
    print("\n".join("\t".join(r) for r in rows))
    print("verdict\t" + ("PASS" if ok_all else "FAIL"))
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
