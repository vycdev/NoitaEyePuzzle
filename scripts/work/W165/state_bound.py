"""Follow-up D. Certify lower bounds on state count by distinguishable suffixes."""

import hashlib
import itertools
import random
import time
from collections import defaultdict

from parity_replay import directed_jump, from_physical_rows
from wheel import LENGTHS, NAMES, RESULTS, TRAIN, charts, read_csv, unpack_ranks, write_json


HORIZONS = (1, 2, 3, 4, None)


def starts(traces, selection):
    return [(b, j) for b in selection for j in range(len(traces[b]))]


def trie_clique(traces, locations, horizon):
    def descend(items, depth):
        best = [items[0]]
        if horizon == depth or len(items) == 1:
            return best
        grouped = defaultdict(lambda: defaultdict(list))
        for b, j in items:
            if j + depth < len(traces[b]):
                symbol, sign = traces[b][j + depth]
                grouped[symbol][sign].append((b, j))
        for by_sign in grouped.values():
            candidate = []
            for block in by_sign.values():
                candidate.extend(descend(block, depth + 1))
            if len(candidate) > len(best):
                best = candidate
        return best

    return descend(locations, 0) if locations else []


def divergence(traces, first, second, horizon):
    a, j = first
    b, k = second
    cutoff = min(len(traces[a]) - j, len(traces[b]) - k)
    if horizon is not None:
        cutoff = min(cutoff, horizon)
    for lag in range(cutoff):
        d, sign = traces[a][j + lag]
        other_d, other_sign = traces[b][k + lag]
        if d != other_d:
            return None
        if sign != other_sign:
            return lag
    return None


def clique_size(adjacency):
    """Exact branching on unrestricted candidate sets, no suffix decomposition."""
    best = 0

    def search(candidates, size):
        nonlocal best
        best = max(best, size)
        while candidates and size + bin(candidates).count("1") > best:
            vertex_bit = candidates & -candidates
            vertex = vertex_bit.bit_length() - 1
            candidates ^= vertex_bit
            search(candidates & adjacency[vertex], size + 1)

    search((1 << len(adjacency)) - 1, 0)
    return best


def graph_clique(traces, locations, horizon):
    by_first = defaultdict(list)
    for b, j in locations:
        by_first[traces[b][j][0]].append((b, j))
    peak = 0
    for group in by_first.values():
        adjacency = [0] * len(group)
        for i, j in itertools.combinations(range(len(group)), 2):
            if divergence(traces, group[i], group[j], horizon) is not None:
                adjacency[i] |= 1 << j
                adjacency[j] |= 1 << i
        peak = max(peak, clique_size(adjacency))
    return peak


def jump(bodies, pos, chart):
    b, j = pos
    first, last = bodies[b][j:j + 2]
    if chart is None:
        return (min(first, last), max(first, last)), int(first > last)
    return directed_jump(chart, first, last)


def verify_witness(trace, locations, horizon, bodies=None, chart=None):
    tested = []
    for first, second in itertools.combinations(locations, 2):
        lag = divergence(trace, first, second, horizon)
        assert lag is not None
        if bodies is not None:
            a, j = first
            b, k = second
            for t in range(lag + 1):
                d, sign = jump(bodies, (a, j + t), chart)
                other_d, other_sign = jump(bodies, (b, k + t), chart)
                assert d == other_d and (sign != other_sign) == (t == lag)
        tested.append([first, second, lag])
    return tested


def assessment(traces, selection, horizon, bodies=None, chart=None):
    locations = starts(traces, selection)
    witness = trie_clique(traces, locations, horizon)
    assert graph_clique(traces, locations, horizon) == len(witness)
    pairs = verify_witness(traces, witness, horizon, bodies, chart)
    return {"bound": len(witness), "start_jumps": witness, "pairs": pairs, "positions": len(locations)}


