"""Prove and check anchored bounds and the normalized N7 saturation census."""

import argparse
from collections import Counter, deque
from hashlib import sha256
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path
import resource
from time import process_time

from physical import READERS, certify, cycle_canonical, graph_from_decks, outside_renamings, relabel
from run import OUT, freeze, orbit_menu, payload, save


HEADER = "Follow-up 2 — Prove all-size bounds using reader exits and the last use of each differing site"
READER_SET = frozenset(READERS)
READER_MASK = sum(1 << reader for reader in READERS)


def inverse(row):
    return tuple(row.index(site) for site in range(len(row)))


def pair_heights(moves, exits):
    canonical = {frozenset((reader, exit_site)) for reader, exit_site in product(READERS, exits)}
    heights = {}
    for first in canonical:
        state = first
        path = []
        while state in canonical and state not in heights and state not in path:
            path.append(state)
            active = next(iter(state & READER_SET))
            move = moves[READERS.index(active)]
            state = frozenset(move[site] for site in state)
        tail = heights.get(state) if state in canonical else 0
        for state in reversed(path):
            if tail is not None:
                tail += 1
            heights[state] = tail
    return heights


def pair_tail(pair, moves, heights):
    tails = [heights.get(frozenset(move[site] for site in pair), 0)
             for reader, move in zip(READERS, moves) if reader in pair]
    return None if any(tail is None for tail in tails) else max(tails, default=-1) + 1


def envelope(moves):
    exit_sequence = tuple(move[reader] for reader, move in zip(READERS, moves))
    exits = set(exit_sequence)
    heights = pair_heights(moves, exits)
    deep = set()
    count_bound = 0
    for move, exit_site in zip(moves, exit_sequence):
        for reader in READERS:
            start = frozenset((exit_site, reader))
            height = heights[start]
            if height is None:
                continue
            count_bound += len(exits) * height
            for origin in exits:
                idle = move[origin]
                if idle in start:
                    continue
                pair = start
                for _ in range(height):
                    active = next(iter(pair & READER_SET))
                    step = moves[READERS.index(active)]
                    idle = step[idle]
                    pair = frozenset(step[site] for site in pair)
                    triple = pair | {idle}
                    if triple & READER_SET and all(pair_tail(frozenset(subset), moves, heights) is not None
                                                    for subset in combinations(triple, 2)):
                        deep.add(triple)
                assert not pair & READER_SET
    e = len(exits)
    m = len(moves[0]) - len(READERS)
    anchored_count = 3 * e + 3 * (comb(m, 2) - comb(m - e, 2))
    assert len(deep) <= count_bound <= {1: 18, 2: 72, 3: 135}[e]
    return moves, exits, heights, deep, anchored_count, count_bound


def enumerate_marked(actions, initial, proof, finite):
    moves, exits, heights, deep, anchored_count, count_bound = proof
    root = tuple(sorted(initial))
    start = root, 0
    queued = {start}
    pending = [start]
    immortal_pair = None
    eligible_count = 0
    for sites, picked in pending:
        support = frozenset(sites)
        pairs = tuple(frozenset(pair) for pair in combinations(sites, 2))
        for pair in pairs:
            if pair_tail(pair, moves, heights) is None:
                immortal_pair = [sorted(support), sorted(pair)]
                assert not finite
        if finite and picked == 7 and support & READER_SET:
            assert support in deep
            eligible_count += 1
        for letter, reader in enumerate(READERS):
            if reader not in sites:
                continue
            moved = tuple(actions[letter].index(site) for site in sites)
            target = moved, picked | (1 << sites.index(reader))
            if target not in queued:
                queued.add(target)
                pending.append(target)
    initial_pair_tails = [pair_tail(frozenset(pair), moves, heights) for pair in combinations(root, 2)]
    universals = {1: 24, 2: 81, 3: 147}
    proof_bound = None
    if finite:
        proof_bound = min(anchored_count + 2, max(initial_pair_tails) + len(deep) + 2)
        assert proof_bound <= universals[len(exits)]
    return {"exits": sorted(exits), "counted_reset_paths": count_bound, "envelope_live_supports": len(deep),
            "marked_states": len(pending), "deep_live_marked_states": eligible_count,
            "reachable_immortal_pair": immortal_pair, "initial_pair_live_edge_caps": initial_pair_tails,
            "anchored_bound": anchored_count + 2, "finite_lag_upper": proof_bound}


def key_bounds():
    receipt = {}
    for n in range(5, 9):
        if not (OUT / f"N{n}.json").exists():
            continue
        data = payload(OUT / f"N{n}.json")
        rows = {}
        for root, witnesses in data["witnesses"].items():
            for key, row in witnesses.items():
                actions = tuple(tuple(action) for action in row["actions"])
                initial = tuple(map(int, root))
                lag = int(key)
                proof = envelope(tuple(inverse(action) for action in actions))
                result = enumerate_marked(actions, initial, proof, finite=bool(lag))
                if lag:
                    assert lag <= result["finite_lag_upper"]
                rows[f"{root}:{key}"] = result
        receipt[n] = rows
    return receipt


def complete(n, fixed):
    places = [i for i in range(n) if i not in fixed]
    values = sorted(set(range(n)) - set(fixed.values()))
    for sequence in permutations(values):
        row = dict(fixed)
        row.update(zip(places, sequence))
        yield tuple(row[i] for i in range(n))


def mask(sites):
    return sum(1 << site for site in sites)


