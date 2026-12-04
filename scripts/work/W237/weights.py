"""Price a weighted cover with exact, hereditary lead-two separation."""

from argparse import ArgumentParser
from itertools import combinations
import json
import math
import random
import time
import warnings

import numpy as np
from scipy.optimize import linprog, OptimizeWarning
from scipy.sparse import coo_matrix

from controls import plant
from model import CAP, K, N, OUT, Packet, read_eyes, screen
from replay import bounded_valid, signature
from run import write

SCALE = 1_000_000


class BroadPricing:
    def __init__(self, packet, cap):
        self.packet = packet
        self.cap = cap
        self.legal = set()
        self.nodes = 0

    def scan(self, weights, deadline, cutoff=None, limit=128):
        """Find the exact maximum, or a batch above the supplied cutoff."""
        order = sorted(range(self.packet.n), key=lambda a: (-weights[a], a))
        positive = tuple(a for a in order if weights[a] > 0)
        graph = self.packet.graphs[2]
        best = (weights[order[0]], (order[0],))
        violators = []
        if cutoff is not None and best[0] > cutoff:
            violators.extend((a,) for a in order if weights[a] > cutoff)
        if not positive:
            return best, violators

        def visit(block, score, remaining):
            nonlocal best
            self.nodes += 1
            if self.nodes % 128 == 0:
                screen.check_time(deadline)
            for i, a in enumerate(remaining):
                if cutoff is not None and len(violators) >= limit:
                    return
                threshold = best[0] if cutoff is None else cutoff
                capacity = self.cap - len(block)
                if score + sum(weights[v] for v in remaining[i:i + capacity]) <= threshold:
                    break
                group = tuple(sorted((*block, a)))
                if len(group) > 2 and group not in self.legal:
                    if self.packet.assess(group, 2)[0] is not None:
                        continue
                    self.legal.add(group)
                value = score + weights[a]
                if value > best[0]:
                    best = (value, group)
                if cutoff is not None and value > cutoff and len(group) > 1:
                    violators.append(group)
                if len(group) < self.cap:
                    suffix = tuple(v for v in remaining[i + 1:] if graph[a] >> v & 1)
                    if suffix:
                        visit(group, value, suffix)

        visit((), 0, positive)
        return best, violators


def sparse_rows(n, columns, include_class=False):
    row, col = [], []
    for i, group in enumerate(columns):
        block = (*group, n) if include_class else group
        row.extend([i] * len(block))
        col.extend(block)
    width = n + int(include_class)
    return coo_matrix((np.ones(len(row)), (row, col)), shape=(len(columns), width)).tocsr()


def high_lp(goal, deadline, matrix, rhs, bounds):
    remaining = deadline - time.process_time()
    screen.check_time(deadline)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=OptimizeWarning, message="Unrecognized options detected.*")
        return linprog(goal, A_ub=matrix, b_ub=rhs, bounds=bounds, method="highs-ds",
                       options={"threads": 1, "time_limit": min(remaining, 6)})


