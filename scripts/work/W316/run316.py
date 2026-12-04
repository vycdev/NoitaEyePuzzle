"""Run each frozen W316 arm from the packet-only input and seal its output."""

import argparse
import gzip
import subprocess
import sys
import tempfile
from time import perf_counter, process_time

from packets316 import (
    ANCHOR, CHOICES, GEN, LABELS, METHODS, NATIVE, create, digest, dump, inputs, prior, read, utc,
)
from audit import binary, full
from benchmark import share
from full_links import assemble_links, witness as link_witness
from lift_benchmark import solve
from models import branch_menu, branch_name, branch_rules, projection, projection_witness
from split_reset import formula_hash
from witness_benchmark import cpu_now, neighborhood
import witness_benchmark as proposer
from pysat.solvers import Glucose42

PAIRS = branch_menu("two_phase")
MODE = "two_phase"
PACKET_CAP = 30
PROPOSER_CAP = 15


def choose_candidates(rows):
    chosen, seen = [], set()
    for row in sorted(rows, key=lambda x: (x.get("score", float("inf")), x["slot"])):
        candidate = row.get("candidate")
        if candidate is None or row["score"] // 32 > 3:
            continue
        phases = candidate["phases"]
        pair = (phases[1], phases[2])
        signature = tuple(c for _, c in candidate["chart"]), pair
        if signature not in seen:
            seen.add(signature)
            chosen.append((row["slot"], pair, candidate))
        if len(chosen) == 3:
            break
    return chosen


def search(packet, method):
    start, wall = cpu_now(), perf_counter()
    tapes = prior.make_tapes(packet["bodies"], CHOICES)
    proposer.NATIVE = NATIVE
    rows = []
    for slot, pair in enumerate(PAIRS):
        remaining = start + PROPOSER_CAP - cpu_now()
        if remaining <= 0:
            break
        permitted = dict(zip((1, 2), pair, strict=True)) if method == "partitioned" else {}
        framed = [tuple((phase, tape) for phase, tape in options if i not in permitted or permitted[i] == phase)
                  for i, options in enumerate(tapes)]
        row = proposer.native(framed, packet["slot_seeds"][slot], remaining)
        if cpu_now() > start + PROPOSER_CAP:
            row.update(status="UNKNOWN", candidate=None)
        rows.append(dict(row, slot=slot, conditioned_pair=pair if permitted else None))

    proposal_cpu = cpu_now() - start
    ranked = choose_candidates(rows)
    lifts, picked = [], None
    if ranked:
        lift_end = min(start + PACKET_CAP, cpu_now() + PROPOSER_CAP)
        formula = assemble_links(tapes)
        for i, (slot, pair, candidate) in enumerate(ranked):
            remaining = max(0, lift_end - cpu_now()) / (len(ranked) - i)
            limit = process_time() + remaining
            clauses = [*formula.clauses, *branch_rules(formula, MODE, pair),
                       *neighborhood(formula, candidate)]
            found, cpu, status = solve(clauses, [], limit)
            lifts.append({"slot": slot, "pair": pair, "status": status, "cpu": cpu})
            if found is None:
                continue
            witness = link_witness(formula, found, tapes)
            evidence = full(witness, tapes, MODE, pair)
            fitted = {g for g, color in witness["chart"] if color == 0}
            reference = {g for g, color in candidate["chart"] if color == 0}
            if len(fitted ^ reference) > 2:
                raise ValueError("the lift left its frozen Hamming radius")
            if cpu_now() <= lift_end:
                picked = {"slot": slot, "pair": pair, "witness": witness, "emission": evidence,
                          "chart_changes": len(fitted ^ reference)}
                break
    return {"id": packet["id"], "rows": rows, "lifts": lifts, "full": picked,
            "proposal_cpu": proposal_cpu, "cpu": cpu_now() - start, "wall": perf_counter() - wall}


