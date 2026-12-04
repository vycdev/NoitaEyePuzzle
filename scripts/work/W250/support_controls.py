"""Use matched relabelling controls for exact disjoint-pair availability."""

import itertools
import sys
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from work.W056.replay import physical_bodies
from work.W250.exact import event_count, paths
from work.W250.screen import bigrams, dump, maximal_runs, rng, timestamp
from work.W250.support import matching_number


def feasible_orders(bodies, runs):
    support = []
    for body, spans in zip(bodies, runs):
        found = set()
        for low, high in spans:
            window = body[low:high]
            edges = bigrams(window)
            for order in paths(edges):
                if event_count(edges, order, window[0], window[-1]):
                    found.add(order)
        support.append(frozenset(found))
    return tuple(support)


def preferred_masks(support):
    menu = defaultdict(dict)
    inverse = []
    for panel, orders in enumerate(support):
        direct = defaultdict(set)
        for order in orders:
            key = tuple(sorted(order))
            menu[key].setdefault(panel, set()).add(order)
            direct[frozenset(order)].add(order)
        inverse.append(direct)
    cross = set()
    for key, panels in menu.items():
        for left, right in itertools.combinations(panels, 2):
            if any(a != b for a, b in itertools.product(panels[left], panels[right])):
                cross.add((key, left, right))
    replay = {
        (tuple(sorted(key)), left, right)
        for left, right in itertools.combinations(range(len(support)), 2)
        for key in inverse[left].keys() & inverse[right].keys()
        if len(inverse[left][key] | inverse[right][key]) > 1
    }
    assert cross == replay
    return cross


def map_orders(orders, charts):
    return tuple(frozenset(tuple(chart[v] for v in triple) for triple in panel)
                 for panel, chart in zip(orders, charts))


def permutation(stream, fixed):
    source = sorted(set(range(83)) - fixed)
    chart = dict(zip(source, stream.sample(source, len(source))))
    return tuple(chart.get(v, v) for v in range(83))


def exact_matching(pairs, n=9):
    return matching_number(set(pairs), list(range(n)))


def audit_matching():
    edges = list(itertools.combinations(range(4), 2))
    for mask in range(1 << len(edges)):
        pairs = [p for i, p in enumerate(edges) if mask & (1 << i)]
        brute = 0
        for width in range(1, len(pairs) + 1):
            if any(len(set(itertools.chain.from_iterable(combo))) == width * 2
                   for combo in itertools.combinations(pairs, width)):
                brute = width
        assert exact_matching(pairs, n=4) == brute


def assess(orders):
    keys = preferred_masks(orders)
    edges = sorted({(left, right) for _, left, right in keys})
    return {
        "potentially_realizable_keys": len(keys),
        "potentially_realizable_pairs": len(edges),
        "matching_number": exact_matching(edges),
        "pairs": edges,
    }


def main():
    started = timestamp()
    clock = perf_counter()
    audit_matching()
    bodies = physical_bodies()
    masks, runs = maximal_runs()
    original = feasible_orders(bodies, runs)
    observed = assess(original)
    reversal = tuple(reversed(range(83)))
    assert observed == assess(map_orders(original, [reversal] * 9))
    observed["possible_orders_by_panel"] = list(map(len, original))
    arms = {}
    for name in ("mask", "opening"):
        stratum = masks if name == "mask" else tuple(frozenset(range(24)) for _ in bodies)
        fixed = [{body[i] for i in blocked} for body, blocked in zip(bodies, stratum)]
        stream = rng("support-" + name)
        draws = []
        graph_identities = 0
        for index in range(399):
            charts = tuple(permutation(stream, labels) for labels in fixed)
            translated = map_orders(original, charts)
            if index < 2:
                renamed = tuple(tuple(chart[v] for v in body) for chart, body in zip(charts, bodies))
                assert feasible_orders(renamed, runs) == translated
            draws.append(assess(translated))
            graph_identities += translated == original
        arms[name] = {
            "fixed_label_counts": list(map(len, fixed)),
            "graph_identities": graph_identities,
            "matching_histogram": sorted(Counter(row["matching_number"] for row in draws).items()),
            "at_least_two_disjoint": sum(row["matching_number"] >= 2 for row in draws),
            "at_most_observed": sum(row["matching_number"] <= observed["matching_number"] for row in draws),
            "draws": draws,
        }
    result = {
        "started_utc": started, "finished_utc": timestamp(), "elapsed_seconds": perf_counter() - clock,
        "small_matching_graphs_verified": 64, "observed": observed, "controls": arms,
    }
    dump("support_controls.json", result)
    print({"observed": observed, "matching_histograms": {name: row["matching_histogram"]
                                                       for name, row in arms.items()},
           "elapsed_seconds": result["elapsed_seconds"]})


if __name__ == "__main__":
    main()
