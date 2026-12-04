"""Full strict-column set packing with independently checkable leftover cuts."""

from argparse import ArgumentParser
from functools import lru_cache
from itertools import combinations
import json
import time
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix, csr_matrix, vstack

from controls import plant
from model import CAP, CEILINGS, K, N, OUT, Packet, prefixed_cuts, read_eyes, screen
from replay import signature, verify_cut, verify_witness
from run import write


class Residual:
    """Only a restricted exact cover on at most five labels per relaxed slot."""
    def __init__(self, packet, cap, deadline):
        self.packet = packet
        self.cap = cap
        self.deadline = deadline
        self.calls = 0

    @lru_cache(maxsize=40_000)
    def search(self, available, slots):
        self.calls += 1
        screen.check_time(self.deadline)
        size = len(available)
        if slots == 0:
            return () if not size else None
        if not slots <= size <= slots * self.cap:
            return None
        packet = self.packet
        if slots == 1:
            return (available,) if packet.assess(available, 2)[0] is None else None
        graph = packet.graphs[2]
        mask = sum(1 << label for label in available)
        anchor = min(available, key=lambda a: (mask & graph[a]).bit_count())
        followers = tuple(a for a in available if graph[anchor] >> a & 1)
        low = max(1, size - (slots - 1) * self.cap)
        high = min(self.cap, size - slots + 1, len(followers) + 1)
        for width in range(high, low - 1, -1):
            for ix, tail in enumerate(combinations(followers, width - 1)):
                if ix % 64 == 0:
                    screen.check_time(self.deadline)
                if any(not (graph[a] >> b & 1) for a, b in combinations(tail, 2)):
                    continue
                group = tuple(sorted((anchor, *tail)))
                if packet.assess(group, 2)[0] is not None:
                    continue
                remaining = tuple(a for a in available if a not in group)
                suffix = self.search(remaining, slots - 1)
                if suffix is not None:
                    return (group, *suffix)
        return None


def strict_pack(packet, columns, k, e, cap, deadline, max_rounds=24):
    start = time.process_time()
    n = packet.n
    residual = Residual(packet, cap, deadline)
    row = {"grade": "UNKNOWN", "rounds": [], "leftover_cuts": []}
    sizes = np.asarray(list(map(len, columns)), dtype=np.int64)
    rows, cols = [], []
    for i, block in enumerate(columns):
        rows.extend(block)
        cols.extend([i] * len(block))
    incidence = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, len(columns))).tocsr()
    matrix = vstack((incidence, csr_matrix(np.ones((1, len(columns)))), csr_matrix(sizes)), format="csr")
    low = np.asarray([0] * n + [k - e, n - cap * e], dtype=np.float64)
    high = np.asarray([1] * n + [k - e, n - e], dtype=np.float64)

    for _ in range(max_rounds):
        seconds = deadline - time.process_time()
        if seconds <= 0.1:
            break
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=RuntimeWarning,
                                    message="Unrecognized options detected.*")
            result = milp(-sizes, integrality=np.ones(len(columns), dtype=np.uint8),
                          bounds=Bounds(0, 1),
                          constraints=LinearConstraint(matrix, low, high),
                          options={"time_limit": min(seconds, 25), "threads": 1,
                                   "mip_rel_gap": 0.0, "random_seed": 237})
        record = {"status": int(result.status), "nodes": getattr(result, "mip_node_count", None),
                  "solver_bound": getattr(result, "mip_dual_bound", None)}
        row["rounds"].append(record)
        if result.x is None:
            if result.status == 1:
                continue
            break
        integral = np.rint(result.x).astype(np.int64)
        assert np.max(np.abs(result.x - integral)) < 1e-4
        selected = np.flatnonzero(integral)
        blocks = [columns[i] for i in selected]
        flat = [a for block in blocks for a in block]
        assert len(blocks) == k - e and len(set(flat)) == len(flat)
        leftover = tuple(sorted(set(range(n)) - set(flat)))
        assert e <= len(leftover) <= e * cap
        assert all(not set(cut) <= set(leftover) for cut in row["leftover_cuts"])
        record["strict_covered"] = len(flat)
        record["leftover"] = leftover
        try:
            extra = residual.search(leftover, e)
        except screen.Capped:
            record["residual_status"] = "UNKNOWN"
            break
        record["residual_status"] = "SAT" if extra is not None else "UNSAT"
        if extra is not None:
            witness = packet.witness([*blocks, *extra], k, e, cap)
            row.update(grade="SAT", witness=witness,
                       exceptions=sum(lead == 2 for _, lead, _ in witness))
            break
        # A legal exact-e cover of a larger residual restricts to at most e
        # blocks here, then splitting non-singletons restores exactly e blocks.
        row["leftover_cuts"].append(leftover)
        hit = np.asarray(incidence[list(leftover)].sum(axis=0)).ravel()
        matrix = vstack((matrix, csr_matrix(hit)), format="csr")
        low = np.append(low, 1)
        high = np.append(high, np.inf)
    row.update(cpu_seconds=round(time.process_time() - start, 6), residual_calls=residual.calls)
    Residual.search.cache_clear()
    return row


