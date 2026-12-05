"""Construct a used-row bank with a common cycle type by checked local changes."""

import json
import random
from math import gcd
from time import perf_counter, process_time

import bank
import replay
from capacity import observed_rows
from fixed_points import fixed_points, switches
from run import LEADING, N, RESULTS, load_eyes, save, utc

SEED = 20261203430
SIZES = (19, 29)
DOSES = (45, 60)
STEP_CAP = 600
CPU_CAP = 180


def cycles(mapping):
    seen = set()
    result = []
    for root in range(len(mapping)):
        if root in seen:
            continue
        route = []
        u = root
        while u not in seen:
            seen.add(u)
            route.append(u)
            u = mapping[u]
        assert u == root
        result.append(route)
    return result


def cycle_score(row, required):
    parts = [cycle for cycle in cycles(row) if len(cycle) > 1]
    excess = len(parts) - 1
    trapped = sum(all((u, row[u]) in required for u in cycle) for cycle in parts) if excess else 0
    return trapped, excess


def use_count(row, required):
    return sum((u, v) in required for u, v in enumerate(row))


class Surgery:
    def __init__(self, moves, required):
        self.moves = [row.copy() for row in moves]
        self.required = required
        self.occupied = {(u, v) for move in moves for u, v in enumerate(move)}
        self.history = []

    def transfer(self, a, u, b, others):
        """Relocate one observed edge and preserve all other required edges."""
        donor, recipient = self.moves[a], self.moves[b]
        target = donor[u]
        x = recipient[u]
        z = recipient.index(target)
        if x == u or z == target or x == z:
            return
        if (u, x) in self.required or (z, target) in self.required or (z, x) in self.occupied:
            return
        for w in others:
            y = donor[w]
            if w == u or y == w or u == y or w == target or (w, y) in self.required:
                continue
            removed = {(u, target), (w, y), (u, x), (z, target)}
            added = {(u, y), (w, target), (u, target), (z, x)}
            if len(removed) != 4 or len(added) != 4:
                continue
            if any(edge in self.occupied and edge not in removed for edge in added):
                continue
            yield [(a, u, y), (a, w, target), (b, u, target), (b, z, x)]

    def apply(self, changes, phase):
        step = [(i, u, self.moves[i][u], v) for i, u, v in changes]
        self.occupied.difference_update((u, old) for _, u, old, _ in step)
        for i, u, _, v in step:
            assert (u, v) not in self.occupied
            self.moves[i][u] = v
            self.occupied.add((u, v))
        self.history.append({"phase": phase, "edits": step})

    def improves(self, changes):
        changed_rows = {i: self.moves[i].copy() for i, _, _ in changes}
        for i, u, v in changes:
            changed_rows[i][u] = v
        if any(use_count(row, self.required) == 0 for row in changed_rows.values()):
            return False
        old_scores = [cycle_score(self.moves[i], self.required) for i in changed_rows]
        new_scores = [cycle_score(row, self.required) for row in changed_rows.values()]
        return tuple(map(sum, zip(*new_scores))) < tuple(map(sum, zip(*old_scores)))

    def fill_empty(self):
        counts = [use_count(row, self.required) for row in self.moves]
        empty = counts.index(0)
        for a, donor in enumerate(self.moves):
            if counts[a] < 2:
                continue
            for u, v in enumerate(donor):
                if (u, v) in self.required:
                    for changes in self.transfer(a, u, empty, range(N)):
                        return changes
        return None

    def direct_merge(self, partitions):
        for i, membership in partitions.items():
            row = self.moves[i]
            candidates = [u for u in sorted(membership) if (u, row[u]) not in self.required]
            for position, u in enumerate(candidates):
                for v in candidates[position + 1:]:
                    if membership[u] == membership[v]:
                        continue
                    if (u, row[v]) not in self.occupied and (v, row[u]) not in self.occupied:
                        return [(i, u, row[v]), (i, v, row[u])]
        return None

    def transfer_merge(self, partitions, deadline):
        for a, membership in partitions.items():
            if use_count(self.moves[a], self.required) < 2:
                continue
            for u in sorted(membership):
                if process_time() > deadline:
                    raise TimeoutError("transfer trial hit the case cap")
                if (u, self.moves[a][u]) not in self.required:
                    continue
                others = [w for w in sorted(membership) if membership[w] != membership[u]]
                for b in range(len(self.moves)):
                    if b == a:
                        continue
                    for changes in self.transfer(a, u, b, others):
                        if self.improves(changes):
                            return changes
        return None

    def exchange_colours(self, deadline):
        for a, first in enumerate(self.moves):
            for b in range(a + 1, len(self.moves)):
                if process_time() > deadline:
                    raise TimeoutError("color exchanges hit the case cap")
                second = self.moves[b]
                inverse = {v: u for u, v in enumerate(second)}
                for sources in cycles([inverse[v] for v in first]):
                    if any(first[u] == u or second[u] == u for u in sources):
                        continue
                    changes = [(a, u, second[u]) for u in sources]
                    changes.extend((b, u, first[u]) for u in sources)
                    if self.improves(changes):
                        return changes
        return None

    def finish(self, deadline):
        while len(self.history) < STEP_CAP:
            if process_time() > deadline:
                return "CPU cap"
            if any(use_count(row, self.required) == 0 for row in self.moves):
                change = self.fill_empty()
                if change is None:
                    return "unused row without admissible transfer"
                self.apply(change, "fill")
                continue
            partitions = {}
            for i, row in enumerate(self.moves):
                parts = [cycle for cycle in cycles(row) if len(cycle) > 1]
                if len(parts) > 1:
                    partitions[i] = {u: p for p, members in enumerate(parts) for u in members}
            if not partitions:
                return "complete"
            change = self.direct_merge(partitions)
            if change is not None:
                self.apply(change, "merge")
                continue
            change = self.transfer_merge(partitions, deadline)
            if change is not None:
                self.apply(change, "transfer_merge")
                continue
            change = self.exchange_colours(deadline)
            if change is not None:
                self.apply(change, "colour_exchange")
                continue
            return "no improving admissible change"
        return "change cap"


