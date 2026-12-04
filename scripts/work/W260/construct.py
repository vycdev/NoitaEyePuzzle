"""Find larger finite witnesses by legal row insertion and local rewiring."""

import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from heapq import nsmallest
from itertools import combinations, product
from pathlib import Path
import resource
from time import process_time

from bounds import READER_MASK, inverse
from physical import READERS, certify, cycle_canonical, graph_from_decks
from run import OUT, freeze, payload, save
from two_sided import uniform_caps, verify_bound


HEADER = "Follow-up 4 — Try to extend the finite witnesses beyond the exact census"
WIDTH = 192
ROUNDS = 4


def actions_of(key):
    cycle, p0, p2 = key
    undo_tau = dict(zip(cycle, cycle[-1:] + cycle[:-1]))
    return p0, tuple(undo_tau.get(slot, slot) for slot in p0), p2


def key_of(cycle, actions):
    return tuple(cycle), inverse(actions[0]), inverse(actions[2])


def one_cycle(row):
    site = row[0]
    visited = 1
    while site:
        site = row[site]
        visited += 1
    return visited == len(row)


@lru_cache(maxsize=16384)
def slots(state):
    result = []
    while state:
        first = state & -state
        state ^= first
        result.append(first.bit_length() - 1)
    return tuple(result)


def rank_key(key, moves):
    bits = tuple(tuple(1 << slot for slot in row) for row in moves)
    heights = {}

    def longest(state):
        if not state & READER_MASK:
            return 1
        if state in heights:
            return heights[state]
        heights[state] = 0
        a, b, c = slots(state)
        lag = 1
        for reader, row in zip(READERS, bits):
            if state & (1 << reader):
                downstream = longest(row[a] | row[b] | row[c])
                if downstream == 0:
                    return 0
                lag = max(lag, 1 + downstream)
        heights[state] = lag
        return lag

    return longest(sum(1 << i for i in key[0]))


def insert(row, source):
    n = len(row)
    if n == source:
        return row + (n,)
    return row[:source] + (n,) + row[source + 1:] + (row[source],)


def insertions(key):
    cycle, p0, p2 = key
    n = len(p0)
    yield cycle, insert(p0, n), insert(p2, n)
    for first, last in product(range(n), repeat=2):
        yield cycle, insert(p0, first), insert(p2, last)


def swap_sources(row, a, b):
    return row[:a] + (row[b],) + row[a + 1:b] + (row[a],) + row[b + 1:]


def rewires(key):
    cycle, p0, p2 = key
    n = len(p0)
    for a, b in combinations(range(n), 2):
        yield cycle, swap_sources(p0, a, b), p2
        yield cycle, p0, swap_sources(p2, a, b)
    for index in range(len(cycle)):
        for site in range(n):
            if site not in cycle:
                yield cycle_canonical(cycle[:index] + (site,) + cycle[index + 1:]), p0, p2


class Stage:
    def __init__(self):
        self.seen = set()
        self.counts = Counter()

    def assess(self, keys):
        for key in keys:
            self.counts["proposed"] += 1
            if key in self.seen:
                self.counts["duplicate"] += 1
                continue
            self.seen.add(key)
            moves = actions_of(key)
            if any(READER_MASK & (1 << move[reader]) for reader, move in zip(READERS, moves)):
                self.counts["illegal"] += 1
                continue
            lag = rank_key(key, moves)
            if not lag:
                self.counts["cyclic"] += 1
                continue
            self.counts["finite"] += 1
            yield -lag, -sum(map(one_cycle, moves)), key


def verify(key, lag):
    actions = tuple(inverse(move) for move in actions_of(key))
    initial, graph = graph_from_decks(actions, cycle=key[0])
    record = certify(actions, lag, initial, graph)
    bound = verify_bound(actions, key[0], record["longest_live"])
    assert lag <= uniform_caps()["finite_lag_caps"][bound["exit_count"]]
    return {"cycle": key[0], "bound": bound, **record}


def known_keys(n):
    witnesses = payload(OUT / f"N{n}.json")["witnesses"]
    return [key_of(tuple(map(int, root)), row["actions"]) for root, values in witnesses.items()
            for lag, row in values.items() if lag != "0"]


