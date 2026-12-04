"""Replay positional support by weighted enumeration on compressed trail graphs."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from heapq import heappop, heappush
from itertools import chain
from math import factorial, prod
from pathlib import Path
from random import Random
from time import perf_counter, process_time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from work.W250.exact import labelled_count
from work.W250.oracle import FIXTURES, unlabelled_trails
from work.W250.screen import bigrams
from work.W308.framing import OUT, WIDTHS, direct_witnesses, dump, load_eye, timestamp
from work.W308.support import Capped, graph_paths, pair_support, support_summary


def graph_walk(run, order):
    """Reserve literal edges, splice a tagged macro edge, and check its expansion."""
    residual = bigrams(run)
    residual.subtract(bigrams(order))
    if any(n < 0 for n in residual.values()):
        return None
    outgoing = defaultdict(list)
    for (a, b), n in sorted(residual.items()):
        outgoing[a].extend([(b,)] * n)
    outgoing[order[0]].append(order[1:])
    stack, reverse = [(run[0], ())], []
    while stack:
        here, path = stack[-1]
        if outgoing[here]:
            next_path = outgoing[here].pop()
            stack.append((next_path[-1], next_path))
        else:
            reverse.append(path)
            stack.pop()
    trial = (run[0], *chain.from_iterable(reversed(reverse)))
    if len(trial) != len(run) or trial[-1] != run[-1] or bigrams(trial) != bigrams(run):
        return None
    assert any(trial[i:i + len(order)] == order for i in range(len(trial) - len(order) + 1))
    return trial


def corridors(edges, terminals):
    outgoing = defaultdict(list)
    incoming = Counter()
    for (a, b), n in sorted(edges.items()):
        outgoing[a].append((b, n))
        incoming[b] += n
    forced = {v: outgoing[v][0][0] for v in outgoing if v not in terminals and incoming[v] == 1
              and len(outgoing[v]) == 1 and outgoing[v][0][1] == 1}
    retired = 0
    compressed = []
    for a, choices in outgoing.items():
        if a in forced:
            continue
        for b, n in choices:
            path = [a, b]
            cursor = b
            while cursor in forced:
                cursor = forced[cursor]
                path.append(cursor)
            retired += n * (len(path) - 1)
            compressed.append((tuple(path), n))
    if retired != sum(edges.values()):
        # A closed corridor component disconnected from every retained vertex.
        return None
    return compressed


def single_side_positions(run, order, offsets, deadline, limit=1_000_000):
    """Count complete trails per offset without enumerating suffix strings."""
    if not offsets:
        return {}, 0
    if process_time() > deadline:
        raise Capped("compressed offset CPU cap")
    residual = bigrams(run)
    residual.subtract(bigrams(order))
    zero = dict.fromkeys(offsets, 0)
    if any(n < 0 for n in residual.values()) or graph_walk(run, order) is None:
        return zero, 0
    first, last = run[0], run[-1]
    motif_first, motif_last = order[0], order[-1]
    endpoints = {first, last, motif_first, motif_last}
    compressed = corridors(+residual, endpoints)
    assert compressed is not None
    index = {v: i for i, v in enumerate(sorted(endpoints | {v for path, _ in compressed
                                                           for v in (path[0], path[-1])}))}
    start, root = index[first], index[last]
    entry, leave = index[motif_first], index[motif_last]
    edges = [(index[path[0]], index[path[-1]], len(path) - 1, n) for path, n in compressed]
    bits_per_edge = max((n.bit_length() for _, _, _, n in edges), default=1)
    digit = (1 << bits_per_edge) - 1
    weight = [1 << (i * bits_per_edge) for i in range(len(edges))]
    outgoing, incoming, incident = defaultdict(list), defaultdict(list), defaultdict(list)
    for i, (a, b, span, _) in enumerate(edges):
        outgoing[a].append((i, b, span))
        incoming[b].append((a, span))
        incident[a].append((1 << i, b))
        incident[b].append((1 << i, a))
    macro = 1 << len(edges)
    incident[entry].append((macro, leave))
    incident[leave].append((macro, entry))
    distances = {}
    heap = [(0, entry)]
    while heap:
        distance, v = heappop(heap)
        if v not in distances:
            distances[v] = distance
            for u, span in incoming[v]:
                if u not in distances:
                    heappush(heap, (distance + span, u))

    def connected(current, available):
        unseen = available | macro
        pending = [current]
        while pending:
            v = pending.pop()
            for edge, u in incident[v]:
                if unseen & edge:
                    unseen ^= edge
                    pending.append(u)
        return not unseen

    answer = Counter(zero)
    max_pos = max(offsets)
    steps = [defaultdict(int) for _ in range(max_pos + 1)]
    initial = sum(n * weight[i] for i, (_, _, _, n) in enumerate(edges))
    active = (1 << len(edges)) - 1
    steps[0][start, initial, active] = 1
    states, pending_count = 0, 1
    for position in range(max_pos + 1):
        for (current, stock, available), prefix_count in steps[position].items():
            states += 1
            pending_count -= 1
            if states % 256 == 0 and (process_time() > deadline or states > limit or pending_count > limit):
                raise Capped(f"compressed offset cap after {states} states")
            if not connected(current, available):
                continue
            if current == entry and position in offsets:
                table = Counter()
                divisor = 1
                for i, (a, b, _, _) in enumerate(edges):
                    if available & (1 << i):
                        n = (stock >> (i * bits_per_edge)) & digit
                        table[a, b] += n
                        divisor *= factorial(n)
                total = labelled_count(table, leave, root)
                suffix_count, remainder = divmod(total, divisor)
                assert remainder == 0
                answer[position] += prefix_count * suffix_count
            for i, nxt, span in outgoing[current]:
                after = position + span
                flag = 1 << i
                if after + distances.get(nxt, max_pos + 1) > max_pos or not available & flag:
                    continue
                n = (stock >> (i * bits_per_edge)) & digit
                state = (nxt, stock - weight[i], available ^ flag if n == 1 else available)
                if state not in steps[after]:
                    pending_count += 1
                steps[after][state] += prefix_count
        steps[position].clear()
    return dict(answer), states


def position_counts(run, order, offsets, deadline):
    other_side = len(run) - len(order)
    left = {x for x in offsets if x <= other_side - x}
    right = {other_side - x for x in offsets - left}
    normal, a = single_side_positions(run, order, left, deadline)
    backwards, b = single_side_positions(run[::-1], order[::-1], right, deadline)
    normal.update({other_side - x: n for x, n in backwards.items()})
    return normal, a + b


def position_audit():
    stream = Random("W308|phase-tiny|00")
    fixtures = list(FIXTURES)
    while len(fixtures) < 120:
        source = [stream.randrange(5)]
        for _ in range(stream.randrange(4, 12)):
            source.append(stream.choice([v for v in range(5) if v != source[-1]]))
        fixtures.append(tuple(source))
    stats = Counter()
    for run in fixtures:
        all_trails = tuple(unlabelled_trails(run))
        stats["trails"] += len(all_trails)
        for width in WIDTHS:
            exact = Counter((pos, sample[pos:pos + width]) for sample in all_trails
                            for pos in range(len(sample) - width + 1)
                            if len(set(sample[pos:pos + width])) == width)
            for order in graph_paths(bigrams(run), width):
                counts, nodes = position_counts(run, order, set(range(len(run) - width + 1)), float("inf"))
                assert counts == {pos: exact[pos, order] for pos in range(len(run) - width + 1)}
                assert bool(graph_walk(run, order)) == bool(sum(counts.values()))
                stats["placements"] += len(counts)
                stats["positive"] += sum(bool(n) for n in counts.values())
                stats["compressed_states"] += nodes
    return {"types": len(fixtures), **stats}


def menus(bodies, masks, bounds, width):
    result = {}
    for phase in range(width):
        result[f"phase_{phase}"] = tuple(
            tuple(start for lo, hi in rows for start in range(lo + phase, hi - width + 1, width)
                  if start >= 0 and blocked.isdisjoint(range(start, start + width)))
            for blocked, rows in zip(masks, bounds)
        )
    result["within_row"] = tuple(
        tuple(sorted(set(chain.from_iterable(result[f"phase_{phase}"][panel] for phase in range(width)))))
        for panel in range(len(bodies))
    )
    result["across_seams"] = tuple(
        tuple(pos for pos in range(len(body) - width + 1) if blocked.isdisjoint(range(pos, pos + width)))
        for body, blocked in zip(bodies, masks)
    )
    for panel in range(len(bodies)):
        assert set(result["within_row"][panel]) <= set(result["across_seams"][panel])
    return result


def paired_path_support(bodies, runs, width):
    tables = defaultdict(lambda: defaultdict(set))
    for panel, (body, spans) in enumerate(zip(bodies, runs)):
        for lo, hi in spans:
            for order in graph_paths(bigrams(body[lo:hi]), width):
                tables[tuple(sorted(order))][panel].add(order)
    pairs = pair_support(tables)
    relevant = defaultdict(set)
    for (_, a, b), orders in pairs.items():
        for first, second in orders:
            relevant[a].add(first)
            relevant[b].add(second)
    return pairs, relevant


def width_report(bodies, masks, runs, bounds, width, budget, calculator=position_counts, cpu_clock=process_time):
    clock = cpu_clock()
    deadline = clock + budget
    starts = menus(bodies, masks, bounds, width)
    graph_pairs, relevant = paired_path_support(bodies, runs, width)
    generic_table = defaultdict(lambda: defaultdict(set))
    confirmed = {label: defaultdict(lambda: defaultdict(set)) for label in starts}
    unresolved = {label: defaultdict(lambda: defaultdict(set)) for label in starts}
    audit = []
    for panel, (body, spans) in enumerate(zip(bodies, runs)):
        for lo, hi in spans:
            run = body[lo:hi]
            for order in sorted(relevant[panel] & graph_paths(bigrams(run), width)):
                key = tuple(sorted(order))
                trail = graph_walk(run, order)
                if trail is None:
                    continue
                generic_table[key][panel].add(order)
                offsets = {pos - lo for pos in starts["across_seams"][panel] if lo <= pos and pos + width <= hi}
                try:
                    counts, visited = calculator(run, order, offsets, deadline)
                    positions = {lo + pos: n for pos, n in counts.items() if n}
                    assert positions
                except Capped as exc:
                    positions = {}
                    for label, slots in starts.items():
                        if any(lo <= pos and pos + width <= hi for pos in slots[panel]):
                            unresolved[label][key][panel].add(order)
                    audit.append({"panel": panel, "run": [lo, hi], "order": order, "cap": str(exc)})
                else:
                    audit.append({"panel": panel, "run": [lo, hi], "order": order,
                                  "positions": sorted(positions.items()), "states": visited})
                    for label, slots in starts.items():
                        if positions.keys() & set(slots[panel]):
                            confirmed[label][key][panel].add(order)
    by_menu = {}
    for label, slots in starts.items():
        literal, _ = direct_witnesses(bodies, slots, width)
        record = {"starts": sum(map(len, slots)), "literal": support_summary(literal),
                  "exact_lower": support_summary(pair_support(confirmed[label])),
                  "unresolved": bool(unresolved[label])}
        upper = defaultdict(lambda: defaultdict(set))
        for tables in (confirmed[label], unresolved[label]):
            for key, panels in tables.items():
                for panel, orders in panels.items():
                    upper[key][panel].update(orders)
        record["exact_upper"] = support_summary(pair_support(upper))
        assert literal.keys() <= pair_support(upper).keys()
        by_menu[label] = record
    return {"graph_only": support_summary(graph_pairs), "macro_feasible": support_summary(pair_support(generic_table)),
            "menus": by_menu, "position_counts": audit, "cpu_seconds": cpu_clock() - clock}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("audit", "eye"))
    parser.add_argument("--budget", default=480, type=float)
    args = parser.parse_args()
    opened, start = timestamp(), perf_counter()
    if args.stage == "audit":
        receipt = position_audit()
    else:
        bodies, _, masks, runs, bounds, fixed = load_eye()
        receipt = {"widths": {}}
        path = OUT / "support_eye.json"
        primary = json.loads(path.read_text(encoding="utf-8"))["widths"] if path.is_file() else {}
        for width in WIDTHS:
            assert fixed[width] == menus(bodies, masks, bounds, width)["phase_0"]
            data = width_report(bodies, masks, runs, bounds, width, args.budget)
            if str(width) in primary and not primary[str(width)]["unresolved"] and not data["menus"]["phase_0"]["unresolved"]:
                frozen = primary[str(width)]
                replay = data["menus"]["phase_0"]["exact_lower"]
                assert {(tuple(key), a, b) for key, a, b, _ in frozen["certified"]["witnesses"]} == {
                    (key, a, b) for key, a, b, _ in replay["witnesses"]}
                by_position = {(row["panel"], pos, tuple(row["order"])): n for row in data["position_counts"]
                               for pos, n in row.get("positions", ())}
                assert all(by_position[panel, pos, tuple(order)] == n
                           for panel, pos, order, n in frozen["certified_cross_positions"])
                data["primary_position_counts_agree"] = len(frozen["certified_cross_positions"])
            receipt["widths"][width] = data
            print(width, [(name, d["exact_lower"]["matching"], d["literal"]["matching"], d["unresolved"])
                          for name, d in data["menus"].items()], data["cpu_seconds"], flush=True)
    receipt.update(start_utc=opened, end_utc=timestamp(), elapsed_seconds=perf_counter() - start)
    dump(f"phase_{args.stage}", receipt)
    print(args.stage, receipt["elapsed_seconds"])


if __name__ == "__main__":
    main()
