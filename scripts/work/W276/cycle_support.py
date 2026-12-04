"""Count the full legal copy geometry for each frozen C source layout."""

import argparse
import json
import math
import time
from collections import Counter
from functools import lru_cache
from itertools import permutations

from copy_lags import LAGS, NAMESPACE
from histogram import erase_clock
from model import BOOK, BULK, LENGTHS, RESULTS, WIDTH, WINDOW_CAP, Capped
from model import chart_rows, draw_windows, schedules, source_runes
from panel import encode, non_double, seeded, sha256
from transfer_run import dump, read, save

STARTS = min(LENGTHS) - max(LAGS) - WIDTH + 1
ORDERS = math.factorial(len(LENGTHS)) * STARTS


def build_source(runes, index):
    shifts, _, _ = schedules(NAMESPACE, index, doses=(0, 4, 8))
    charts = {kind: chart_rows(rows) for kind, rows in shifts.items()}
    pool = range(17, 34) if index % 24 < 12 else range(34, 51)
    sources, windows = draw_windows(runes, NAMESPACE, index, charts, pool, "last_third")
    clean = {kind: [encode(source, chart) for source in sources] for kind, chart in charts.items()}
    try:
        erased = erase_clock({"clean": clean["dose0"], "index": index, "period": 17, "copies": []}, NAMESPACE)
    except RuntimeError as error:
        raise Capped(str(error)) from error
    clean["histogram"] = erased["clean"]
    return sources, windows, shifts, clean


def candidate_graph(clean, shifts, start, lag):
    target = start + lag
    graph = [0] * len(LENGTHS)
    for donor in range(len(LENGTHS)):
        blocks = {}
        for kind, packet in clean.items():
            block = packet[donor][start:start + WIDTH]
            if kind in shifts:
                row = shifts[kind]
                block = [(label + row[(target + i) % len(row)] - row[(start + i) % len(row)]) % 83
                         for i, label in enumerate(block)]
            if not non_double(block):
                break
            blocks[kind] = block
        if len(blocks) != len(clean):
            continue
        for receiver in range(len(LENGTHS)):
            if receiver == donor:
                continue
            right = target + WIDTH
            if all(packet[receiver][target - 1] != blocks[kind][0]
                   and (right == len(packet[receiver]) or packet[receiver][right] != blocks[kind][-1])
                   for kind, packet in clean.items()):
                graph[donor] |= 1 << receiver
    return graph


def cycle_count(graph, unused):
    vertices = ((1 << len(graph)) - 1) ^ (1 << unused)
    first = vertices & -vertices
    root = first.bit_length() - 1

    @lru_cache(maxsize=None)
    def paths(last, remaining):
        if not remaining:
            return int(bool(graph[last] & first))
        menu = graph[last] & remaining
        total = 0
        while menu:
            step = menu & -menu
            total += paths(step.bit_length() - 1, remaining ^ step)
            menu ^= step
        return total

    return paths(root, vertices ^ first)


def first_order(graph):
    for unused in range(len(graph)):
        remaining = tuple(i for i in range(len(graph)) if i != unused)
        first, *tail = remaining
        for rest in permutations(tail):
            order = (unused, first, *rest)
            if order_legal(graph, order):
                return order
    return None


def order_legal(graph, order):
    return all(graph[a] & (1 << b) for a, b in zip(order[1:], order[2:] + order[1:2]))


def graph_bank(clean, shifts):
    banks = {lag: [candidate_graph(clean, shifts, start, lag) for start in range(STARTS)] for lag in LAGS}
    common = [[a & b & c for a, b, c in zip(*graphs)] for graphs in zip(*(banks[lag] for lag in LAGS))]
    return common, banks


def replay_proposals(graphs, index):
    rng = seeded(NAMESPACE, index, "layout")
    for attempt in range(1, WINDOW_CAP + 1):
        order = rng.sample(range(len(LENGTHS)), len(LENGTHS))
        start = rng.randrange(STARTS)
        if order_legal(graphs[start], order):
            return attempt, order, start
    return None, None, None


def count_orders(graphs):
    return 8 * sum(cycle_count(graph, unused) for graph in graphs for unused in range(len(graph)))


