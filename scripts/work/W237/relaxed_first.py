"""Enumerate certified relaxed choices before attempting their strict covers."""

from argparse import ArgumentParser
from itertools import combinations
import json
import time
import warnings

import numpy as np
from ortools.sat.python import cp_model
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csr_matrix, vstack

from boundary import mixed_case
from controls import plant
from model import CAP, CEILINGS, K, N, OUT, Packet, clique_witnesses, prefixed_cuts, read_eyes, screen
from replay import signature, verify_cut, verify_witness
from run import write
from weights import SCALE, high_lp, sparse_rows, strict_bound


class StrictComplement:
    def __init__(self, packet, columns):
        self.packet = packet
        self.n = packet.n
        self.columns = columns
        self.matrix = sparse_rows(self.n, columns)
        self.sizes = np.asarray(list(map(len, columns)), dtype=np.int64)
        self.masks = [sum(1 << a for a in block) for block in columns]

    def eligible(self, removed):
        omitted = sum(1 << a for a in removed)
        return np.fromiter((i for i, mask in enumerate(self.masks) if not mask & omitted), dtype=np.intp)

    def cut(self, removed, eligible, slots, deadline):
        """Find a strict-only dual whose integer replay refutes the complement."""
        active = {i for i in eligible if self.sizes[i] <= 2}
        removed = set(removed)
        bounds = [(0, 0) if a in removed else (0, 1) for a in range(self.n)]
        for _ in range(12):
            if time.process_time() >= deadline:
                break
            indices = sorted(active)
            try:
                lp = high_lp(-np.ones(self.n), deadline, self.matrix[indices], np.ones(len(indices)), bounds)
            except screen.Capped:
                break
            if not lp.success:
                break
            w = np.rint(lp.x * SCALE).astype(np.int64)
            maximum = int((self.matrix @ w).max())
            total = int(w.sum())
            if maximum and total > slots * maximum:
                return {"weights": w.tolist(), "max_strict": maximum, "total": total}
            prices = self.matrix[eligible] @ lp.x
            violations = np.flatnonzero(prices > 1 + 1e-8)
            if not len(violations):
                break
            if len(violations) > 160:
                violations = violations[np.argpartition(prices[violations], -160)[-160:]]
            active.update(eligible[violations].tolist())
        return None

    def shortlist(self, eligible, weights):
        selected = {i for i in eligible if self.sizes[i] <= 2}
        incidents = {}
        scores = self.matrix @ np.asarray(weights)
        order = sorted((i for i in eligible if self.sizes[i] >= 3), key=lambda i: (-scores[i], i))
        for i in order:
            block = self.columns[i]
            for a in block:
                key = a, len(block)
                count = incidents.get(key, 0)
                if count < 10:
                    incidents[key] = count + 1
                    selected.add(i)
        return np.asarray(sorted(selected), dtype=np.intp)

    def solve(self, removed, eligible, slots, deadline):
        remaining = set(range(self.n)) - set(removed)
        needed = len(remaining) - slots
        assert needed >= 0
        if not needed:
            return [(a,) for a in sorted(remaining)], {"status": 0, "chosen": 0}
        ids = eligible[self.sizes[eligible] > 1]
        if not len(ids):
            return None, {"status": 2, "columns": 0}
        seconds = deadline - time.process_time()
        if seconds <= 0.1:
            return None, {"status": 1, "columns": len(ids)}
        savings = self.sizes[ids] - 1
        matrix = vstack((self.matrix[ids].transpose(), csr_matrix(savings)), format="csr")
        low = np.asarray([0] * self.n + [needed])
        high = np.asarray([1] * self.n + [np.inf])
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=RuntimeWarning,
                                    message="Unrecognized options detected.*")
            result = milp(-savings, integrality=np.ones(len(ids), dtype=np.uint8),
                          bounds=Bounds(0, 1), constraints=LinearConstraint(matrix, low, high),
                          options={"time_limit": seconds, "threads": 1,
                                   "mip_rel_gap": 0.0, "random_seed": 237})
        stats = {"status": int(result.status), "columns": len(ids)}
        if result.x is None:
            return None, stats
        chosen = np.rint(result.x).astype(np.int64)
        assert np.max(np.abs(chosen - result.x)) < 1e-4
        used = [self.columns[i] for i in ids[chosen == 1]]
        covered = [a for block in used for a in block]
        assert set(covered) <= remaining and len(covered) == len(set(covered))
        partition = used + [(a,) for a in sorted(remaining - set(covered))]
        assert len(partition) <= slots
        while len(partition) < slots:
            block = next(group for group in partition if len(group) > 1)
            partition.remove(block)
            partition.extend(((block[0],), block[1:]))
        stats["chosen"] = len(used)
        return partition, stats


