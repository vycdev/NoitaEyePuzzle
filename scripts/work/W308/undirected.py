"""Recheck longer blocks after forgetting the direction of every run edge."""

import argparse
import sys
from collections import Counter, defaultdict, deque
from functools import lru_cache
from pathlib import Path
from time import perf_counter, process_time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from work.W250.oracle import FIXTURES
from work.W250.unordered import PairingSampler, brute_undirected, orient_mixed, unordered_edges
from work.W308.framing import WIDTHS, dump, evaluate, load_eye, timestamp
from work.W308.screen import TrailReplay, rng
from work.W308.support import Capped, graph_paths, pair_support, replay_paths, support_summary


MARKER = 124


def edge(a, b):
    return (a, b) if a < b else (b, a)


def ordered_walk(run, order):
    first, last = order[0], order[-1]
    original = unordered_edges(run)
    graph = original.copy()
    graph.subtract(unordered_edges(order))
    if any(n < 0 for n in graph.values()):
        return None
    graph.update((edge(first, MARKER), edge(last, MARKER)))
    contracted = orient_mixed(+graph, (first, MARKER, last), run[0], run[-1])
    if contracted is None:
        return None
    pos = contracted.index(MARKER)
    trail = (*contracted[:pos], *order[1:-1], *contracted[pos + 1:])
    assert trail[0] == run[0] and trail[-1] == run[-1] and unordered_edges(trail) == original
    assert trail[pos - 1:pos - 1 + len(order)] == order
    return trail


def undirected_walk(table, start, end):
    departures = defaultdict(list)
    for (a, b), multiplicity in table.items():
        if multiplicity:
            departures[a].append(b)
            departures[b].append(a)
    remaining = table.copy()
    stack, reverse = [start], []
    while stack:
        current = stack[-1]
        while departures[current] and not remaining[edge(current, departures[current][-1])]:
            departures[current].pop()
        if departures[current]:
            other = departures[current][-1]
            remaining[edge(current, other)] -= 1
            stack.append(other)
        else:
            reverse.append(stack.pop())
    explored = tuple(reversed(reverse))
    if explored[-1] != end or unordered_edges(explored) != +table:
        return None
    return explored


def at_position(run, order, offset, deadline, limit=1_000_000):
    """Reserve the order and find an exact-length prefix, followed by any Euler suffix."""
    flipped = offset > len(run) - len(order) - offset
    if flipped:
        run = run[::-1]
        order = order[::-1]
        offset = len(run) - len(order) - offset
    if process_time() > deadline:
        raise Capped("undirected CPU cap")
    remaining = unordered_edges(run)
    remaining.subtract(unordered_edges(order))
    if any(n < 0 for n in remaining.values()):
        return None, 0
    keys = sorted(+remaining)
    outgoing = defaultdict(list)
    for idx, (a, b) in enumerate(keys):
        outgoing[a].append((b, idx))
        outgoing[b].append((a, idx))
    stock = tuple(remaining[e] for e in keys)
    distances = {order[0]: 0}
    todo = deque([order[0]])
    while todo:
        v = todo.popleft()
        for u, _ in outgoing[v]:
            if u not in distances:
                distances[u] = 1 + distances[v]
                todo.append(u)

    visits = 0

    @lru_cache(maxsize=32_768)
    def search(current, left, stock):
        nonlocal visits
        visits += 1
        if visits % 256 == 0 and (visits > limit or process_time() > deadline):
            raise Capped(f"undirected exact-prefix cap after {visits} visits")
        if distances.get(current, left + 1) > left:
            return None
        if left == 0:
            suffix = undirected_walk(Counter(dict(zip(keys, stock))), order[-1], run[-1])
            return None if suffix is None else (*order, *suffix[1:])
        # A legal completion must connect the remaining edges when the forced
        # motif is represented by one edge. The exact length is checked below.
        if len(outgoing[current]) > 1:
            unseen = {i for i, n in enumerate(stock) if n}
            agenda = [current]
            macro_left = True
            while agenda:
                u = agenda.pop()
                if macro_left and u in (order[0], order[-1]):
                    macro_left = False
                    agenda.append(order[-1] if u == order[0] else order[0])
                for v, i in outgoing[u]:
                    if i in unseen:
                        unseen.remove(i)
                        agenda.append(v)
            if unseen or macro_left:
                return None
        for nxt, i in sorted(outgoing[current], key=lambda item: distances.get(item[0], left + 1)):
            if stock[i]:
                suffix = search(nxt, left - 1, stock[:i] + (stock[i] - 1,) + stock[i + 1:])
                if suffix is not None:
                    return (current, *suffix)
        return None

    try:
        found = search(run[0], offset, stock)
    finally:
        search.cache_clear()
    if found is not None:
        assert found[0] == run[0] and found[-1] == run[-1]
        assert found[offset:offset + len(order)] == order
        assert unordered_edges(found) == unordered_edges(run)
    return (found[::-1] if flipped and found is not None else found), visits


def possible_paths(run, width):
    graph = {(a, b) for edge in unordered_edges(run) for a, b in (edge, edge[::-1])}
    result = graph_paths(graph, width)
    assert result == replay_paths(graph, width)
    return result