def strict_bound(packet, strict, deadline):
    n = packet.n
    matrix = sparse_rows(n, strict)
    active = set(i for i, group in enumerate(strict) if len(group) <= 2)
    best = None
    for _ in range(32):
        indices = sorted(active)
        try:
            lp = high_lp(-np.ones(n), deadline, matrix[indices], np.ones(len(indices)), (0, 1))
        except screen.Capped:
            break
        if not lp.success:
            break
        weights = np.rint(lp.x * SCALE).astype(np.int64)
        max_weight = int((matrix @ weights).max())
        candidates = {"weights": weights.tolist(), "max_strict": max_weight,
                      "total": int(weights.sum()), "lp_objective": -float(lp.fun)}
        if best is None or candidates["total"] * best["max_strict"] > best["total"] * max_weight:
            best = candidates
        scores = matrix @ lp.x
        scores[indices] = 0
        violations = np.flatnonzero(scores > 1 + 1e-8)
        if not len(violations):
            break
        if len(violations) > 128:
            violations = violations[np.argpartition(scores[violations], -128)[-128:]]
        active.update(violations.tolist())
    if best:
        best["minimum_strict_classes"] = -(-best["total"] // best["max_strict"])
    return best


def mixed_bound(packet, strict, k, cap, deadline):
    n = packet.n
    strict_set = set(strict)
    initial = {block for block in combinations(range(n), 2)
               if packet.graphs[2][block[0]] >> block[1] & 1 and block not in strict_set}
    rng = random.Random(237)
    broad = BroadPricing(packet, cap)
    # Diverse legal groups keep the restricted problem bounded and reduce
    # rounds spent learning different large groups with the same weights.
    for _ in range(256):
        order = rng.sample(range(n), n)
        group = ()
        for a in order:
            candidate = tuple(sorted((*group, a)))
            if any(not (packet.graphs[2][a] >> other & 1) for other in group):
                continue
            if len(candidate) >= 3 and packet.assess(candidate, 2)[0] is not None:
                continue
            group = candidate
            if len(group) == cap:
                break
        if group not in strict_set:
            initial.add(group)
    active_strict = {i for i, group in enumerate(strict) if len(group) <= 2}
    active_broad = initial
    strict_matrix = sparse_rows(n, strict, include_class=True)
    strict_weights = sparse_rows(n, strict)
    trace = []
    best = None
    for turn in range(42):
        if time.process_time() >= deadline:
            break
        selected = sorted(active_strict)
        rows = [strict[i] for i in selected] + sorted(active_broad)
        matrix = sparse_rows(n, rows, include_class=True)
        rhs = np.r_[np.zeros(len(selected)), np.ones(len(active_broad))]
        lp = high_lp(-np.asarray([1] * n + [k]), deadline, matrix, rhs,
                     [(-4, 4)] * n + [(-20, 20)])
        if not lp.success:
            break
        w = lp.x[:n].tolist()
        coefficient = lp.x[n]
        scores = strict_matrix @ lp.x
        scores[selected] = 0
        missing = np.flatnonzero(scores > 1e-8)
        if len(missing) > 128:
            missing = missing[np.argpartition(scores[missing], -128)[-128:]]
        active_strict.update(missing.tolist())
        try:
            _, candidates = broad.scan(w, deadline, cutoff=1 - coefficient + 1e-8)
            pending = set(candidates) - strict_set - active_broad
            active_broad.update(pending)
            if turn % 4 == 0 or not len(missing) and not pending:
                integer = np.rint(lp.x[:n] * SCALE).astype(np.int64)
                max_strict = int((strict_weights @ integer).max())
                (max_broad, maximizing_class), _ = broad.scan(integer.tolist(), deadline)
                price = min(-max_strict, SCALE - max_broad)
                total = int(integer.sum()) + k * price
                if best is None or total > best["scaled_lower"]:
                    best = {
                        "scaled_lower": total, "minimum_exceptions": -(-total // SCALE),
                        "weights": integer.tolist(), "class_price": price, "scale": SCALE,
                        "max_strict": max_strict, "max_broad": max_broad,
                        "maximizing_broad_class": maximizing_class,
                    }
        except screen.Capped:
            break
        trace.append({"turn": turn, "restricted_objective": -float(lp.fun),
                      "added_strict": len(missing), "added_broad": len(pending)})
        if not len(missing) and not pending:
            break
    return {"certificate": best, "rounds": trace, "pricing_nodes": broad.nodes}


def exhaustive_group_menu(bodies, n, cap, lead):
    return [group for size in range(1, min(n, cap) + 1) for group in combinations(range(n), size)
            if all(bounded_valid(body, group, lead) for body in bodies)]


def qualify(deadline):
    rng = random.Random(2374000)
    checks = 0
    for n in range(2, 8):
        for repeat in range(3):
            bodies = tuple(tuple(rng.choices(range(n), k=n + 2 * repeat)) for _ in range(2))
            packet = Packet(bodies, n, deadline)
            broad = BroadPricing(packet, CAP)
            catalog = exhaustive_group_menu(bodies, n, CAP, 2)
            for _ in range(10):
                w = rng.choices(range(-5, 6), k=n)
                expected = max(sum(w[a] for a in block) for block in catalog)
                (actual, group), _ = broad.scan(w, deadline)
                assert actual == expected and group in catalog
                cutoff = expected - 1
                _, above = broad.scan(w, deadline, cutoff=cutoff)
                assert all(group in catalog and sum(w[a] for a in group) > cutoff for group in above)
                assert above
                checks += 1
    return checks


def evaluate(bodies, seed, attempts, utc, cap_seconds):
    start = time.process_time()
    deadline = start + cap_seconds
    packet = Packet(bodies, N, deadline)
    catalog = packet.strict_catalog(CAP, deadline)
    try:
        strict = strict_bound(packet, catalog, min(deadline, time.process_time() + 8))
    except screen.Capped:
        strict = None
    try:
        mixed = mixed_bound(packet, catalog, K, CAP, deadline)
    except screen.Capped:
        mixed = {"certificate": None, "rounds": [], "capped": True}
    result = {"seed": seed, "attempts": attempts, "utc": utc, "signature": signature(bodies),
              "strict": strict, "mixed": mixed, "cpu_seconds": round(time.process_time() - start, 6)}
    print(seed, "strict", strict and strict["minimum_strict_classes"],
          "mixed", mixed["certificate"] and mixed["certificate"]["scaled_lower"],
          "rounds", len(mixed["rounds"]), result["cpu_seconds"], flush=True)
    return result


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("qualify", "eye", "nulls"))
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    if args.stage == "qualify":
        checks = qualify(start + 35)
        records = []
        for index in (2, 3):
            bodies, _, ceiling = plant(index)
            row = evaluate(bodies, 2372000 + index, (), args.utc, 18)
            mixed = row["mixed"]["certificate"]
            assert mixed is None or mixed["minimum_exceptions"] <= ceiling
            records.append(row)
        write("weights_qualification", {"utc": args.utc, "checks": checks, "plants": records,
                                        "cpu_seconds": time.process_time() - start})
    else:
        validated = json.loads((OUT / "weights_qualification.json").read_text())
        assert validated["checks"] == 180
        eyes = read_eyes()
        seeds = [None] if args.stage == "eye" else list(range(2373000, 2373006))
        for seed in seeds:
            bodies, attempts = (eyes, []) if seed is None else screen.read_shuffle(eyes, seed, cutoff=24, bins=3)
            row = evaluate(bodies, seed, attempts, args.utc, 100 if seed is None else 22)
            write("weights_eye" if seed is None else f"weights_null_{seed}", row)
    print("weights", args.stage, round(time.process_time() - start, 6), flush=True)


if __name__ == "__main__":
    main()
