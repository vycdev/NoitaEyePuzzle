"""Measure the frozen stall's support counts under an explicit diagnostic clamp."""

from collections import Counter
from itertools import permutations
import json
import subprocess
import sys

from cd1917_intake import ROOT, awake, pin, read
from js1932_run import BUILD, WORK, deadline_for, oracle, record

SEEDS = (0, 1931001, 1931002, 1931003)
LEFT, RIGHT = 6, 17
STALL = 343
BINARY = WORK / "js1932_domains"
SOURCE = ROOT / "scripts/js1932_domains.cpp"


def load_trace(seed):
    path = WORK / f"trace_{seed}"
    stats = read(path / "stats.json")
    routes, failures = [], []
    for line in (path / "native.log").read_text().splitlines():
        fields = line.split()
        if not fields:
            continue
        if fields[0] == "route":
            index, original, body, end, start, target, reset_glyph = map(int, fields[1:8])
            actions, starts = map(json.loads, fields[8:])
            assert len(routes) == index
            routes.append(dict(index=index, original=original, message=body, glyph_index=end,
                               start=start, target=target, reset_glyph=reset_glyph,
                               actions=actions, corridor_start_slots=starts))
        elif fields[0] == "failure":
            index, relative_clock, stopped_slot, kind = map(int, fields[1:5])
            assert index == STALL
            arcs = [list(map(int, arc.split(":"))) for arc in fields[5:]]
            failures.append(dict(relative_clock=relative_clock, stopped_slot=stopped_slot,
                                 kind=kind, free_arcs=[arc for arc in arcs if arc[1] in (LEFT, RIGHT)]))
    assert stats["max_static_routes_matched"] == STALL and stats["static_routes"] == len(routes) == 461
    frequencies = Counter(json.dumps(failure, sort_keys=True) for failure in failures)
    summary = dict(seed=seed, stats=pin(path / "stats.json"), trace_log=pin(path / "native.log"),
                   solver_cpu_seconds=stats["solver_cpu_seconds"], observed_failure_samples=len(failures),
                   examples=[dict(json.loads(failure), occurrences=count)
                             for failure, count in frequencies.items()])
    return routes, summary


def retreat(moves, actions, slot):
    for x in reversed(actions):
        slot = (moves[x][slot] + 1) % len(moves[x])
    return slot


def compile_count(routes, config):
    packet, plant, _, _ = config
    n = packet["n"]
    moves = plant["T"]
    unary = {LEFT: {}, RIGHT: {}}
    mixed = []
    other_reset = {}
    for route in routes:
        actions = route["actions"]
        active = [x for x in actions if x in unary]
        p, start, glyph = (route[key] for key in ("target", "start", "reset_glyph"))
        planted_origin = retreat(moves, actions, p)
        if start >= 0:
            assert planted_origin == start
        if glyph >= 0:
            assert plant["q"][planted_origin] == glyph
        if not active:
            if glyph >= 0:
                other_reset[planted_origin] = glyph
            continue
        # This observed prefix has no read with a varying reset slot on
        # either row, hence the reset bindings have one fixed completion.
        assert start >= 0
        if len(active) == 1:
            x, = active
            at = actions.index(x)
            target = retreat(moves, actions[at + 1:], p)
            source, = [q for q in range(n) if retreat(moves, actions[:at], (q + 1) % n) == start]
            assert unary[x].setdefault(target, source) == source
            if glyph >= 0:
                other_reset[start] = glyph
        else:
            assert active == [LEFT, RIGHT]
            first, second = actions.index(LEFT), actions.index(RIGHT)
            target = retreat(moves, actions[second + 1:], p)
            source, = [q for q in range(n) if retreat(moves, actions[:first], (q + 1) % n) == start]
            after = tuple(retreat(moves, actions[first + 1:second], (q + 1) % n) for q in range(n))
            assert glyph < 0
            mixed.append((target, source, after))
    mixed = list(dict.fromkeys(mixed))
    return unary, mixed, (moves[LEFT], moves[RIGHT]), len(other_reset)


def inverted(problem):
    """Swap the rows and invert both permutations. Supports are unchanged."""
    unary, mixed, (plant_left, plant_right), reset_slots = problem

    def inverse(mapping):
        result = [None] * len(mapping)
        for p, q in enumerate(mapping):
            result[q] = p
        return result

    return ({LEFT: {q: p for p, q in unary[RIGHT].items()},
             RIGHT: {q: p for p, q in unary[LEFT].items()}},
            [(q, p, inverse(after)) for p, q, after in mixed],
            (inverse(plant_right), inverse(plant_left)), reset_slots)


def solve(label, problem, deadline):
    unary, mixed, plants, reset_slots = problem
    parts = [(len(unary[LEFT]), len(unary[RIGHT]), len(mixed)), *unary[LEFT].items(), *unary[RIGHT].items(),
             *((p, q, *after) for p, q, after in mixed), *plants]
    path = WORK / f"{label}.txt"
    path.write_text("".join(" ".join(map(str, row)) + "\n" for row in parts))
    with path.open() as source:
        result = subprocess.run([str(BINARY)], check=True, stdin=source, capture_output=True, text=True,
                                timeout=deadline-awake())
    return dict(json.loads(result.stdout), input=pin(path), unary_arcs={str(x): len(y) for x, y in unary.items()},
                mixed_routes=len(mixed), reset_bindings=reset_slots)