def audit():
    stream = rng("undirected-tiny")
    fixtures = list(FIXTURES)
    while len(fixtures) < 48:
        run = [stream.randrange(5)]
        for _ in range(stream.randrange(4, 8)):
            run.append(stream.choice([v for v in range(5) if v != run[-1]]))
        fixtures.append(tuple(run))
    totals = Counter()
    for run in fixtures:
        exact = set(brute_undirected(run))
        totals["trails"] += len(exact)
        for width in WIDTHS:
            placements = {(pos, trail[pos:pos + width]) for trail in exact for pos in range(len(run) - width + 1)
                          if len(set(trail[pos:pos + width])) == width}
            for order in sorted(possible_paths(run, width)):
                assert (ordered_walk(run, order) is not None) == any(o == order for _, o in placements)
                totals["macro_checks"] += 1
                for i in range(len(run) - width + 1):
                    trail, _ = at_position(run, order, i, float("inf"))
                    assert bool(trail) == ((i, order) in placements)
                    assert trail in exact if trail else True
                    totals["position_checks"] += 1
                    totals["positive_positions"] += bool(trail)
    return {"types": len(fixtures), **totals}


def support(bodies, runs, slots, width, budget):
    started = process_time()
    deadline = started + budget
    table, macro, lower, upper = (defaultdict(lambda: defaultdict(set)) for _ in range(4))
    records = []
    for panel, (body, spans, selected) in enumerate(zip(bodies, runs, slots)):
        for lo, hi in spans:
            starts = [x for x in selected if lo <= x and x + width <= hi]
            if starts:
                paths = possible_paths(body[lo:hi], width)
                records.append((panel, lo, hi, starts, paths))
                for order in paths:
                    table[tuple(sorted(order))][panel].add(order)
    graph_pairs = pair_support(table)
    relevant = defaultdict(set)
    for (_, a, b), orders in graph_pairs.items():
        for x, y in orders:
            relevant[a].add(x)
            relevant[b].add(y)
    legs = []
    for panel, lo, hi, starts, paths in records:
        run = bodies[panel][lo:hi]
        for order in sorted(paths & relevant[panel]):
            key = tuple(sorted(order))
            free_witness = ordered_walk(run, order)
            if free_witness is None:
                continue
            macro[key][panel].add(order)
            tested = []
            for pos in starts:
                if free_witness[pos - lo:pos + width - lo] == order:
                    found, visits = free_witness, 0
                else:
                    try:
                        found, visits = at_position(run, order, pos - lo, deadline)
                    except Capped as exc:
                        upper[key][panel].add(order)
                        tested.append([pos, None, str(exc)])
                        continue
                tested.append([pos, bool(found), visits])
                if found is not None:
                    assert unordered_edges(found) == unordered_edges(run) and found[pos - lo:pos + width - lo] == order
                    lower[key][panel].add(order)
                    upper[key][panel].add(order)
            legs.append({"panel": panel, "run": [lo, hi], "order": order, "tested": tested})
    return {"width": width, "graph_only": support_summary(graph_pairs),
            "any_position": support_summary(pair_support(macro)),
            "exact_lower": support_summary(pair_support(lower)), "exact_upper": support_summary(pair_support(upper)),
            "legs": legs, "unresolved": sum(mark is None for leg in legs for _, mark, _ in leg["tested"]),
            "cpu_seconds": process_time() - started}


def sampled(bodies, masks, runs, starts, support):
    replay = TrailReplay(bodies, masks, runs)
    prepared = tuple(tuple((lo, hi, PairingSampler(body[lo:hi])) for lo, hi in spans)
                     for body, spans in zip(bodies, runs))
    source_tables = [unordered_edges(body) for body in bodies]
    observed, _, _, _ = evaluate(bodies, starts)
    possible = {row["width"]: {(tuple(key), a, b) for key, a, b, _ in row["exact_upper"]["witnesses"]}
                for row in support}
    stream = rng("eye-unordered")
    draws = Counter()
    types = set()
    proposals = maximum = identities = 0
    for _ in range(399):
        packet = []
        for body, spans in zip(bodies, prepared):
            new = list(body)
            for lo, hi, sampler in spans:
                run, n = sampler.draw(stream)
                assert run[0] == body[lo] and run[-1] == body[hi - 1]
                new[lo:hi] = run
                proposals += n
                maximum = max(maximum, n)
            packet.append(tuple(new))
        packet = tuple(packet)
        replay.verify_fixed(packet)
        assert all(unordered_edges(body) == table for body, table in zip(packet, source_tables))
        types.add(packet)
        identities += packet == bodies
        _, scores, matches, _ = evaluate(packet, starts)
        for width, witnesses in matches.items():
            assert witnesses.keys() <= possible[width]
        draws[tuple(scores[width] for width in WIDTHS)] += 1
    above = sum(n for pair, n in draws.items() if max(pair) >= observed)
    return {"observed": observed, "joint_scores": sorted(draws.items()), "tail": (1 + above) / 400,
            "upper_count": above, "unique_packets": len(types), "identities": identities,
            "proposals": proposals, "max_proposals": maximum}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("audit", "eye"))
    stage = parser.parse_args().stage
    opened, start = timestamp(), perf_counter()
    if stage == "audit":
        receipt = audit()
    else:
        bodies, _, masks, runs, _, starts = load_eye()
        results = []
        for width, slots in starts.items():
            row = support(bodies, runs, slots, width, 480)
            results.append(row)
            print(width, {label: row[label]["matching"] for label in
                          ("graph_only", "any_position", "exact_lower", "exact_upper")},
                  row["unresolved"], row["cpu_seconds"], flush=True)
        receipt = {"support": results, "draws": sampled(bodies, masks, runs, starts, results)}
    receipt.update(start_utc=opened, end_utc=timestamp(), elapsed_seconds=perf_counter() - start)
    dump(f"undirected_{stage}", receipt)
    print(stage, receipt["elapsed_seconds"])


if __name__ == "__main__":
    main()
