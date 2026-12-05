"""Bounded exact joint completion of synthetic F83 partial mappings."""

from itertools import combinations, permutations
import json
from random import Random
import time

from core import RESULTS, complete, inversion_word, native, replay_rank, replay_word, star_decomposition
from joint import actual_complete_affine_rank, affine_actions, components, score_chart
from plants import POPCOUNT, Q, SEED
from run import restrictions, write

SUPPORT_CAP = 20_000
NODE_CAP = 500_000


class CapReached(Exception):
    pass


class Budget:
    def __init__(self):
        self.supports = 0
        self.nodes = 0

    def new_support(self):
        if self.supports == SUPPORT_CAP:
            raise CapReached("supports")
        self.supports += 1

    def new_node(self):
        if self.nodes == NODE_CAP:
            raise CapReached("nodes")
        self.nodes += 1


def shifted(q, slope, x, y):
    return (x + slope * y) * pow(slope + 1, -1, q) % q


def exact_trade(q, slope, support, known, rank_cap, budget):
    """Find a permutation and trade on S with at most rank_cap inversions."""
    shifts = {shifted(q, slope, x, y) for x, y in known.items()}
    xs = sorted(support - known.keys())
    ys = sorted(support - set(known.values()))
    zs = sorted(support - shifts)
    n = len(xs)
    allowed_cycles = rank_cap - len(support)
    _, cycles = components(known)
    if allowed_cycles < len(cycles) or (not known and support and allowed_cycles == 0):
        return None
    col_for_sum = {z: i + 2 * n for i, z in enumerate(zs)}
    choices, col_masks = [], [0] * (3 * n)
    for i, x in enumerate(xs):
        for j, y in enumerate(ys, n):
            if x == y:
                continue
            k = col_for_sum.get(shifted(q, slope, x, y))
            if k is None:
                continue
            bit = 1 << len(choices)
            cols = (i, j, k)
            for col in cols:
                col_masks[col] |= bit
            choices.append((x, y, cols))
    rows = [(x, y, col_masks[i] | col_masks[j] | col_masks[k], (1 << i) | (1 << j) | (1 << k))
            for x, y, (i, j, k) in choices]
    h = dict(known)

    def search(row_mask, col_mask, closed):
        if not col_mask:
            return True
        budget.new_node()
        best, active = len(rows) + 1, col_mask
        while active:
            bit = active & -active
            active ^= bit
            available = row_mask & col_masks[bit.bit_length() - 1]
            count = POPCOUNT(available)
            if not count:
                return False
            if count < best:
                best, options = count, available
        while options:
            bit = options & -options
            options ^= bit
            x, y, conflict, cover = rows[bit.bit_length() - 1]
            tail = y
            while tail in h:
                tail = h[tail]
            next_closed = closed + (tail == x)
            next_cols = col_mask ^ cover
            if next_closed > allowed_cycles or (next_cols and next_closed == allowed_cycles and tail == x):
                continue
            h[x] = y
            if search(row_mask & ~conflict, next_cols, next_closed):
                return True
            del h[x]
        return False

    if search((1 << len(rows)) - 1, (1 << len(col_masks)) - 1, len(cycles)):
        return h
    return None


def support_plan(q, pairs, config):
    a, _, inv, _ = config
    h = {x: inv[y] for x, y in pairs}
    known = {x: y for x, y in h.items() if x != y}
    forced = set(known) | set(known.values()) | {shifted(q, a, x, y) for x, y in known.items()}
    observed_fixed = {x for x, y in h.items() if x == y}
    optional = sorted(set(range(q)) - forced - observed_fixed)
    return known, forced, optional


def certificate(q, pairs, rank_cap, config, h):
    a, b, _, _ = config
    g = tuple(h.get(x, x) for x in range(q))
    perm = tuple((a * x + b) % q for x in g)
    assert complete(q, perm) and all(perm[x] == y for x, y in pairs)
    affine = tuple((a * x + b) % q for x in range(q)) + (q,)
    residual = [None] * (q + 1)
    for x, y in enumerate(perm + (q,)):
        residual[affine[x]] = y
    swaps = star_decomposition(q, residual)
    assert len(swaps) <= rank_cap
    word = inversion_word(q, affine, swaps)
    assert replay_word(q, word) == perm
    return {"affine": [a, b], "permutation": perm, "rank_upper": len(swaps), "word": word}


