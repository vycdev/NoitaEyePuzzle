"""Test the last possible 3-exception population with just one within-family tie."""

from argparse import ArgumentParser
from collections import Counter
import hashlib
from itertools import combinations
from pathlib import Path
import sys
import time

import numpy as np

from bags import BitStarts, BULK, DomainStarts, OffsetOracle, OUT, bounded, csv_bodies
from bags import physical_bodies, prior_certificates, read_json, signature, weight_menu, write_json
from refinements import certified_sat, clauses_for, verify_rup
sys.path.insert(0, str(Path(__file__).resolve().parent))
from structure import literal_forms, solve, verify_bound


def exact_tail(producer, checker, pair, strict, old_catalog, certs, result, deadline, bodies, csv):
    n = 83
    kept, eligible, weight = weight_menu(strict, certs, n, 24, 15)
    result["retained_strict"], result["eligible"] = len(kept), eligible
    if len(eligible) < 15:
        result.update(grade="REFUTED", reason="fewer than 15 eligible labels")
        return
    strict_set, old_strict = set(strict), set(old_catalog)
    independent = DomainStarts(OffsetOracle(csv, n, deadline),
                               tuple((i,) for i in range(len(bodies))))
    broad = []
    for index, bag in enumerate(combinations(eligible, 5)):
        if index % 128 == 0:
            bounded(deadline)
        if bag in old_strict or not independent.fits(2, bag):
            continue
        a, b = producer.fits(2, bag), checker.fits(2, bag)
        assert a == b
        if a:
            broad.append(bag)
    result["exceptional_fives"] = len(broad)
    clauses = clauses_for(n, kept, broad, sizes=((5, 3),))
    for label in range(n):
        if not any(label in bag for bag in [*kept, *broad]):
            result.update(grade="REFUTED", reason="unsupported label", label=label)
            return
    if clauses is None:
        assert len(kept) < 24 or len(broad) < 3
        result.update(grade="REFUTED", reason="too few legal columns")
        return
    model, true, proof = certified_sat(clauses, deadline)
    if model is True:
        picked = [bag for i, bag in enumerate([*kept, *broad], 1) if i in true]
        assert len(picked) == 27 and sum(len(g) for g in picked if g not in strict_set) == 15
        groups = [pair, *((i,) for i in range(len(bodies)) if i not in pair)]
        result.update(grade="FEASIBLE", reason="verified 27-bag exact cover",
                      witness=literal_forms(bodies, csv, groups, picked, strict_set))
    elif model is False:
        replayed = verify_rup(clauses, proof, deadline)
        if replayed is not None:
            data = ("\n".join(proof) + "\n").encode()
            path = BULK / f"population15_{pair[0]}_{pair[1]}.drup"
            path.write_bytes(data)
            result.update(grade="REFUTED", reason="replayed finite proof", rup_steps=replayed,
                          proof_sha256=hashlib.sha256(data).hexdigest(), proof_file=path.name)


def run(utc, cpu):
    start = time.process_time()
    deadline = start + cpu
    bodies, csv = physical_bodies(), csv_bodies()
    assert bodies == csv
    n = 83
    old_catalog = list(map(tuple, read_json(BULK / "independent_csv_strict.json")))
    assert old_catalog == list(map(tuple, read_json(BULK / "independent_physical_strict.json")))
    certs, _ = prior_certificates(signature(csv))
    matrices = BitStarts(bodies, n, tuple((i,) for i in range(len(bodies))), deadline).matrices
    oracle = OffsetOracle(csv, n, deadline)
    grouping = read_json(OUT / "opening_groups.json")["arms"]
    permitted = sorted(pair for g in grouping["first5"]["groups"] for pair in combinations(g, 2))
    narrower = {pair for g in grouping["first9"]["groups"] for pair in combinations(g, 2)}
    assert len(permitted) == 18 and len(narrower) == 9
    rows = []
    for pair in permitted:
        if time.process_time() >= deadline - 2:
            rows.append({"pair": pair, "grade": "UNKNOWN", "reason": "aggregate CPU cap"})
            continue
        before = time.process_time()
        producer = BitStarts(bodies, n, (pair,), deadline, matrices)
        checker = DomainStarts(oracle, (pair,))
        strict = [group for group in old_catalog if producer.fits(1, group)]
        independent = [group for group in old_catalog if checker.fits(1, group)]
        assert strict == independent
        costs = np.ones(len(strict))
        answer, _ = solve(n, strict, costs, None, deadline, max_mip=0)
        floor = verify_bound(n, independent, costs, answer["certificate"], None)
        row = {"pair": pair, "in_first9": pair in narrower,
               "strict_counts": Counter(map(len, strict)), "strict_floor": floor,
               "strict_certificate": answer["certificate"], "grade": "UNKNOWN"}
        if floor is not None and floor > 39:
            row.update(grade="REFUTED", reason="verified strict floor above 39")
        else:
            additional = []
            if answer["certificate"] is not None:
                w = answer["certificate"]["weights"]
                additional.append({"weights": w, "max_strict": answer["certificate"]["capacity"],
                                   "total": sum(w)})
            try:
                exact_tail(producer, checker, pair, strict, old_catalog, [*certs, *additional],
                           row, min(deadline, time.process_time() + 20), bodies, csv)
            except TimeoutError:
                row["reason"] = "bounded 15-label tail"
        row["cpu_seconds"] = time.process_time() - before
        rows.append(row)
        print(pair, floor, row["grade"], row["cpu_seconds"], flush=True)
    summary = {"utc": utc, "statuses": Counter(row["grade"] for row in rows),
               "pairs": rows, "cpu_seconds": time.process_time() - start}
    write_json(OUT / "fifteen.json", summary)


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True)
    parser.add_argument("--cpu", default=420, type=float)
    args = parser.parse_args()
    run(args.utc, args.cpu)


if __name__ == "__main__":
    main()
