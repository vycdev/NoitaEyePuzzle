"""Verify the full-size plus-gear inventory bound independently as a clique."""

import argparse
import random
import time
from itertools import combinations

from independent_origins import indices
from screen import read_protocol, RESULTS, WIDTH, dump, pin, utc

SEED = 20270203224
LIMIT = 90


def neighbors(width, distances):
    return [sum(1 << b for b in range(width) if b != a and min((a - b) % width, (b - a) % width) not in distances)
            for a in range(width)]


def color_order(candidates, graph):
    colors, order = [], []
    while candidates:
        ready = candidates
        color = len(colors) + 1
        bucket = 0
        while ready:
            bit = ready & -ready
            rank = bit.bit_length() - 1
            candidates ^= bit
            ready &= ~bit & ~graph[rank]
            bucket |= bit
            order.append((rank, color))
        colors.append(bucket)
    return order


def max_clique(graph, deadline):
    best = [0]
    visited = 0

    def expand(candidates, prefix):
        nonlocal best, visited
        visited += 1
        if visited % 256 == 0 and time.process_time() > deadline:
            raise TimeoutError("Clique audit exceeded its frozen process budget")
        # In reverse order, all remaining vertices lie in at most `color` classes.
        for rank, color in reversed(color_order(candidates, graph)):
            if len(prefix) + color <= len(best):
                return
            child = candidates & graph[rank]
            next_prefix = [*prefix, rank]
            if child:
                expand(child, next_prefix)
            elif len(next_prefix) > len(best):
                best = next_prefix
            candidates ^= 1 << rank

    expand(graph[0], [0])
    return best, visited


def direct_valid(palette, width, distances):
    for a, b in combinations(palette, 2):
        d = (b - a) % width
        if d in distances or width - d in distances:
            return False
    return True


def calibrate(deadline):
    rng = random.Random(SEED)
    count = 0
    for width in range(5, 14):
        for i in range(24):
            forbidden = {d for d in range(1, width // 2 + 1) if rng.getrandbits(1)}
            options = range(width)
            expected = max(k for k in range(1, width + 1)
                           if any(direct_valid(p, width, forbidden) for p in combinations(options, k)))
            actual, _ = max_clique(neighbors(width, forbidden), deadline)
            assert len(actual) == expected and direct_valid(actual, width, forbidden)
            count += 1
    return count


def run():
    started = utc()
    timer = time.perf_counter()
    protocol = read_protocol(b"### Follow-up 9 ")
    deadline = time.process_time() + LIMIT
    trials = calibrate(deadline)
    distances = set(range(10, 21))
    graph = neighbors(WIDTH, distances)
    assert all(v in indices(graph[u]) for v, neighbors_mask in enumerate(graph) for u in indices(neighbors_mask))
    try:
        result, calls = max_clique(graph, deadline)
    except TimeoutError:
        verdict = {"status": "UNKNOWN: cap"}
    else:
        assert direct_valid(result, WIDTH, distances)
        verdict = {"status": "complete", "maximum": len(result), "visited": calls, "witness": sorted(result)}
    receipt = {"started": started, "ended": utc(), "seconds": time.perf_counter() - timer,
               "protocol": pin(protocol), "tests": trials, "distances": sorted(distances), **verdict}
    print(dump(RESULTS / "clique_audit.json", receipt))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run",))
    parser.parse_args()
    run()