def fixed_controls(parents):
    for key in parents:
        lag = rank_key(key, actions_of(key))
        parent_actions = tuple(inverse(move) for move in actions_of(key))
        initial, graph = graph_from_decks(parent_actions, cycle=key[0])
        child = next(insertions(key))
        new_actions = tuple(inverse(move) for move in actions_of(child))
        assert graph_from_decks(new_actions, cycle=child[0]) == (initial, graph)
        assert rank_key(child, actions_of(child)) == lag


def connected_extension(key, record):
    n = len(key[1])
    active = [0] * len(READERS)
    for state, edges in record["graph"].items():
        for c, target in enumerate(edges):
            if target:
                active[c] |= int(state)
    moves = actions_of(key)
    tied_sources = [site for site in range(n) if not (active[0] | active[1]) & (1 << site)]
    third_sources = [site for site in range(n) if not active[2] & (1 << site)]
    if tied_sources and any(one_cycle(move) for move in moves[:2]):
        source0, source2 = tied_sources[0], None
    elif third_sources and one_cycle(moves[2]):
        source0, source2 = None, third_sources[0]
    else:
        return {"tied_insertions_preserving_graph": tied_sources, "third_insertions_preserving_graph": third_sources,
                "single_cycle_actions": [c for c, move in enumerate(moves) if one_cycle(move)], "sizes_verified": []}
    verified = []
    while len(key[1]) < 48:
        cycle, p0, p2 = key
        size = len(p0)
        key = cycle, insert(p0, size if source0 is None else source0), insert(p2, size if source2 is None else source2)
        row = verify(key, record["lag"])
        assert row["graph"] == record["graph"] and any(map(one_cycle, actions_of(key)))
        verified.append(size + 1)
    return {"input_to_split_tied_rows": source0, "input_to_split_third_row": source2,
            "sizes_verified": verified, "final_key": key}


def search():
    known_n7 = known_keys(7)
    saturated = payload(OUT / "SATURATION.json")["results"]["normalized_keys"]
    parents = sorted(set(known_n7 + [key_of(row["cycle"], row["rows"]) for row in saturated]))
    results = {}
    for n in range(8, 15):
        stage = Stage()
        fixed_controls(parents)
        candidates = [child for key in parents for child in insertions(key)]
        if n == 8:
            candidates.extend(known_keys(8))
        beam = nsmallest(WIDTH, stage.assess(candidates))
        round_lags = [-beam[0][0]]
        for _ in range(ROUNDS):
            children = (child for _, _, key in beam for child in rewires(key))
            beam = nsmallest(WIDTH, [*beam, *stage.assess(children)])
            round_lags.append(-beam[0][0])
        neg_lag, connected_actions, key = beam[0]
        if n == 8:
            assert -neg_lag == max(map(int, payload(OUT / "N8.json")["labelled_counts"]))
        witness = verify(key, -neg_lag)
        results[n] = {"candidates": dict(stage.counts), "parents_checked_under_fixed_extension": len(parents),
                      "round_lags": round_lags, "single_cycle_actions": -connected_actions, "witness": witness}
        parents = [key for _, _, key in beam]
    return {"sizes": results, "connected_extension": connected_extension(key, witness)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run"))
    parser.add_argument("utc")
    args = parser.parse_args()
    protocol = freeze(HEADER, 420)
    files = [Path(__file__), Path(__file__).with_name("bounds.py"), Path(__file__).with_name("two_sided.py")]
    protocol["followup_code"] = {path.name: sha256(path.read_bytes()).hexdigest() for path in files}
    if args.stage == "freeze":
        save("CONSTRUCT_FREEZE.json", {"utc": args.utc, "protocol": protocol})
        return
    assert payload(OUT / "CONSTRUCT_FREEZE.json")["protocol"] == protocol
    resource.setrlimit(resource.RLIMIT_CPU, (420, 420))
    started = process_time()
    save("CONSTRUCT.json", {"utc_start": args.utc, "results": search(), "cpu_seconds": process_time() - started})


if __name__ == "__main__":
    main()
