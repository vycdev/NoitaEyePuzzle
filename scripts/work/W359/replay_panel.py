"""Verify the sealed independent-panel carry certificate with a native checker."""

import argparse
import gzip
import hashlib
import math
import resource
import shutil
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter, process_time

from decision import canonical, independent_cnf, projection
from framing import (
    DERIVED, GEN, PHASES, RESULTS, ROOT, digest, from_physical, indexed_scan, read, save, uninterrupted,
)
from phase_options import build, forbidden_slots, phase_rows

FORMULA = "0d34587727f3e750672d6394d78b5c96ea7703853e9a41a00b473deb65a63206"
PROOF = "464572b7cc0708be80b4a4c8a2a15e844399882b504d4372114152fbf744e2f0"
BINARY = GEN / "rup_watch"


def total_cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def body(clauses):
    return "".join(" ".join(map(str, clause)) + " 0\n" for clause in clauses).encode()


def dimacs(path, clauses, top):
    clauses = list(dict.fromkeys(clauses))
    with path.open("wb") as target:
        target.write(f"p cnf {top} {len(clauses)}\n".encode())
        target.write(body(clauses))


def checked_proof(receipt):
    proof = receipt["proof"]
    path = ROOT / proof["path"]
    assert path.parent == GEN and digest(path) == proof["sha256"]
    assert path.stat().st_size == proof["bytes"]
    return path


def unpack(source, destination):
    with gzip.open(source, "rb") as packed, destination.open("wb") as raw:
        shutil.copyfileobj(packed, raw)


def run_checker(base, proof, cpu_limit):
    def limit_child():
        cap = max(1, math.floor(cpu_limit - 0.1))
        resource.setrlimit(resource.RLIMIT_CPU, (cap, cap))

    return subprocess.run([BINARY, base, proof], text=True, capture_output=True, preexec_fn=limit_child)


def qualify():
    import json

    start = total_cpu()
    source = Path(__file__).with_name("rup_watch.cpp")
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", str(source), "-o", str(BINARY)],
                   check=True)
    physical = from_physical()
    rows = []
    with tempfile.TemporaryDirectory(dir=GEN) as directory:
        root = Path(directory)
        base, proof = root / "base.cnf", root / "proof.rup"
        for arm in ("carry", "free"):
            for phase in PHASES:
                previous = read(RESULTS / f"eye_{arm}_{phase}.json")
                tapes = uninterrupted(indexed_scan(physical, phase), arm)
                primary, top, *_ = projection(tapes)
                other, compared_top = independent_cnf(tapes)
                assert top == compared_top and canonical(primary) == canonical(other)
                assert hashlib.sha256(body(primary)).hexdigest() == previous["formula_sha256"]
                dimacs(base, other, top)
                unpack(checked_proof(previous), proof)
                run = run_checker(base, proof, 30)
                if run.returncode != 0:
                    raise ValueError(f"{arm} {phase} native proof rejection: {run.stderr}")
                stats = json.loads(run.stdout)
                assert stats["additions"] == previous["replay"]["verified_additions"]
                rows.append({"arm": arm, "phase": phase, **stats})
        # A non-root hard base cannot prove the empty clause as its first step.
        original = proof.read_text().splitlines()
        assert original[-1] == "0"
        proof.write_text("0\n")
        early = run_checker(base, proof, 3)
        assert early.returncode == 1 and "RUP failure at addition 1" in early.stderr
        proof.write_text("\n".join(original[:-1]) + "\n")
        truncated = run_checker(base, proof, 15)
        assert truncated.returncode == 1 and "lacks the closing empty clause" in truncated.stderr
        dimacs(base, [(1, 2), (-1, 2), (1, -2), (-1, -2)], 2)
        proof.write_text("2 0\nd 2 0\n-2 0\n0\n")
        tiny = run_checker(base, proof, 3)
        assert tiny.returncode == 0 and json.loads(tiny.stdout) == {
            "additions": 3, "deletions": 1, "learned_deletions": 1,
        }
    save(RESULTS / "native_rup_qualification.json", {
        "pass": True, "plans": rows, "early_empty_rejected": True, "truncation_rejected": True,
        "tiny_with_learned_deletion": True, "binary_sha256": digest(BINARY), "cpu_seconds": total_cpu() - start,
    })
    print("qualified the independent native RUP checker on six sealed proofs", flush=True)