def tiny():
    counts = {}
    for size in (3, 5):
        h = size // 2
        paths = tuple(itertools.product(itertools.product(range(1, h + 1), (0, 1)), repeat=2))
        frequencies = defaultdict(int)
        for traces in itertools.product(paths, repeat=2):
            locations = starts(traces, range(2))
            extreme = 0
            for length in range(len(locations) + 1):
                for part in itertools.combinations(locations, length):
                    if all(divergence(traces, a, b, None) is not None for a, b in itertools.combinations(part, 2)):
                        extreme = max(extreme, length)
            result = assessment(traces, range(2), None)
            assert result["bound"] == extreme
            frequencies[extreme] += 1
        counts[size] = dict(frequencies)
    return counts


def make_packet(chart, words, initial, emit, update):
    bodies = []
    for magnitudes, state in zip(words, initial):
        location = chart.index(66)
        cells = [66]
        for distance in magnitudes:
            sign = emit(state, distance)
            location = (location + (-distance if sign else distance)) % len(chart)
            cells.append(chart[location])
            state = update(state, distance)
        bodies.append(cells)
    return bodies


def known_state_packets():
    for case in range(16):
        n = 1 + case // 2
        name, chart = list(charts().items())[case % len(charts())]
        half = len(chart) // 2
        seed = int.from_bytes(hashlib.sha256(f"W165/states/{case}".encode()).digest(), "big")
        rng = random.Random(seed)
        signs = {(s, d): rng.randrange(2) for s in range(n) for d in range(1, half + 1)}
        due = {(s, d): rng.randrange(n) for s in range(n) for d in range(1, half + 1)}
        starts = [rng.randrange(n) for _ in NAMES]
        words = [tuple(rng.randint(1, half) for _ in range(length - 1)) for length in LENGTHS]
        packet = make_packet(chart, words, starts, lambda s, d: signs[s, d], lambda s, d: due[s, d])
        yield case, n, name, chart, seed, packet


def controls():
    output = []
    for case, n, name, chart, seed, packet in known_state_packets():
        traces = unpack_ranks(packet, chart)
        estimate = assessment(traces, range(len(packet)), None, packet, chart)
        assert estimate["bound"] <= n
        output.append({"case": case, "states": n, "bound": estimate["bound"], "seed": seed, "chart": name})

    tight = []
    chart = charts()["ascending"]
    for n in range(1, 9):
        starts = [body % n for body in range(len(NAMES))]
        words = [(1,) * (length - 1) for length in LENGTHS]
        packet = make_packet(chart, words, starts, lambda s, d: s & 1, lambda s, d: s >> 1)
        traces = unpack_ranks(packet, chart)
        location = [(b, 0) for b in range(n)]
        witness = trie_clique(traces, location, None)
        assert len(witness) == graph_clique(traces, location, None) == n
        verify_witness(traces, witness, None, packet, chart)
        tight.append({"states": n, "bound": len(witness), "initial_positions": witness})
    return {"random": output, "tight": tight}


def main():
    start = time.perf_counter()
    oracle = tiny()
    calibration = controls()
    bodies = from_physical_rows()
    assert bodies == read_csv()
    selections = {"all": range(len(NAMES)), "training": range(TRAIN), "holdout": range(TRAIN, len(NAMES))}
    selections.update({name: [i] for i, name in enumerate(NAMES)})
    output = {}
    for label, chart in {**charts(), "unordered_glyph_pairs": None}.items():
        if chart is None:
            trace = tuple(tuple(jump(bodies, (b, j), None) for j in range(len(cells) - 1))
                          for b, cells in enumerate(bodies))
        else:
            trace = unpack_ranks(bodies, chart)
        scopes = {}
        for name, selection in selections.items():
            scopes[name] = {
                "whole" if horizon is None else str(horizon):
                    assessment(trace, selection, horizon, bodies, chart)
                for horizon in HORIZONS
            }
        output[label] = scopes
    assert output["unordered_glyph_pairs"]["all"]["whole"]["bound"] == 2
    path = RESULTS / "state_bounds.json"
    receipt = {"tiny": oracle, "controls": calibration, "eye": output,
               "seconds": round(time.perf_counter() - start, 6)}
    write_json(path, receipt)
    print(f"State bounds checked in {receipt['seconds']} s")


if __name__ == "__main__":
    main()