def prove(clauses, deadline, path):
    started = process_time()
    verdict, model, proof = None, None, None
    if started >= deadline:
        return {"status": "UNKNOWN", "cpu": 0.0, "conflicts": 0}, model
    with Glucose42(bootstrap_with=clauses, with_proof=True) as tracer:
        while process_time() < deadline:
            tracer.conf_budget(128)
            tracer.prop_budget(15_000)
            verdict = tracer.solve_limited()
            if verdict is not None:
                break
        conflicts = tracer.accum_stats()["conflicts"]
        if verdict is True and process_time() <= deadline:
            model = tracer.get_model()
        if verdict is False and process_time() <= deadline:
            lines = tracer.get_proof() or ["0"]
            path.write_bytes(gzip.compress(("\n".join(lines) + "\n").encode("ascii"), mtime=0))
            proof = {"file": path.name, "sha256": digest(path), "bytes": path.stat().st_size,
                     "lines": len(lines)}
    if process_time() > deadline:
        proof = model = None
    status = "SAT" if model is not None else "UNSAT_CANDIDATE" if proof else "UNKNOWN"
    return {"status": status, "cpu": process_time() - started, "conflicts": conflicts,
            "proof": proof}, model


def reject(packet):
    start, wall = process_time(), perf_counter()
    tapes = prior.make_tapes(packet["bodies"], CHOICES)
    formula = projection(tapes, MODE)
    rows = []
    for i, pair in enumerate(PAIRS):
        name = branch_name(pair)
        clauses = [*formula.clauses, *branch_rules(formula, MODE, pair)]
        limit = share(start + PACKET_CAP, len(PAIRS) - i)
        row, model = prove(clauses, limit, GEN / "proofs" / f"{packet['id']}_{name}.cnfproof.gz")
        row["pair"] = pair
        if row.get("proof"):
            row["formula_sha256"] = formula_hash(clauses)
        if model is not None:
            row["witness"] = projection_witness(formula, model, MODE, pair, tapes)
            binary(row["witness"], tapes, MODE, pair, LABELS, ANCHOR)
            if process_time() > start + PACKET_CAP:
                row.pop("witness")
                row["status"] = "UNKNOWN"
        rows.append(row)
        if row["status"] == "SAT":
            break
    return {"id": packet["id"], "branches": rows, "cpu": process_time() - start,
            "wall": perf_counter() - wall, "variables": formula.size, "clauses": len(formula.clauses)}


def run(method):
    packets = inputs()
    path = GEN / f"{method}.json"
    seal = GEN / f"{method}_seal.json"
    if seal.exists():
        raise FileExistsError("arm already sealed")
    rows = read(path) if path.exists() else []
    if [row["id"] for row in rows] != [p["id"] for p in packets[:len(rows)]]:
        raise ValueError("checkpoint belongs to a different packet order")
    for number, packet in enumerate(packets[len(rows):], start=len(rows) + 1):
        if method == "reject":
            # PySAT proof streams can retain descriptors in a long-lived process.
            # The worker opens only the passed packet over stdin. The parent waits.
            import json
            job = subprocess.run([sys.executable, "-B", __file__, "reject-packet"],
                                 input=json.dumps(packet), capture_output=True, text=True, check=True)
            row = json.loads(job.stdout)
            outcome = "/".join(r["status"][:2] for r in row["branches"])
        else:
            row = search(packet, method)
            outcome = ("full" if row["full"] else
                       str(min((r.get("score", float("inf")) for r in row["rows"]), default="none")))
        rows.append(row)
        dump(path, rows)
        print(f"{method} {number}/{len(packets)} {packet['id']} {outcome} CPU {row['cpu']:.3f}", flush=True)
    dump(seal, {"utc": utc(), "rows": len(rows), "sha256": digest(path), "method": method})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("create", "run", "reject-packet"))
    parser.add_argument("--method", choices=METHODS)
    args = parser.parse_args()
    tempfile.tempdir = str(GEN)
    (GEN / "proofs").mkdir(parents=True, exist_ok=True)
    if args.stage == "create":
        create()
    elif args.stage == "reject-packet":
        import json
        print(json.dumps(reject(json.load(sys.stdin))))
    else:
        if args.method is None:
            parser.error("--method is required for run")
        run(args.method)


if __name__ == "__main__":
    main()
