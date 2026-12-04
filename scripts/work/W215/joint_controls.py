"""Check masked packet power for the two-disjoint-panel-pair decision."""

from __future__ import annotations

import itertools
import json
import random
from collections import defaultdict
from time import perf_counter

from joins import NAMES, Window, canonical_signature, collapse, disjoint_pairs
from joins import geometry, overlap, prepare, support, write_receipt
from replay import components, distances
from run_screen import ATTEMPT_CAP, CONTROL_REPS, Shuffler, checked_scan
from run_screen import matched_geometry, paired_plant

SEED = 2153604


def small_oracles():
    possible_edges = list(itertools.combinations(range(5), 2))
    for bits in range(1 << len(possible_edges)):
        graph = {edge for i, edge in enumerate(possible_edges) if bits & (1 << i)}
        events = [((Window(a, 0, 25), Window(b, 0, 25)),) for a, b in graph]
        oracle = any({(a, b), (c, d)} <= graph or {(a, c), (b, d)} <= graph
                     or {(a, d), (b, c)} <= graph
                     for a, b, c, d in itertools.combinations(range(5), 4))
        assert disjoint_pairs(events) == oracle

    def window_pair(a, b):
        return Window(0, a, 10), Window(1, b, 10)

    transitive = (window_pair(0, 0), window_pair(8, 8), window_pair(16, 16))
    touches = window_pair(26, 26)
    only_one_side_overlaps = window_pair(1, 40)
    all_pairs = [*transitive, touches, only_one_side_overlaps]
    expected = tuple(sorted([transitive, (touches,), (only_one_side_overlaps,)]))
    assert collapse(all_pairs) == components(all_pairs) == expected

    labels = [7, 8, 7, 9, 8, 10, 7, 11]
    _, spans, repeated = canonical_signature(labels)
    assert repeated == 2 and support(spans, (3, 5)) == ((3, 2),)
    edges = [(i - d, i) for i, d in enumerate(distances(labels)) if d]
    assert [(a, b) for a, b in edges if a < 5 <= b] == [(2, 6)]
    assert sum(labels[a] == labels[b] for a in range(5) for b in range(5, 8)) == 2
    return 1 << len(possible_edges)


def configurations(sites):
    groups = {2: defaultdict(list), 3: defaultdict(list)}
    for (_, n), layouts in matched_geometry(sites).items():
        if n in groups:
            for a, b, cut in layouts:
                groups[n][a.panel, b.panel].append((a, b, cut))
    kinds = defaultdict(list)
    for (p, left), (q, right) in itertools.product(groups[2].items(), groups[3].items()):
        common = set(p) & set(q)
        if not common:
            kinds["disjoint"].append((left, right, None, None))
        elif len(common) == 1:
            shared = next(iter(common))
            i, j = p.index(shared), q.index(shared)
            a = [layout[i] for layout in left]
            b = [layout[j] for layout in right]
            if (min(w.stop for w in a) <= max(w.start for w in b)
                    or min(w.stop for w in b) <= max(w.start for w in a)):
                kinds["shared"].append((left, right, i, j))
    return kinds


def draw_configuration(rng, configurations):
    left, right, i, j = rng.choice(configurations)
    for attempt in range(1, ATTEMPT_CAP + 1):
        a = rng.choice(left)
        b = rng.choice(right)
        if i is None or not overlap(a[i], b[j]):
            return (a, b), attempt
    raise RuntimeError("joint-geometry sampling reached its cap")


def main():
    started = perf_counter()
    graph_count = small_oracles()
    panels, _, _, hashes = prepare()
    sites = geometry(panels)
    choices = configurations(sites)
    shuffler = Shuffler(panels)
    alphabet = sorted({value for panel in panels for value in panel.framed[1:]})
    rng = random.Random(SEED)
    report = {}
    for kind in ("disjoint", "shared"):
        trials = []
        for _ in range(CONTROL_REPS):
            arrangements, placement_attempts = draw_configuration(rng, choices[kind])
            packet, background_attempts = shuffler.sample(rng)
            targets = []
            plant_attempts = []
            for (a, b, cut), repeated in zip(arrangements, (2, 3)):
                targets.append((a, b))
                (packet, _), _, attempts = paired_plant(
                    rng, packet, panels, (a, b), cut, repeated, alphabet,
                )
                plant_attempts.append(attempts)
            result = checked_scan(packet, panels, sites)
            trials.append({
                "targets": [[(NAMES[w.panel], w.start, w.width) for w in pair] for pair in targets],
                "cut_offsets": [layout[2] for layout in arrangements],
                "both_named_recovered": all(pair in result.qualified for pair in targets),
                "events": len(result.events), "two_disjoint_pairs": disjoint_pairs(result.events),
                "background_attempts": background_attempts, "placement_attempts": placement_attempts,
                "plant_attempts": plant_attempts,
            })
        report[kind] = {
            "feasible_pairs_of_panel_pairs": len(choices[kind]),
            "calls": sum(row["two_disjoint_pairs"] for row in trials),
            "both_targets": sum(row["both_named_recovered"] for row in trials),
            "trials": trials,
        }
    data = {"seed": SEED, "input_sha256": hashes, "graph_oracles": graph_count, "packets": report}
    write_receipt("joint_controls.json", data)
    print(json.dumps({arm: {k: v for k, v in body.items() if k != "trials"}
                      for arm, body in report.items()}, sort_keys=True))
    print(f"wall_seconds={perf_counter() - started:.4f}")


if __name__ == "__main__":
    main()
