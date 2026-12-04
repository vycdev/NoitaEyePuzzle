"""Check the finite lag cap using past reset sites and future reader hits."""

import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import resource
from time import process_time

from bounds import READER_SET, inverse, pair_heights, pair_tail
from physical import READERS
from run import OUT, freeze, payload, save


HEADER = "Follow-up 3 — Tighten the uniform bound by looking before and after a gap"


def partitions(total, cap):
    if total == 0:
        yield ()
    for first in range(1, min(total, cap) + 1):
        for tail in partitions(total - first, first):
            yield (first,) + tail


def chain_capacity(length):
    nodes = sum(min(2 * index - 1, 2 * (length - index + 1) + 3) for index in range(2, length + 1))
    return nodes + 3


def uniform_caps():
    chain_menu = [shape for size in range(10) for shape in partitions(size, size)]
    max_capacity = max(sum(map(chain_capacity, shape)) for shape in chain_menu)
    capacities = {1: 2 * (1 + 2 + 3) + 3, 2: 3 * (4 + 5 + 6) + 1 + 2 + 3 + 6, 3: max_capacity}
    upper_lags = {1: 6 + capacities[1], 2: 9 + capacities[2], 3: 12 + 9 + capacities[3]}
    assert upper_lags == {1: 21, 2: 66, 3: 80}
    return {"chains_by_length": {size: chain_capacity(size) for size in range(1, 10)},
            "chain_partitions": len(chain_menu), "largest_chain_capacity": max_capacity,
            "largest_capacity_partitions": [shape for shape in chain_menu if
                                            sum(map(chain_capacity, shape)) == max_capacity],
            "finite_lag_caps": upper_lags}


def advancement(pair, moves):
    active = pair & READER_SET
    assert len(active) <= 1
    if active:
        reader = next(iter(active))
        return moves[READERS.index(reader)]
    return None


def idle_origins(moves, exit_sequence, heights):
    past = defaultdict(set)
    for first, exit_site in zip(moves, exit_sequence):
        for reader in READERS:
            pair = frozenset((exit_site, reader))
            height = heights[pair]
            if height is None:
                continue
            idle = {first[old] for old in exit_sequence} - pair
            for _ in range(height):
                move = advancement(pair, moves)
                idle = {move[site] for site in idle}
                pair = frozenset(move[site] for site in pair)
                past[pair].update(idle)
            assert advancement(pair, moves) is None
    return past


def has_future_reader(pair, site, moves):
    while True:
        if site in READER_SET:
            return True
        move = advancement(pair, moves)
        if move is None:
            return False
        pair = frozenset(move[item] for item in pair)
        site = move[site]


def replay_switches(word, actions, root):
    marks = list(root)
    last_read = [-1] * 3
    deep = []
    switch_indices = []
    for time, letter in enumerate(map(int, word)):
        reader = READERS[letter]
        mark = marks.index(reader)
        if -1 not in last_read:
            oldest = min(range(3), key=last_read.__getitem__)
            pair = frozenset(site for m, site in enumerate(marks) if m != oldest)
            deep.append((time, pair, marks[oldest]))
            if mark == oldest:
                switch_indices.append(time)
        last_read[mark] = time
        marks = [actions[letter].index(site) for site in marks]
    return deep, switch_indices


def verify_bound(actions, root, longest_live):
    moves = tuple(inverse(row) for row in actions)
    exit_sequence = tuple(move[reader] for reader, move in zip(READERS, moves))
    e = len(set(exit_sequence))
    heights = pair_heights(moves, set(exit_sequence))
    finite = {pair: height for pair, height in heights.items() if height is not None}
    weights = {pair: e * sum(b in pair for b in exit_sequence) for pair in finite}
    algebraic_reset_cap = sum((weights[pair] - 1) * depth for pair, depth in finite.items()) + len(finite)
    valid_reset_cap = sum(len({move[old] for old in exit_sequence} - pair) * finite[pair]
                          for move, exit_site in zip(moves, exit_sequence) for r in READERS
                          if (pair := frozenset((r, exit_site))) in finite)
    assert algebraic_reset_cap == valid_reset_cap
    past = idle_origins(moves, exit_sequence, heights)
    assert sum(map(len, past.values())) <= algebraic_reset_cap
    middle = {(pair, site) for pair, sites in past.items() for site in sites if
              has_future_reader(pair, site, moves)}
    middle_supports = {pair | {site} for pair, site in middle}
    M = max(finite.values(), default=0)
    H = max(pair_tail(frozenset(pair), moves, heights) for pair in combinations(root, 2))
    states, switches = replay_switches(longest_live, actions, root)
    warm = states[0][0] if states else len(longest_live)
    tail = len(longest_live) - (switches[-1] + 1 if switches else warm)
    in_between = [(pair, site) for time, pair, site in states if switches and time <= switches[-1]]
    assert warm <= H + 1
    assert all(item in middle for item in in_between)
    assert len({pair | {site} for pair, site in in_between}) == len(in_between)
    assert tail <= M
    cap = min(H + 2 + algebraic_reset_cap, H + M + 2 + len(middle_supports))
    assert len(longest_live) + 1 <= cap
    return {"exit_count": e, "finite_canonical_pairs": len(finite), "longest_canonical_pair_tail": M,
            "initial_pair_live_edge_cap": H, "reset_count_bound": algebraic_reset_cap,
            "past_pair_site_candidates": sum(map(len, past.values())),
            "two_sided_triples": len(middle_supports), "checked_middle_live_sources": len(in_between),
            "checked_warm_live_sources": warm, "checked_tail_live_sources": tail,
            "finite_lag_cap": cap}


def run():
    uniform = uniform_caps()
    rows = {}
    for n in range(5, 9):
        path = OUT / f"N{n}.json"
        if not path.exists():
            continue
        data = payload(path)
        per_n = {}
        for root, witnesses in data["witnesses"].items():
            for lag, row in witnesses.items():
                if lag == "0":
                    continue
                bound = verify_bound(tuple(tuple(key) for key in row["actions"]), tuple(map(int, root)), row["longest_live"])
                assert int(lag) <= uniform["finite_lag_caps"][bound["exit_count"]]
                per_n[f"{root}:{lag}"] = bound
        assert max(map(int, data["labelled_counts"])) <= max(uniform["finite_lag_caps"].values())
        rows[n] = per_n
    return {"uniform": uniform, "witnesses": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run"))
    parser.add_argument("utc")
    args = parser.parse_args()
    protocol = freeze(HEADER, 45)
    files = [Path(__file__), Path(__file__).with_name("bounds.py")]
    protocol["followup_code"] = {path.name: sha256(path.read_bytes()).hexdigest() for path in files}
    if args.stage == "freeze":
        save("TWO_SIDED_FREEZE.json", {"utc": args.utc, "protocol": protocol})
        return
    assert payload(OUT / "TWO_SIDED_FREEZE.json")["protocol"] == protocol
    resource.setrlimit(resource.RLIMIT_CPU, (45, 45))
    start = process_time()
    save("TWO_SIDED.json", {"utc_start": args.utc, "results": run(), "cpu_seconds": process_time() - start})


if __name__ == "__main__":
    main()
