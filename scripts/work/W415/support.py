"""Shared audited framing and certificate helpers for W415."""

import gzip
import json
import resource
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
GEN = ROOT / "generated/work_W415"
OUT = ROOT / "results/work/W415"
CHECKER = GEN / "root_rup"
SOURCE = ROOT / "scripts/work/W392/root_rup.cpp"
sys.path.insert(0, str(ROOT / "scripts/work/W392"))

from common import (
    ANCHOR, LABELS, body, clause_set, cpu, direct, encode, independent_base, load,
    prefix_check, reference, replay, save, sha, sha_formula, tapes,
)

tempfile.tempdir = str(GEN)


def rows(packet, phase, cutoff):
    primary = tapes(packet, phase, cutoff)
    second = direct(packet, phase, cutoff)
    assert primary == second
    return second


def complete_witness(frame, witness, labels=LABELS):
    witness["chart"] = {int(g): c for g, c in witness["chart"].items()}
    assert set(witness["chart"]) == set(labels)
    return {**replay(frame, witness["chart"], witness["states"], labels, ANCHOR),
            **prefix_check(frame, witness), "rows": len(frame)}


def compile_checker():
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra",
                    str(SOURCE), "-o", str(CHECKER)], check=True)


def check_rup(base, top, proof, seconds, stem):
    """Check all proof additions from an independent formula, within CPU allowance."""
    start = cpu()
    formula = GEN / f"{stem}.cnf"
    raw = GEN / f"{stem}.raw" if proof.suffix == ".gz" else proof
    result = {"status": "UNKNOWN"}
    try:
        formula.write_bytes(f"p cnf {top} {len(base)}\n".encode() + body(base))
        if raw != proof:
            with gzip.open(proof, "rb") as source, raw.open("wb") as target:
                shutil.copyfileobj(source, target, 1024 * 1024)
        limit = int(seconds - (cpu() - start))
        if limit < 1:
            result["reason"] = "proof setup cap"
        else:
            def cap():
                resource.setrlimit(resource.RLIMIT_CPU, (limit, limit))

            completed = subprocess.run([CHECKER, formula, raw], text=True, capture_output=True,
                                       preexec_fn=cap, timeout=600)
            if completed.returncode != 0:
                result.update(reason=completed.stderr.strip() or "native proof CPU cap",
                              returncode=completed.returncode)
            elif cpu() - start <= seconds + 0.1:
                result.update(status="UNSAT", **json.loads(completed.stdout))
            else:
                result["reason"] = "proof CPU cap"
    except subprocess.TimeoutExpired:
        result["reason"] = "proof wall cap"
    finally:
        formula.unlink(missing_ok=True)
        if raw != proof:
            raw.unlink(missing_ok=True)
    return {**result, "cpu_seconds": cpu() - start}


def qualify_checker():
    formula = [(1, 2), (-1, 2), (1, -2), (-1, -2)]
    report = {}
    fixtures = {"valid": "1 0\n0\n", "premature": "0\n", "truncated": "1 0\n"}
    for kind, word in fixtures.items():
        path = GEN / f"checker_{kind}.rup"
        path.write_text(word)
        report[kind] = check_rup(formula, 2, path, 4, f"toy_{kind}")
        path.unlink()
    assert report["valid"]["status"] == "UNSAT" and report["valid"]["additions"] == 2
    assert report["premature"]["reason"].startswith("RUP failure")
    assert report["truncated"]["reason"] == "proof lacks a checked closing empty clause"
    return report