def select_relaxed(packet, complement, k, e, cap, deadline, strict_weights=None, loose_count=None):
    start = time.process_time()
    n = packet.n
    row = {"grade": "UNKNOWN", "rounds": [], "weight_cuts": [], "temporary_skips": []}
    cliques = clique_witnesses(packet, deadline)
    fallback = [int(a in cliques[0]) for a in range(n)]
    weights = strict_weights["weights"] if strict_weights else fallback
    model = cp_model.CpModel()
    rep = [model.new_bool_var(f"loose_{a}") for a in range(n)]
    slots = []
    for i in range(e):
        members = [model.new_bool_var(f"slot_{i}_{a}") for a in range(n)]
        model.add_linear_constraint(sum(members), 1, cap)
        for subset in packet.cuts[2]:
            model.add_bool_or(members[a].Not() for a in subset)
        if slots:
            for a, use in enumerate(members):
                model.add_bool_or(slots[-1][:a]).only_enforce_if(use)
        slots.append(members)
    for a, use in enumerate(rep):
        model.add(sum(members[a] for members in slots) == use)
    if loose_count is not None:
        model.add(sum(rep) == loose_count)

    def add_weight(cert):
        w = cert["weights"]
        maximum = cert["max_strict"]
        assert sum(w) == cert["total"] and max(complement.matrix @ np.asarray(w)) <= maximum
        lower = cert["total"] - (k - e) * maximum
        model.add(sum(w[a] * rep[a] for a in range(n) if w[a]) >= lower)

    if strict_weights:
        add_weight(strict_weights)
    for clique in cliques:
        if len(clique) > k - e:
            model.add(sum(rep[a] for a in clique) >= len(clique) - (k - e))

    order = sorted(range(n), key=lambda a: (-weights[a], a))
    model.add_decision_strategy([rep[a] for a in order], cp_model.CHOOSE_FIRST, cp_model.SELECT_MAX_VALUE)
    for attempt in range(36):
        remaining = deadline - time.process_time()
        if remaining <= 0.5:
            break
        solver = cp_model.CpSolver()
        solver.parameters.num_search_workers = 1
        solver.parameters.random_seed = 237 + attempt
        solver.parameters.max_time_in_seconds = min(remaining, 7)
        solver.parameters.search_branching = cp_model.FIXED_SEARCH
        status = solver.solve(model)
        record = {"master": solver.status_name(status), "master_branches": solver.num_branches,
                  "master_wall": solver.wall_time}
        row["rounds"].append(record)
        if status == cp_model.UNKNOWN:
            continue
        if status == cp_model.MODEL_INVALID:
            raise ValueError(solver.response_stats())
        if status == cp_model.INFEASIBLE:
            break
        relaxed = [tuple(a for a, flag in enumerate(slot) if solver.value(flag)) for slot in slots]
        cut_count = 0
        for group in relaxed:
            cut, _ = packet.assess(group, 2)
            if cut is not None:
                for slot in slots:
                    model.add_bool_or(slot[a].Not() for a in cut[1])
                cut_count += 1
        record["relaxed"] = relaxed
        record["failed_slots"] = cut_count
        if cut_count:
            continue

        removed = tuple(sorted(a for group in relaxed for a in group))
        eligible = complement.eligible(removed)
        base = time.process_time()
        cert = complement.cut(removed, eligible, k - e, min(deadline, base + 3.5))
        if cert is not None:
            add_weight(cert)
            row["weight_cuts"].append(cert)
            record["strict"] = "WEIGHT_REFUTED"
            continue

        shortlist = complement.shortlist(eligible, weights)
        strict, record["short_solve"] = complement.solve(
            removed, shortlist, k - e, min(deadline, time.process_time() + 4)
        )
        if strict is None:
            strict, record["full_solve"] = complement.solve(
                removed, eligible, k - e, min(deadline, time.process_time() + 10)
            )
        if strict is not None:
            witness = packet.witness([*strict, *relaxed], k, e, cap)
            row.update(grade="SAT", witness=witness,
                       exceptions=sum(lead == 2 for _, lead, _ in witness))
            break
        row["temporary_skips"].append(removed)
        model.add_forbidden_assignments(rep, [[int(a in removed) for a in range(n)]])
    row["cpu_seconds"] = round(time.process_time() - start, 6)
    return row