def seal_sparse():
    rows = []
    for k in (1, 2, 4, 8):
        path = RESULTS / f"departures_free_{k}.json"
        if path.exists():
            row = read(path)
            assert row["limit"] == k and "branch_cpu_seconds" in row
            rows.append(row)
    if not rows or (rows[-1]["limit"] != 8 and rows[-1]["status"] != "SAT"):
        raise ValueError("the registered sparse menu has pending branches")
    lower = max((row["limit"] for row in rows if row["status"] == "UNSAT"), default=0)
    candidates = [row for row in rows if row["limit"] > lower and row["status"] == "UNKNOWN" and "proof" in row]
    choice = max(candidates, key=lambda row: row["limit"], default=None)
    selected = None if choice is None else {
        "limit": choice["limit"], "formula_sha256": choice["formula_sha256"],
        "proof_sha256": choice["proof"]["sha256"],
    }
    save(RESULTS / "native_sparse_selection.json", {"existing_contradictory_budget": lower, "selected": selected})
    print(selected, flush=True)


def candidate(sparse=False):
    import json

    start = total_cpu()
    wall = perf_counter()
    if sparse:
        selected = read(RESULTS / "native_sparse_selection.json")["selected"]
        if selected is None:
            return
        limit = selected["limit"]
        arm, scope = "free", "row"
        formula, proof_hash = selected["formula_sha256"], selected["proof_sha256"]
        previous = read(RESULTS / f"departures_free_{limit}.json")
        filename = "native_rup_sparse.json"
    else:
        limit = None
        arm, scope = "carry", "panel"
        formula, proof_hash = FORMULA, PROOF
        previous = read(RESULTS / "phase_carry_panel.json")
        filename = "native_rup_carry_panel.json"
    qualification = read(RESULTS / "native_rup_qualification.json")
    assert qualification["pass"] and digest(BINARY) == qualification["binary_sha256"]
    assert previous["status"] == "UNKNOWN" and previous["formula_sha256"] == formula
    assert previous["proof"]["sha256"] == proof_hash
    input_hashes = read(RESULTS / "framing.json")["input_sha256"]
    assert all(digest(DERIVED / path) == expected for path, expected in input_hashes.items())
    proof_path = checked_proof(previous)
    rows = phase_rows(from_physical(), indexed_scan)
    primary, top, *_ = build(rows, arm, scope, limit)
    other, compared_top, *_ = build(rows, arm, scope, limit, slots=forbidden_slots)
    assert top == compared_top and canonical(primary) == canonical(other)
    assert hashlib.sha256(body(primary)).hexdigest() == formula
    cap = 480
    with tempfile.TemporaryDirectory(dir=GEN) as directory:
        base, proof = Path(directory) / "base.cnf", Path(directory) / "proof.rup"
        dimacs(base, other, top)
        unpack(proof_path, proof)
        elapsed = total_cpu() - start
        if elapsed >= cap:
            raise TimeoutError("proof reconstruction exhausted its budget")
        run = run_checker(base, proof, cap - elapsed)
    cpu = total_cpu() - start
    record = {"status": "UNKNOWN", "limit": limit, "formula_sha256": formula, "proof_sha256": proof_hash,
              "cpu_seconds": cpu, "wall_seconds": perf_counter() - wall, "returncode": run.returncode}
    if run.returncode == 0 and cpu < cap:
        record.update(status="UNSAT", native_replay=json.loads(run.stdout))
    elif run.stderr:
        record["diagnostic"] = run.stderr.strip()
    save(RESULTS / filename, record)
    print(record, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("qualify", "candidate", "seal-sparse", "sparse"))
    command = parser.parse_args().command
    if command == "qualify":
        qualify()
    elif command == "seal-sparse":
        seal_sparse()
    else:
        candidate(sparse=command == "sparse")