def validate_used_cycles(moves, required):
    points = fixed_points(moves)
    row_for = replay.check_bank(N, False, moves, required, len(moves))
    for row, point in zip(moves, points):
        start = next(u for u in range(N) if u != point)
        walked = set()
        u = start
        for _ in range(N - 1):
            assert u != point and u not in walked
            walked.add(u)
            u = row[u]
        assert u == start and walked == set(range(N)) - {point}
    sizes = [use_count(row, required) for row in moves]
    assert min(sizes) >= 1 and sum(sizes) == len(required)
    return sizes, row_for


def replay_history(original, required, history):
    """Reconstruct intermediate rows and independently check each whole bank."""
    moves = [row.copy() for row in original]
    points = fixed_points(moves)
    for operation in history:
        for i, u, previous, target in operation["edits"]:
            assert moves[i][u] == previous
            moves[i][u] = target
        assert fixed_points(moves) == points
        replay.check_bank(N, False, moves, required, len(moves))
    return moves


def construct(original, required, packet=None, trim=0):
    started = process_time()
    engine = Surgery(original, required)
    initial = [use_count(row, required) for row in original]
    score = tuple(map(sum, zip(*(cycle_score(row, required) for row in original))))
    try:
        reason = engine.finish(started + CPU_CAP)
    except TimeoutError:
        reason = "CPU cap"
    moved = replay_history(original, required, engine.history)
    assert moved == engine.moves
    case = {"k": len(moved), "status": "FEASIBLE" if reason == "complete" else "UNKNOWN",
            "reason": reason, "initial_usage": initial, "initial_score": score,
            "changes": engine.history, "process_seconds": process_time() - started}
    if reason == "complete":
        sizes, row_for = validate_used_cycles(moved, required)
        case.update({"bank": moved, "observed_edges_per_row": sizes})
        if packet is not None:
            case["physical_pair_replay_count"] = replay.replay_occurrences(packet, trim, moved, row_for)
    return case


def affine_control(k, pct, rng):
    exponent = rng.choice([e for e in range(1, N - 1) if gcd(e, N - 1) == 1])
    slope = pow(2, exponent, N)
    chart = [LEADING, *rng.sample([u for u in range(N) if u != LEADING], N - 1)]
    intercepts = rng.sample(range(1, N), k)
    inverse = {v: u for u, v in enumerate(chart)}
    supplied = [[chart[(slope * inverse[u] + b) % N] for u in range(N)] for b in intercepts]
    required = set()
    for move in supplied:
        eligible = [u for u, v in enumerate(move) if u != v and u != LEADING]
        sources = [LEADING, *rng.sample(eligible, pct * (N - 1) // 100 - 1)]
        required.update((u, move[u]) for u in sources)
    validate_used_cycles(supplied, required)
    allowed = bank.allowed_rows(N, True)
    minimum, factor, _ = bank.minimum(observed_rows(N, required), allowed)
    assert minimum == k
    original, changes = switches(bank.decompose(factor), required)
    if original is None:
        result = {"status": "UNKNOWN", "reason": "one-fixed-point preflight stalled", "changes": changes}
    else:
        result = construct(original, required)
    result.update({"k": k, "dose_percent": pct, "slope": slope, "intercepts": intercepts,
                   "observed_edges": len(required)})
    return result


def block_control(k):
    block = set(range(k + 1))
    required = {(u, v) for u in block for v in block if u != v}
    allowed = bank.allowed_rows(N, True)
    k_found, factor, _ = bank.minimum(observed_rows(N, required), allowed)
    assert k_found == k
    moves = bank.decompose(factor)
    replay.check_bank(N, True, moves, required, k)
    assert all({row[u] for u in block} == block for row in moves)
    degrees, _ = bank.degree_vectors(observed_rows(N, required))
    assert all(degrees[u] == k and {v for a, v in required if a == u} <= block for u in block)
    assert len(block) < N - 1 and N - len(block) >= 2
    return {"k": k, "preserved_subset": sorted(block), "complement_size": N - len(block),
            "any_common_82_cycle": False}


def main():
    cpu, wall, start = process_time(), perf_counter(), utc()
    rng = random.Random(SEED)
    plants = [affine_control(k, dose, rng) for k in SIZES for dose in DOSES]
    traps = [block_control(k) for k in SIZES]
    eyes, _ = load_eyes()
    baseline = json.loads((RESULTS / "fixed_points.json").read_text(encoding="utf-8"))["eyes"]
    cases = {}
    for scope, trim in (("retained", 0), ("trimmed", 1)):
        required = set(replay.graph(eyes, trim))
        cases[scope] = [construct(case["bank"], required, eyes, trim) for case in baseline[scope]]
    save("cycle_type.json", {"controls": plants, "trapped_controls": traps, "eyes": cases,
                            "seed": SEED, "utc_start": start, "utc_end": utc(),
                            "wall_seconds": perf_counter() - wall,
                            "process_seconds": process_time() - cpu})
    print({"controls": [(row["k"], row["status"]) for row in plants],
           "eyes": {key: [(row["k"], row["status"], row["reason"]) for row in rows]
                    for key, rows in cases.items()}})


if __name__ == "__main__":
    main()