def verify_small(deadline):
    from qualify import set_partitions
    from replay import bounded_valid

    checks = 0
    cases = (
        (3, ((0, 0, 1, 1, 2, 2), (1, 1, 2, 2, 0, 0))),
        (5, ((4, 2, 0, 1, 2, 3, 1, 4, 3, 1), (2, 4, 0, 1, 4, 3))),
        (6, ((5, 1, 2, 3, 5, 4, 1, 0), (3, 3, 4, 5, 0, 1, 4, 2, 4, 5))),
    )
    for n, bodies in cases:
        packet = Packet(bodies, n, deadline)
        complement = StrictComplement(packet, packet.strict_catalog(CAP, deadline))
        for nremoved in range(min(n - 1, 2) + 1):
            for removed in combinations(range(n), nremoved):
                available = sorted(set(range(n)) - set(removed))
                menu = {tuple(available[i] for i in group)
                        for partition in set_partitions(len(available)) for group in partition}
                legal = {block for block in menu
                         if len(block) <= CAP and all(bounded_valid(b, block, 1) for b in bodies)}
                smallest = min(len(p) for p in set_partitions(len(available))
                               if all(tuple(available[i] for i in g) in legal for g in p))
                for slots in range(1, len(available) + 1):
                    eligible = complement.eligible(removed)
                    strict, status = complement.solve(removed, eligible, slots, deadline)
                    assert (strict is not None) == (slots >= smallest)
                    if strict is not None:
                        packet.witness(strict + [(a,) for a in removed], slots + nremoved, 0, CAP)
                    else:
                        assert status["status"] == 2
                    checks += 1
    return checks


def evaluate(bodies, ceiling, seconds, utc, seed, attempts, weights=None, price=False, loose_count=None):
    start = time.process_time()
    deadline = start + seconds
    packet = Packet(bodies, N, deadline)
    catalog = packet.strict_catalog(CAP, deadline)
    complement = StrictComplement(packet, catalog)
    if price and weights is None:
        weights = strict_bound(packet, catalog, min(deadline, time.process_time() + 4))
    result = select_relaxed(packet, complement, K, ceiling, CAP, deadline, weights, loose_count)
    if result["grade"] == "SAT":
        result["local_replay"] = verify_witness(bodies, result["witness"], N, K, ceiling, CAP)
    broad = prefixed_cuts(packet, 2)
    for cut in broad:
        verify_cut(bodies, 2, cut)
    row = {"utc": utc, "seed": seed, "attempts": attempts, "signature": signature(bodies),
           "decisions": {ceiling: result}, "initial_weight": weights, "loose_count": loose_count,
           "nonpair_cuts": {2: broad}, "cpu_seconds": round(time.process_time() - start, 6)}
    print(seed, ceiling, result["grade"], len(result["rounds"]), len(result["weight_cuts"]),
          len(result["temporary_skips"]), row["cpu_seconds"], flush=True)
    return row


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("qualify", "eye", "nulls", "more_nulls", "tight"))
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    parser.add_argument("--seed", type=int, choices=range(2373002, 2373012))
    args = parser.parse_args()
    start = time.process_time()
    if args.stage == "qualify":
        deadline = start + 55
        micro = verify_small(deadline)
        rows = []
        for seed in range(2375000, 2375003):
            bodies, _, _, _ = mixed_case(seed)
            rows.append(evaluate(bodies, 4, 8, args.utc, seed, ()))
        for index in (0, 11):
            bodies, _, ceiling = plant(index)
            rows.append(evaluate(bodies, ceiling, 8, args.utc, 2372000 + index, ()))
        write("relaxed_qualification", {"utc": args.utc, "micro": micro, "plants": rows,
                                        "cpu_seconds": time.process_time() - start})
    else:
        validated = json.loads((OUT / "relaxed_qualification.json").read_text())
        audited = json.loads((OUT / "replay_weights.json").read_text())
        assert validated["micro"] > 0 and len(validated["plants"]) == 5
        eyes = read_eyes()
        seeds = [None] if args.stage in ("eye", "tight") else [2373000, 2373001]
        if args.stage == "more_nulls":
            seeds = [args.seed] if args.seed is not None else list(range(2373002, 2373012))
        by_seed = {row["seed"]: row["data"] for row in audited["rows"]}
        for seed in seeds:
            label = "eye" if seed is None else f"null_{seed}"
            weights = None
            if by_seed.get(seed, {}).get("strict"):
                data = json.loads((OUT / f"weights_{label}.json").read_text())
                weights = data["strict"]
            bodies, attempts = (eyes, ()) if seed is None else screen.read_shuffle(eyes, seed, cutoff=24, bins=3)
            if args.stage == "more_nulls":
                answer = evaluate(bodies, 3, 18, args.utc, seed, attempts, weights, price=True)
                write(f"relaxed_{label}_3", answer)
                continue
            if args.stage == "tight":
                answer = evaluate(bodies, 3, 65, args.utc, seed, attempts, weights, loose_count=14)
                write("relaxed_tight", answer)
                continue
            for e in CEILINGS:
                seconds = (150 if e == 3 else 120) if seed is None else 20
                answer = evaluate(bodies, e, seconds, args.utc, seed, attempts, weights)
                write(f"relaxed_{label}_{e}", answer)
                if answer["decisions"][e]["grade"] == "SAT":
                    break
    print("relaxed", args.stage, round(time.process_time() - start, 6), flush=True)


if __name__ == "__main__":
    main()