def production():
    begun = time.perf_counter()
    c_path = RESULTS / "copy_lags_holdout.json"
    c = read(c_path)
    src_path = BULK / "copy_lags_hold.jsonl"
    assert c["bulk_sha256"] == sha256(src_path)
    with src_path.open(encoding="utf-8") as handle:
        completed = {case["index"]: case for case in map(json.loads, handle)}
    caps = {cap["index"]: cap["reason"] for cap in c["caps"]}
    assert set(completed).isdisjoint(caps) and (set(completed) | set(caps)) == set(range(256))
    runes = source_runes()
    tally = Counter()
    expected_caps = []
    orders = []
    row_path = RESULTS / "cycle_support_cases.jsonl"
    with row_path.open("x", encoding="utf-8") as receipts:
        for index in range(256):
            try:
                _, windows, shifts, clean = build_source(runes, index)
            except Capped as limit:
                assert index in caps and str(limit) == caps[index]
                tally["source_caps"] += 1
                dump(receipts, {"index": index, "source_cap": str(limit)})
                continue
            common, banks = graph_bank(clean, shifts)
            legal = count_orders(common)
            attempt, order, start = replay_proposals(common, index)
            assert 0 <= legal <= ORDERS
            if index in completed:
                observed = completed[index]
                assert (attempt, order, start) == (observed["layout_attempts"], observed["order"], observed["start"])
                assert [list(window) for window in windows] == observed["windows"]
                assert shifts == observed["shifts"]
                tally["completed"] += 1
            else:
                assert attempt is None and caps[index] == f"lag layout cap at {index}"
                tally["cap_positive" if legal else "cap_zero"] += 1
            row = {"index": index, "joint_orders": legal, "graphs": common, "proposal": [attempt, order, start]}
            if index in caps:
                row["single_lag_orders"] = {lag: count_orders(banks[lag]) for lag in LAGS}
                if legal:
                    for target_start, graph in enumerate(common):
                        witness = first_order(graph)
                        if witness is not None:
                            row["legal_witness"] = [target_start, witness]
                            break
                    assert "legal_witness" in row
            dump(receipts, row)
            orders.append(legal)
            expected_caps.append((1 - legal / ORDERS) ** WINDOW_CAP)
    save(RESULTS / "cycle_support.json", {
        "counts": tally, "orders_per_source": ORDERS, "mean_acceptance": sum(orders) / (len(orders) * ORDERS),
        "expected_layout_caps": math.fsum(expected_caps), "layout_cap": WINDOW_CAP,
        "cases_sha256": sha256(row_path), "source_sha256": sha256(BOOK), "source_cohort_sha256": sha256(c_path),
        "protocol_sha256": sha256(BULK / "cycle_support_protocol.md"),
        "seconds": time.perf_counter() - begun,
    })
    print(tally, flush=True)


def literal_graph(sources, clean, shifts, start, lag):
    target = start + lag
    graph = [0] * len(LENGTHS)
    for donor in range(len(LENGTHS)):
        for receiver in range(len(LENGTHS)):
            if donor == receiver:
                continue
            for kind, packet in clean.items():
                if kind in shifts:
                    base = sources[receiver]
                    letters = base[:target] + sources[donor][start:start + WIDTH] + base[target + WIDTH:]
                    phase = shifts[kind]
                    full = [(letter + phase[t % len(phase)]) % 83 for t, letter in enumerate(letters)]
                else:
                    full = packet[receiver][:target] + packet[donor][start:start + WIDTH] + packet[receiver][target + WIDTH:]
                if any(a == b for a, b in zip(full, full[1:])):
                    break
            else:
                graph[donor] |= 1 << receiver
    return graph


def enumerate_cycles(graph, unused):
    root, *available = [node for node in range(len(graph)) if node != unused]
    neighbors = [{j for j in range(len(graph)) if mask >> j & 1} for mask in graph]

    def walk(last, remaining):
        if not remaining:
            return int(root in neighbors[last])
        return sum(walk(node, remaining - {node}) for node in neighbors[last] & remaining)

    return walk(root, set(available))


def tiny():
    checked = 0
    for n in (3, 4):
        arcs = [(a, b) for a in range(n) for b in range(n) if a != b]
        for mask in range(1 << len(arcs)):
            graph = [0] * n
            for bit, (a, b) in enumerate(arcs):
                if mask >> bit & 1:
                    graph[a] |= 1 << b
            for unused in range(n):
                vertices = [i for i in range(n) if i != unused]
                literal = sum(order_legal(graph, (unused, vertices[0], *other))
                              for other in permutations(vertices[1:]))
                assert cycle_count(graph, unused) == enumerate_cycles(graph, unused) == literal
                checked += 1
    return checked


def audit():
    begun = time.perf_counter()
    summary = read(RESULTS / "cycle_support.json")
    path = RESULTS / "cycle_support_cases.jsonl"
    assert summary["cases_sha256"] == sha256(path)
    runes = source_runes()
    tallies = Counter()
    with path.open(encoding="utf-8") as handle:
        for row in map(json.loads, handle):
            index = row["index"]
            try:
                sources, _, shifts, clean = build_source(runes, index)
            except Capped as limit:
                assert row["source_cap"] == str(limit)
                tallies["source_caps"] += 1
                continue
            legal = 0
            optional = Counter()
            for start, graph in enumerate(row["graphs"]):
                three = {lag: literal_graph(sources, clean, shifts, start, lag) for lag in LAGS}
                literal = [a & b & c for a, b, c in zip(*(three[lag] for lag in LAGS))]
                assert literal == graph
                if "single_lag_orders" in row:
                    optional.update({str(lag): 8 * sum(enumerate_cycles(graph, x) for x in range(9))
                                     for lag, graph in three.items()})
                legal += 8 * sum(enumerate_cycles(literal, x) for x in range(9))
                tallies["verified_graphs"] += 3
            assert legal == row["joint_orders"]
            if "single_lag_orders" in row:
                assert optional == row["single_lag_orders"]
                if legal:
                    start, witness = row["legal_witness"]
                    assert sorted(witness) == list(range(9))
                    for lag in LAGS:
                        assert order_legal(literal_graph(sources, clean, shifts, start, lag), witness)
                    tallies["witnesses"] += 1
            assert list(replay_proposals(row["graphs"], index)) == row["proposal"]
            tallies["supports"] += 1
    tallies["tiny_cycle_counts"] = tiny()
    save(RESULTS / "cycle_support_audit.json", {"counts": tallies, "seconds": time.perf_counter() - begun})
    print(tallies, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("count", "audit"))
    {"count": production, "audit": audit}[parser.parse_args().stage]()