def sources(n, exits):
    exit_mask = mask(exits)
    return [mask(group) for group in combinations(range(n), 3) if
            mask(group) & exit_mask and mask(group) & READER_MASK]


def row_routes(move, reader, states, indices):
    route = []
    for state in states:
        image = 0
        if state & (1 << reader):
            image = mask(move[site] for site in range(len(move)) if state & (1 << site))
        # -2 denotes an absent read and -1 a live edge to a terminal support.
        route.append(indices.get(image, -1 if image else -2))
    return tuple(route)


def hamilton(routes, count):
    indegrees = [0] * count
    edges = list(zip(*routes))
    for row in edges:
        for edge in row:
            if edge >= 0:
                indegrees[edge] += 1
    pending = deque(i for i, degree in enumerate(indegrees) if degree == 0)
    if list(pending) != [0]:
        return None
    greatest = []
    word = ""
    while pending:
        source = pending.popleft()
        greatest.append(source)
        for target in edges[source]:
            if target < 0:
                continue
            indegrees[target] -= 1
            if indegrees[target] == 0:
                pending.append(target)
        if len(pending) > 1:
            return None
        if pending:
            assert pending[0] in edges[source]
            word += str(edges[source].index(pending[0]))
    if len(greatest) != count or -1 not in edges[greatest[-1]]:
        return None
    return word + str(edges[greatest[-1]].index(-1))


def saturation():
    """Independent, exit-normalized census for all lag-29 keys at N=7."""
    n = 7
    exits = (1, 3, 5)
    canonical = sources(n, exits)
    assert len(canonical) == 27
    renamings = tuple(outside_renamings(n))
    rows2 = tuple(complete(n, {READERS[2]: exits[2]}))
    rows0 = tuple(complete(n, {READERS[0]: exits[0], READERS[1]: exits[1]}))
    outside = set(range(n)) - READER_SET
    normal = []
    labelled_counts = Counter()
    branch_counts = Counter()
    totals = Counter()
    orbits = orbit_menu(n)
    canonical_cycle = {member: cycle for cycle, members in orbits.items() for member in members}
    for a, b, c in combinations(sorted(READER_SET | {6}), 3):
        for cycle in ((a, b, c), (a, c, b)):
            inverted_tau = dict(zip(cycle, cycle[-1:] + cycle[:-1]))
            states = [mask(cycle)] + canonical
            indices = {value: index for index, value in enumerate(states)}
            eval_third = [(row, row_routes(row, READERS[2], states, indices),
                           comb(sum(row[site] in outside for site in outside), 2)) for row in rows2]
            for p0 in rows0:
                p1 = tuple(inverted_tau.get(value, value) for value in p0)
                first, second = (row_routes(p, reader, states, indices) for p, reader in
                                 zip((p0, p1), READERS[:2]))
                forced = sum(comb(sum(p[site] in outside for site in outside), 2) for p in (p0, p1))
                for p2, third, extra in eval_third:
                    totals["candidate_keys"] += 1
                    if forced + extra > 1:
                        continue
                    totals["at_most_one_forced_terminal"] += 1
                    word = hamilton((first, second, third), len(states))
                    if word is None:
                        continue
                    actions = tuple(inverse(p) for p in (p0, p1, p2))
                    normalized, physical = graph_from_decks(actions, cycle=cycle)
                    record = certify(actions, 29, normalized, physical)
                    assert all(record["graph"][state] != (0, 0, 0) for state in states)
                    assert record["longest_live"] == word
                    normal.append({"cycle": cycle, "rows": actions, "word": word, "rank": record["ranks"],
                                   "outside_to_reader_counts": [sum(p[site] in READER_SET for site in outside)
                                                                for p in (p0, p1, p2)]})
                    branch_counts[(len(set(cycle) & READER_SET), forced + extra)] += 1
                    for names in renamings:
                        renamed_cycle = cycle_canonical(tuple(names[site] for site in cycle))
                        renamed = tuple(relabel(row, names) for row in actions)
                        initial, graph = graph_from_decks(renamed, cycle=renamed_cycle)
                        proof = certify(renamed, 29, initial, graph)
                        assert proof["longest_live"] == word
                        labelled_counts[canonical_cycle[renamed_cycle]] += 1
    census = payload(OUT / "N7.json")["representatives"]
    for cycle, members in orbits.items():
        key = "".join(map(str, cycle))
        assert labelled_counts[cycle] == census[key]["lag_counts"].get("29", 0) * len(members)
    return {"totals": totals, "shape_counts": {str(key): amount for key, amount in branch_counts.items()},
            "normalized_keys": normal, "labelled_keys_physically_verified": sum(labelled_counts.values()),
            "labelled_counts_by_orbit": {"".join(map(str, cycle)): count for cycle, count in labelled_counts.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "saturation", "bounds"))
    parser.add_argument("utc")
    args = parser.parse_args()
    protocol = freeze(HEADER, 90)
    protocol["followup_code_sha256"] = sha256(Path(__file__).read_bytes()).hexdigest()
    if args.stage == "freeze":
        save("BOUNDS_FREEZE.json", {"utc": args.utc, "protocol": protocol})
        return
    assert payload(OUT / "BOUNDS_FREEZE.json")["protocol"] == protocol
    resource.setrlimit(resource.RLIMIT_CPU, (45, 45))
    started = process_time()
    result = saturation() if args.stage == "saturation" else key_bounds()
    save(f"{args.stage.upper()}.json", {"utc_start": args.utc, "results": result,
                                       "cpu_seconds": process_time() - started})


if __name__ == "__main__":
    main()
