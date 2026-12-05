"""Re-audit sealed RUP proofs with a separate native propagation engine."""

import argparse
import gzip
import json
import math
import resource
import shutil
import subprocess

from archive import archive_path
from common import (
    GEN, OLD_RESULTS, RESULTS, ROOT, body, clause_set, cpu, encode, independent_base, load,
    reference, save, sha, sha_formula,
)
from guarded import Guarded, compare, independent
from search import PHASES, archived, bounds, geometry, suffix

COMPILER_INPUT = ROOT / "scripts/work/W392/root_rup.cpp"
EXECUTABLE = GEN / "root_rup"
TARGET = RESULTS / "native_replay.json"


def native(base, top, packed, limit, work_stem="native_check", checker=EXECUTABLE, extra=()):
    start = cpu()
    formula = GEN / f"{work_stem}.cnf"
    raw = GEN / f"{work_stem}.rup"
    try:
        formula.write_bytes(f"p cnf {top} {len(base)}\n".encode() + body(base))
        with gzip.open(packed, "rb") as source, raw.open("wb") as target:
            shutil.copyfileobj(source, target, 1024 * 1024)
        allowance = math.floor(limit - (cpu() - start))
        if allowance < 1:
            return {"status": "UNKNOWN", "reason": "proof setup cap", "cpu_seconds": cpu() - start}

        def set_cap():
            resource.setrlimit(resource.RLIMIT_CPU, (allowance, allowance))

        try:
            completed = subprocess.run([checker, formula, raw, *extra], text=True, capture_output=True,
                                       preexec_fn=set_cap, timeout=600)
        except subprocess.TimeoutExpired:
            return {"status": "UNKNOWN", "reason": "proof wall cap", "cpu_seconds": cpu() - start}
        spent = cpu() - start
        if completed.returncode != 0:
            return {"status": "UNKNOWN", "reason": completed.stderr.strip() or "native proof CPU cap",
                    "returncode": completed.returncode, "cpu_seconds": spent}
        return {"status": "UNSAT", "cpu_seconds": spent, **json.loads(completed.stdout)}
    finally:
        formula.unlink(missing_ok=True)
        raw.unlink(missing_ok=True)


def archived_formula(grid, row):
    rows = grid[row["cutoff"], row["phase"]]
    original, top, *_ = encode(rows)
    other, n = independent_base(rows)
    assert n == top and clause_set(original) == clause_set(other)
    assert sha_formula(original) == row["formula_sha256"]
    path = archive_path(row["proof"])
    return other, top, path


def guarded_formula(grid, row):
    phase, cutoff = row["phase"], row["cutoff"]
    cnf = Guarded(grid[58, phase], 58, 64)
    other, top = independent(grid[58, phase], 58, 64)
    compare(cnf, other, top)
    units = cnf.units(cutoff)
    assert units == row["unit_literals"] and sha_formula(cnf.clauses) == row["guarded_base_sha256"]
    other.extend((unit,) for unit in units)
    assert sha_formula(other) == row["checked_formula_sha256"]
    path = ROOT / row["proof"]["path"]
    assert path.parent == GEN and sha(path) == row["proof"]["sha256"]
    return other, top, path


def qualify(grid):
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra",
                    str(COMPILER_INPUT), "-o", str(EXECUTABLE)], check=True)
    toy = [(1, 2), (-1, 2), (1, -2), (-1, -2)]
    valid = native(toy, 2, GEN / "valid_tiny.rup.gz", 3)
    bad = native(toy, 2, GEN / "invalid_tiny.rup.gz", 3)
    assert valid["status"] == "UNSAT" and bad["reason"].startswith("RUP failure")
    past = next(r for r in load(OLD_RESULTS / "prefix_audit.json")["candidates"]
                if r["cutoff"] == 57 and r["phase"] == 1)
    archive_result = native(*archived_formula(grid, past), 110)
    assert archive_result["status"] == "UNSAT", archive_result
    assert archive_result["additions"] == past["replay"]["additions"]
    return {"tiny_valid": valid, "tiny_invalid": bad, "archive_phase_1": archive_result,
            "checker_source_sha256": sha(COMPILER_INPUT), "checker_binary_sha256": sha(EXECUTABLE)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--total", type=float, default=900)
    args = parser.parse_args()
    start = cpu()
    primary, physical, _ = reference()
    grid = geometry(primary, physical)
    if TARGET.exists():
        result = load(TARGET)
        assert sha(COMPILER_INPUT) == result["qualification"]["checker_source_sha256"]
        prior = result["cpu_seconds"]
    else:
        result = {"qualification": qualify(grid), "records": []}
        prior = 0

    def spent():
        return prior + cpu() - start

    result["cpu_seconds"] = spent()
    save(TARGET, result)
    print("native checker qualification", result["qualification"], flush=True)
    while args.total - spent() > 5:
        primary_rows = load(RESULTS / "primary.json")["records"]
        archive_rows = load(RESULTS / "archive.json")["records"]
        projection_file = RESULTS / "projection.json"
        projection_rows = load(projection_file)["records"] if projection_file.exists() else []
        extra = result["records"] + primary_rows + projection_rows
        (lo, hi), matrix = bounds(grid, archived() + extra)
        if hi - lo <= 1:
            break
        visited = {r["proof_sha256"] for r in result["records"]}
        candidates = [
            (r, guarded_formula) for r in primary_rows if r["status"] == "UNKNOWN" and r.get("proof")
        ] + [
            (r, archived_formula) for r in archive_rows if r["replay"]["status"] == "UNKNOWN"
        ]
        options = [
            (r, make) for r, make in candidates if r["proof"]["sha256"] not in visited
            and any(not matrix[c][r["phase"]]
                    and suffix(grid[r["cutoff"], r["phase"]], grid[c, r["phase"]])
                    for c in range(lo + 1, hi))
        ]
        if not options:
            break
        r, make = min(options, key=lambda pair: ((pair[0]["cutoff"], pair[0]["phase"]) != (59, 0),
                      -pair[0]["cutoff"], PHASES.index(pair[0]["phase"])))
        cutoff, phase = r["cutoff"], r["phase"]
        cap = min(240 if (cutoff, phase) == (59, 0) else 190, args.total - spent() - 3)
        proof = native(*make(grid, r), cap)
        record = {"phase": phase, "cutoff": cutoff, "status": proof["status"], "origin": "native replay",
                  "proof_sha256": r["proof"]["sha256"], "replay": proof,
                  "formula_sha256": r.get("checked_formula_sha256", r.get("formula_sha256"))}
        result["records"].append(record)
        result["cpu_seconds"] = spent()
        save(TARGET, result)
        print("native proof", cutoff, phase, proof, flush=True)
    result["cpu_seconds"] = spent()
    save(TARGET, result)


if __name__ == "__main__":
    main()