def verify_small(deadline):
    from qualify import set_partitions
    from replay import bounded_valid

    cases = (
        (1, ((0,), ())),
        (3, ((0, 0, 1, 1, 2, 2), (2, 2, 1, 1, 0, 0))),
        (3, ((0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2),)),
        (5, ((0, 1, 4, 2, 1, 3, 0, 3, 2, 0, 3), (0, 2, 2, 3, 4, 1, 4, 0))),
        (6, ((1, 4, 5, 0, 3, 2, 1, 2, 0), (3, 4, 3, 0, 4, 5, 0, 1, 2))),
    )
    checks = 0
    for n, bodies in cases:
        packet = Packet(bodies, n, deadline)
        catalog = packet.strict_catalog(CAP, deadline)
        feasible = {}
        for partition in set_partitions(n):
            if max(map(len, partition)) > CAP:
                continue
            costs = []
            for block in partition:
                if block not in feasible:
                    feasible[block] = next(
                        (lead for lead in (1, 2) if all(bounded_valid(body, block, lead) for body in bodies)),
                        3,
                    )
                costs.append(feasible[block])
            if max(costs) <= 2:
                checks += 1
        for k in range(1, n + 1):
            for e in range(min(k, 4) + 1):
                expected = any(len(p) == k and max(feasible.get(b, 3) for b in p) <= 2
                               and sum(feasible[b] == 2 for b in p) <= e for p in set_partitions(n))
                row = strict_pack(packet, catalog, k, e, CAP, deadline)
                assert (row["grade"] == "SAT") == expected, (n, k, e, row)
                if expected:
                    verify_witness(bodies, row["witness"], n, k, e, CAP)
                else:
                    assert row["rounds"][-1]["status"] == 2, (n, k, e, row)
                checks += 1
    return checks


def evaluate(bodies, ceilings, seconds, utc, seed=None, attempts=()):
    start = time.process_time()
    packet = Packet(bodies, N, start + seconds)
    columns = packet.strict_catalog(CAP, start + seconds)
    rows = {}
    for e in ceilings:
        deadline = (start if not rows else time.process_time()) + seconds
        decision = strict_pack(packet, columns, K, e, CAP, deadline)
        if decision["grade"] == "SAT":
            decision["local_replay"] = verify_witness(bodies, decision["witness"], N, K, e, CAP)
        rows[e] = decision
        print(seed, e, decision["grade"], len(decision["rounds"]), decision["cpu_seconds"], flush=True)
    broad_cuts = prefixed_cuts(packet, 2)
    for certificate in broad_cuts:
        verify_cut(bodies, 2, certificate)
    return {
        "seed": seed, "utc": utc, "signature": signature(bodies), "attempts": attempts,
        "decisions": rows, "strict_columns": len(columns), "nonpair_cuts": {2: broad_cuts},
        "cpu_seconds": round(time.process_time() - start, 6),
    }


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("qualify", "eye", "nulls"))
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    if args.stage == "qualify":
        deadline = start + 75
        checks = verify_small(deadline)
        plants = []
        for index in (0, 1, 8, 11):
            bodies, _, ceiling = plant(index)
            row = evaluate(bodies, (ceiling,), 10, args.utc, seed=2372000 + index)
            plants.append(row)
        write("packing_qualification", {"utc": args.utc, "tiny_checks": checks, "plants": plants,
                                        "cpu_seconds": time.process_time() - start})
    else:
        validated = json.loads((OUT / "packing_qualification.json").read_text())
        assert validated["tiny_checks"] > 0 and len(validated["plants"]) == 4
        eyes = read_eyes()
        seeds = [None] if args.stage == "eye" else list(range(2373000, 2373006))
        for seed in seeds:
            bodies, attempts = (eyes, []) if seed is None else screen.read_shuffle(eyes, seed, cutoff=24, bins=3)
            row = evaluate(bodies, CEILINGS, 165 if seed is None else 20, args.utc, seed, attempts)
            write("packing_eye" if seed is None else f"packing_null_{seed}", row)
    print("packing", args.stage, round(time.process_time() - start, 6), flush=True)


if __name__ == "__main__":
    main()
