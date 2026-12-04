"""Qualify three-mark loops that cannot inherit a surviving two-mark loop."""

import argparse
from collections import Counter, deque
from hashlib import sha256
from itertools import combinations, permutations
from pathlib import Path
import resource
from time import process_time

from physical import READERS, certify, disagreement, find_lasso, forward_ranks, graph_from_decks, place_cards, trace
from run import OUT, freeze, fixed_partner, key_order, payload, save


HEADER = "Follow-up 5 — Distinguish inherited pair loops from loops requiring all three marks"
READER_BITS = tuple(1 << reader for reader in READERS)
READER_MASK = sum(READER_BITS)


def routes_for(n):
    out = {}
    for row in permutations(range(n)):
        inverse_bits = tuple(1 << row.index(site) for site in range(n))
        by_mask = [0] * (1 << n)
        for state in range(1, len(by_mask)):
            first = state & -state
            by_mask[state] = by_mask[state ^ first] | inverse_bits[first.bit_length() - 1]
        out[row] = by_mask
    return out


def masks_for(n):
    out = {}
    for triple in combinations(range(n), 3):
        a, b, c = (1 << i for i in triple)
        out[a | b | c] = (a | b, a | c, b | c)
    return out


def classify(initial, routes, subsets):
    pair_status = {}

    def infinite_pair(state):
        if not state & READER_MASK:
            return False
        if state in pair_status:
            return pair_status[state]
        pair_status[state] = True
        survives = any(infinite_pair(route[state]) for bit, route in zip(READER_BITS, routes) if state & bit)
        pair_status[state] = survives
        return survives

    graph = {}
    todo = [initial]
    seen = {initial}
    for state in todo:
        for pair in subsets[state]:
            if infinite_pair(pair):
                return "inherited", state, pair
        edges = tuple(route[state] if state & bit else 0 for bit, route in zip(READER_BITS, routes))
        graph[state] = edges
        for target in edges:
            if target and target not in seen:
                seen.add(target)
                todo.append(target)
    lag, _, _, _ = forward_ranks(initial, graph)
    return "finite" if lag else "all_three", None, None


def paths_to(graph, root):
    paths = {root: ""}
    pending = deque([root])
    while pending:
        state = pending.popleft()
        for letter, target in enumerate(graph[state]):
            if target and target not in paths:
                paths[target] = paths[state] + str(letter)
                pending.append(target)
    return paths


def physical_pair(actions, start):
    left = tuple(range(len(actions[0])))
    two_sites = [i for i in left if start & (1 << i)]
    a, b = two_sites
    right = list(left)
    right[a], right[b] = right[b], right[a]
    decks = {start: (left, right)}
    pending = [start]
    graph = {}
    for state in pending:
        previous_left, previous_right = decks[state]
        edges = []
        for reader, row in zip(READERS, actions):
            target = 0
            if previous_left[reader] != previous_right[reader]:
                left = place_cards(previous_left, row)
                right = place_cards(previous_right, row)
                target = disagreement(left, right)
                if target not in decks:
                    decks[target] = (left, right)
                    pending.append(target)
            edges.append(target)
        graph[state] = tuple(edges)
    return graph


def probe_pair_word(actions, start, word):
    left = tuple(range(len(actions[0])))
    a, b = [site for site in left if start & (1 << site)]
    right = list(left)
    right[a], right[b] = b, a
    states = [start]
    pair_emits = []
    for letter in map(int, word):
        position = READERS[letter]
        pair_emits.append((left[position], right[position]))
        assert left[position] != right[position]
        left = place_cards(left, actions[letter])
        right = place_cards(right, actions[letter])
        states.append(disagreement(left, right))
    return states, pair_emits


def prove_loop(category, actions, cycle, hit, pair, subsets):
    initial, graph = graph_from_decks(actions, cycle=cycle)
    record = certify(actions, 0, initial, graph)
    record["cycle"] = cycle
    if category == "inherited":
        triple_stem = paths_to(graph, initial)[hit]
        pair_graph = physical_pair(actions, pair)
        lag, _, _, _ = forward_ranks(pair, pair_graph)
        assert lag == 0
        stem, loop = find_lasso(pair, pair_graph)
        states, emits = probe_pair_word(actions, pair, stem + 2 * loop)
        assert states[len(stem)] == states[len(stem + loop)] == states[-1]
        trial = trace(actions, triple_stem + stem + 2 * loop)
        assert all(left != right for left, right in trial["emissions"])
        record["inherited_loop"] = {"triple_stem": triple_stem, "pair_support": pair,
                                    "pair_stem": stem, "pair_loop": loop, "pair_emissions": emits,
                                    "pair_supports": states, "physical_triple": trial}
    else:
        pairs = {pair for state in graph for pair in subsets[state]}
        record["physical_pair_lags"] = {pair: forward_ranks(pair, physical_pair(actions, pair))[0] for pair in pairs}
        assert all(record["physical_pair_lags"].values())
        labels = list(cycle)
        for letter in map(int, record["stem"]):
            labels = [actions[letter].index(site) for site in labels]
        assigned = labels.copy()
        mark_uses = []
        for letter in map(int, record["loop"] * 6):
            mark_uses.append(labels.index(READERS[letter]))
            labels = [actions[letter].index(site) for site in labels]
        assert labels == assigned and set(mark_uses) == {0, 1, 2}
        record["recurring_mark_uses"] = mark_uses
    return record


def run(n):
    history = payload(OUT / f"N{n}.json")["representatives"]
    routes = routes_for(n)
    subsets = masks_for(n)
    checks = {}
    witness = {}
    overall = Counter()
    for label, saved in sorted(history.items()):
        cycle = tuple(map(int, label))
        initial = sum(1 << site for site in cycle)
        rows0, rows2 = key_order(n, cycle)
        counts = Counter()
        for row0 in rows0:
            row1 = fixed_partner(row0, cycle)
            first, second = routes[row0], routes[row1]
            for row2 in rows2:
                status, hit, pair = classify(initial, (first, second, routes[row2]), subsets)
                counts[status] += 1
                if status != "finite" and status not in witness:
                    witness[status] = prove_loop(status, (row0, row1, row2), cycle, hit, pair, subsets)
        assert counts["inherited"] + counts["all_three"] == saved["lag_counts"].get("0", 0)
        assert sum(counts.values()) == saved["key_count"]
        checks[label] = dict(counts)
        overall.update({status: count * saved["weight"] for status, count in counts.items()})
    return {"counts": checks, "labelled_counts": overall, "witnesses": witness}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "N5", "N6"))
    parser.add_argument("utc")
    args = parser.parse_args()
    protocol = freeze(HEADER, 120)
    protocol["followup_code_sha256"] = sha256(Path(__file__).read_bytes()).hexdigest()
    if args.stage == "freeze":
        save("LOOPS_FREEZE.json", {"utc": args.utc, "protocol": protocol})
        return
    assert payload(OUT / "LOOPS_FREEZE.json")["protocol"] == protocol
    n = int(args.stage[1:])
    cap = 15 if n == 5 else 105
    resource.setrlimit(resource.RLIMIT_CPU, (cap, cap))
    start = process_time()
    save(f"LOOPS_N{n}.json", {"utc_start": args.utc, "results": run(n), "cpu_seconds": process_time() - start})


if __name__ == "__main__":
    main()