def solve(q, pairs, rank_cap, affines):
    budget = Budget()
    if len({(x + y) % q for x, y in pairs}) != len(pairs):
        return {"status": "UNSAT", "reason": "observed_sum_collision", "charts": 0, "supports": 0, "nodes": 0}
    eligible = []
    for config in affines:
        rank = score_chart(q, pairs, config, 2 * q)
        if rank is not None and rank <= rank_cap:
            eligible.append((rank, config))
    maximum_support = max(0, rank_cap - 1)
    visited = 0

    def outcome(status, **extra):
        return {"status": status, "charts": len(eligible), "charts_visited": visited,
                "supports": budget.supports, "nodes": budget.nodes, **extra}

    try:
        for _, config in sorted(eligible):
            visited += 1
            a = config[0]
            known, forced, optional = support_plan(q, pairs, config)
            for size in range(len(forced), min(maximum_support, len(forced) + len(optional)) + 1):
                if size == 1:
                    continue
                for extra in combinations(optional, size - len(forced)):
                    budget.new_support()
                    support = forced | set(extra)
                    candidate = exact_trade(q, a, support, known, rank_cap, budget)
                    if candidate is not None:
                        witness = certificate(q, pairs, rank_cap, config, candidate)
                        return outcome("SAT", witness=witness)
    except CapReached as limit:
        return outcome("UNKNOWN", limit=str(limit))
    return outcome("UNSAT", reason="exhausted_affine_supports")


def control_small(q):
    started = time.monotonic()
    rng = Random(SEED)
    perms = list(permutations(range(q)))
    cases = set()
    for d in range(q + 1):
        for _ in range(12):
            perm = rng.choice(perms)
            cases.add(tuple((x, perm[x]) for x in sorted(rng.sample(range(q), d))))
    affines = tuple(affine_actions(q))
    independent = {}
    for perm in perms:
        if complete(q, perm):
            rank = actual_complete_affine_rank(q, perm, affines)
            for part in restrictions(perm):
                if part in cases:
                    independent[part] = min(rank, independent.get(part, 2 * q))
    sat = unsat = 0
    for part in sorted(cases):
        for cap in range(3 * q // 2 + 1):
            result = solve(q, part, cap, affines)
            if independent.get(part, 2 * q) <= cap:
                assert result["status"] == "SAT"
                sat += 1
            else:
                assert result["status"] == "UNSAT"
                unsat += 1
    return {"q": q, "distinct_partial_injections": len(cases), "sat": sat, "unsat": unsat,
            "seconds": time.monotonic() - started}


def main():
    started = time.monotonic()
    small = [control_small(q) for q in (5, 7)]
    joint = json.loads((RESULTS / "joint.json").read_text())
    exposure = json.loads((RESULTS / "exposure.json").read_text())
    plants = json.loads((RESULTS / "plants.json").read_text())
    affines = tuple(affine_actions(Q))
    positives = [p for p in plants["packets"] if p["complete"] and p["scores"]["projective"]["rank"]["value"] <= 40]
    control_receipts, target_receipts = [], []
    for label, witness in exposure["witnesses"].items():
        stop = joint["f83"]["exposure"][label]["thresholds"][20]["combined_first_rejection"]
        domain = [x for x, _ in witness["arrows"]]
        for d in range(stop - 4, stop + 1):
            for plant in positives:
                pairs = tuple((x, plant["permutation"][x]) for x in domain[:d])
                result = solve(Q, pairs, 40, affines)
                assert result["status"] == "SAT"
                control_receipts.append({"id": plant["id"], "order": label, "exposure": d, **result})
            pairs = witness["arrows"][:d]
            start = time.monotonic()
            result = solve(Q, pairs, 40, affines)
            if d == stop:
                assert result["status"] == "UNSAT"
            target_receipts.append({"order": label, "exposure": d, "seconds": time.monotonic() - start, **result})
    sats = [r for r in target_receipts + control_receipts if r["status"] == "SAT"]
    all_pairs = [tuple(enumerate(r["witness"]["permutation"])) for r in sats]
    for receipt, pairs, rank in zip(sats, all_pairs, native(Q, all_pairs, rank_only=True)):
        assert rank["projective"]["rank"]["value"] <= receipt["witness"]["rank_upper"] <= 40
        replay_rank(Q, pairs, rank["projective"]["rank"])
    write("complete_boundary.json", {"small": small, "controls": control_receipts, "targets": target_receipts,
                                      "support_cap": SUPPORT_CAP, "node_cap": NODE_CAP,
                                      "seconds": time.monotonic() - started})


if __name__ == "__main__":
    main()
