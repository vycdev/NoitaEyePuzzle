"""Regrade the completed maximal-cut controls from their saved permutations."""

import json
from collections import Counter
from time import perf_counter, process_time

from constructive import binary_certificate
from maximal import independently_verify
from overlap import atlas_graph, component_groups, slice_leg
from replay import pairwise_periods
from screen import OUT, load_atlas, write_report
from shared_bound import coordinate_menu, gap_edges, independent_constant


def pair_maximum(bodies, menu):
    overall = 0
    cache = {}
    for body, first, second in menu:
        windows = (first, second)
        sets = []
        for a, b in windows:
            if (body, a, b) not in cache:
                cache[body, a, b] = pairwise_periods(bodies[body][a:b])
            sets.append(cache[body, a, b])
        p = sets[0][0]
        if sets[1][0] != p or any(b - a > 2 * p for a, b in windows):
            continue
        arms = [(a, b - p, pairwise_periods(bodies[body][a:b - p])) for a, b in windows]
        if arms[0][1] <= arms[1][0] or all(b - a <= 1 or 1 in ps for a, b, ps in arms):
            continue
        start = arms[0][0]
        stop = max(b for _, b, _ in arms)
        shortest = next((h for h in range(1, stop - start)
                        if not independent_constant(start, stop - h, gap_edges(arms, h))),
                        stop - start)
        overall = max(overall, shortest + 1)
    return overall


def main():
    before = perf_counter()
    entries, original = load_atlas()
    data = json.loads((OUT / "maximal.json").read_text(encoding="utf-8"))
    connections, roles, copies = atlas_graph(entries)
    groups = [group for group in component_groups(connections, roles) if len(group) > 1]
    histograms = {pid: [Counter(slice_leg(original, leg)) for leg in pair] for pid, pair in copies.items()}
    menu = coordinate_menu(entries)
    totals = Counter()
    for packet in data["controls"]:
        if "orders" not in packet:
            assert packet["binary_obstructions"] is None and packet["paired_maximum"] is None
            totals["unresolved"] += 1
            continue
        moves = {}
        for group, order in zip(groups, packet["orders"]):
            assert list(range(len(group))) == sorted(order)
            for target, source in enumerate(order):
                moves.update(zip(group[target], group[source]))
        assert set(moves) == set(moves.values())
        bodies = {
            panel: [original[source][index] for source, index in
                    (moves.get((panel, i), (panel, i)) for i in range(len(original[panel])))]
            for panel in original
        }
        assert all(all(a != b for a, b in zip(body, body[1:])) for body in bodies.values())
        totals["cuts_verified"] += independently_verify(bodies, copies, histograms)

        deadlines = process_time() + 2
        scores = []
        for entry in entries:
            word = slice_leg(bodies, entry["legs"][0])
            spectra = pairwise_periods(word)
            scores.append(binary_certificate(len(word), spectra, deadlines)["status"])
        assert scores.count("UNSAT") == packet["binary_obstructions"]
        assert pair_maximum(bodies, menu) == packet["paired_maximum"]
        totals["complete_packets"] += 1
        totals["spectra_checked"] += len(scores)
    write_report("maximal_replay.json", {"counts": totals, "wall_seconds": perf_counter() - before})
    print(totals)


if __name__ == "__main__":
    main()