def brute_checks(problem, deadline):
    """Cross-check the compressed union against explicit pairs of full moves."""
    from random import Random

    unary, mixed, _, _ = problem
    rng = Random(1932)
    totals = Counter()
    trials = [set(rng.sample(range(83), 5)) for _ in range(6)]
    trials.extend(({4, 23, 26, 43, 49, 21}, {1, 24, 33, 52, 54}))
    for i, free in enumerate(trials):
        local = {r: {p: p for p in set(range(83)) - free} for r in (LEFT, RIGHT)}
        mutable = sorted(free)
        identity = list(range(83))
        maps = []
        for order in permutations(mutable):
            moved = tuple(p for p, q in zip(mutable, order, strict=True) if p != q)
            if len(moved) > 4:
                continue
            table = identity.copy()
            for p, q in zip(mutable, order, strict=True):
                table[p] = q
            maps.append((moved, table))
        selected = rng.sample(mixed, 2)
        pairs = {(a, b) for a, ta in maps for b, tb in maps
                 if all(ta[after[tb[p]]] == q for p, q, after in selected)}
        singles_l = {a for a, ta in maps if all(ta[after[p]] == q for p, q, after in selected)}
        singles_r = {b for b, tb in maps if all(after[tb[p]] == q for p, q, after in selected)}
        observed = solve(f"count_check_{i}", (local, selected, (identity, identity), 0), deadline)
        assert (observed["joint"], observed["single_left"], observed["single_right"]) == (
            len(pairs), len(singles_l), len(singles_r)), observed
        totals["checks"] += 1
        totals["brute_move_pairs"] += len(maps) ** 2
        totals["qualified_support_pairs"] += len(pairs)
        totals["cpu_seconds"] += observed["cpu_seconds"]
    return dict(totals)


def run():
    deadline = deadline_for(1)
    routes, trials = load_trace(0)
    summaries = [trials]
    for seed in SEEDS[1:]:
        same, summary = load_trace(seed)
        assert same == routes
        summaries.append(summary)
    config = oracle(())
    packet, plant, _, policy = config
    route = routes[STALL]
    actions = route["actions"]
    free = sorted({x for x in actions if x and policy[x][0] == -1})
    assert free == [LEFT, RIGHT]
    pos = route["target"]
    planted_trace = []
    for i in range(len(actions) - 1, -1, -1):
        x = actions[i]
        q = plant["T"][x][pos]
        if x in free:
            planted_trace.append(dict(row=x, glyph_index=route["glyph_index"] - len(actions) + i,
                                      destination=pos, source=q))
        pos = (q + 1) % 83
    assert pos == route["start"]
    body, end = (route[key] for key in ("message", "glyph_index"))
    first = end - len(actions)
    start_slot = retreat(plant["T"], plant["plaintext"][body][:end], route["target"])
    assert plant["q"][start_slot] == packet["ciphertext"][body][first] == packet["ciphertext"][body][end]
    route = dict(route, first_glyph_index=first, glyph=packet["ciphertext"][body][end], free_rows=free,
                 planted_free_arcs=planted_trace, planted_reset_slot=start_slot)
    subprocess.run([*BUILD, str(SOURCE), "-o", str(BINARY)], check=True, timeout=deadline-awake())
    before = compile_count(routes[:STALL], config)
    through = compile_count(routes[:STALL + 1], config)
    counts = {label: solve(label, problem, deadline) for label, problem in
              (("before_stall", before), ("through_stall", through))}
    for label, problem in (("before_stall", before), ("through_stall", through)):
        forward = counts[label]
        reverse = solve(label + "_inverted", inverted(problem), deadline)
        assert (forward["joint"], forward["single_left"], forward["single_right"]) == (
            reverse["joint"], reverse["single_right"], reverse["single_left"])
        forward["left_projection"] = reverse["right_projection"]
        forward["marginal_product"] = forward["left_projection"] * forward["right_projection"]
        forward["inverted_evidence"] = reverse
    checks = brute_checks(before, deadline)
    record("TRACE_AND_COUNTS", status="COMPLETE", route=route, instrumented_runs=summaries, counts=counts,
           count_checks=checks, count_source=pin(SOURCE), count_binary=pin(BINARY),
           trace_source=pin(WORK / "trace1932.cpp"), trace_binary=pin(WORK / "trace1932"),
           clamp="All other rows use the planted pull maps. The reset remains a permutation; its constraints in this prefix have fixed compatible bindings.",
           count_method="Enumerate each right support and every legal move on it; count the union of compatible left-support families without double counting. Singles hold the other row's full pull map planted.")


if __name__ == "__main__":
    run()
