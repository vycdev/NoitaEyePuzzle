"""Replay the original direct proof bytes under a longer evaluator allowance."""

import argparse
from collections import Counter
from pathlib import Path
from statistics import median
import tempfile
from time import perf_counter, process_time

from cohort import GEN, NOTE, RESULTS
import cut_bench
import cut_control
from packets316 import digest, dump, prior, read, utc
from proof_audit import root_unit_conflict
from split_reset import formula_hash
from verify316 import streaming_tapes

DIRECTORY = GEN / "proof_depth"


def run():
    DIRECTORY.mkdir(exist_ok=True)
    target = RESULTS / "cut_proof_depth.json"
    cut_control.require_absent(target)
    packets, _, rows, seal = cut_bench.outputs()
    cap = 30
    freeze = DIRECTORY / "protocol.md"
    cut_control.require_absent(freeze)
    freeze.write_bytes(NOTE.read_bytes())
    meta = {"utc": utc(), "cap": cap, "protocol": digest(freeze), "source": digest(Path(__file__)), "root": seal}
    dump(DIRECTORY / "seal.json", meta)
    checked = []
    for packet, row in zip(packets, rows, strict=True):
        query = row["direct"]
        if query["status"] != "UNSAT_CANDIDATE":
            continue
        start, wall = process_time(), perf_counter()
        proof = query["proof"]
        path = cut_bench.PROOFS / proof["file"]
        if path.name != proof["file"] or path.stat().st_size != proof["bytes"]:
            raise ValueError("a longer replay proof changed size or scope")
        cut_control.check(path, proof["sha256"])
        formula, _ = cut_bench.formula_for(streaming_tapes(packet["bodies"]), packet)
        if formula_hash(formula.clauses) != query["formula_sha256"]:
            raise ValueError("streamed framing changed a sealed direct proof formula")
        remaining = max(0, cap - (process_time() - start))
        try:
            replay = prior.check_rup(formula.clauses, formula.size, path, remaining)
        except ValueError as exc:
            if root_unit_conflict(formula.clauses):
                replay = {"status": "UNSAT", "method": "base-unit conflict", "verified_additions": 0}
            else:
                replay = {"status": "UNKNOWN", "error": str(exc)}
        cpu = process_time() - start
        status = replay["status"] if cpu <= cap else "UNKNOWN"
        checked.append({"id": row["id"], "status": status, "proof": proof, "replay": replay,
                        "cpu": cpu, "wall": perf_counter() - wall})
        print(f"direct proof {len(checked)} {status} {cpu:.3f}s", flush=True)
    counts = Counter(row["status"] for row in checked)
    dump(target, {"utc": utc(), "freeze": meta, "counts": counts, "passes": counts["UNSAT"] >= 22,
                  "median_cpu": median(row["cpu"] for row in checked), "rows": checked})
    print(dict(counts), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    tempfile.tempdir = str(GEN)
    run()


if __name__ == "__main__":
    main()
