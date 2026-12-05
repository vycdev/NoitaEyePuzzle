"""Pack disjoint local impossibility witnesses for exact affine atlas copies."""

import json
import random
from collections import defaultdict
from itertools import combinations, product
from time import perf_counter

import numpy as np

from copy_certificate import (
    GLOBAL_STARTS, Components, contradictions, edge_coefficients, independent_elimination,
)
from relabel import copy_components
from trial import build_exposures, check_null, euler_packet, histogram_packet
from wheel import (
    HERE, MENU, NOTE, RESULTS, SIZES, cursor_schedule, eye_data, sha, source_data, utc, write_json,
)

SEED = 2026120541906


def edge_labels(packet, loci):
    return [(packet[p][i + 1], packet[q][j + 1]) for (p, i), (q, j) in loci]


def candidates(labels):
    bundle, neighbors = defaultdict(list), defaultdict(set)
    found = {(i,) for i in range(len(labels))}
    for edge, (x, y) in enumerate(labels):
        a, b = sorted((x, y))
        bundle[a, b].append(edge)
        if a != b:
            neighbors[a].add(b)
            neighbors[b].add(a)
    for indices in bundle.values():
        for size in (2, 3):
            found.update(combinations(indices, size))
    for x, adjacent in sorted(neighbors.items()):
        for y in adjacent:
            if x < y:
                for z in adjacent & neighbors[y]:
                    if y < z:
                        found.update(tuple(sorted(edge)) for edge in product(
                            bundle[x, y], bundle[y, z], bundle[x, z]
                        ))
    return [(
        indices, np.array(indices), Components([labels[t] for t in indices])
    ) for indices in sorted(found, key=lambda group: (len(group), group))]


def make_packing(witnesses, coeff, audit):
    n = coeff[0].shape[1]
    pool = [[] for _ in range(n)]
    tracking = [set() for _ in range(n)]
    for indices, selections, graph in witnesses:
        args = tuple(matrix[selections] for matrix in coeff)
        bad, _ = contradictions(graph, args, 83)
        for start in np.flatnonzero(bad):
            used = tracking[start]
            if any(edge in used for edge in indices):
                continue
            if audit:
                assert independent_elimination(graph, args[0][:, start], args[1][:, start], 83) > 0
            pool[start].append(indices)
            used.update(indices)
    for covered, used in zip(pool, tracking):
        assert len(used) == sum(map(len, covered))
    return pool


def check_direct_singletons(labels, coeff, packing):
    a, b = coeff[0][:, 0], coeff[1][:, 0]
    simple = {
        i for i, (x, y) in enumerate(labels)
        if (x != y and a[i] == 1 and b[i] == 0) or (x == y and a[i] == 1 and b[i] != 0)
    }
    assert {w[0] for w in packing if len(w) == 1} == simple


def exact_copy_positive(sources, schedules, loci):
    rng = random.Random(SEED)
    passed = 0
    for data in sources.values():
        clear = {}
        start = 6 * 1018
        for p, width in zip(next(iter(schedules.values())), SIZES):
            clear[p] = data[start:start + width]
            start += width
        copied = copy_components(clear, loci)
        for setting in MENU:
            schedule = schedules[setting.name]
            initials = [rng.randrange(12), rng.randrange(12)]
            hidden = rng.sample(range(83), 83)
            encoded = {}
            for p, row in copied.items():
                cipher = []
                for rank, v in zip(row, schedule[p]):
                    a, b = setting.coefficients(v.cursors[v.direction] + initials[v.direction])
                    cipher.append(hidden[(a * rank + b) % 83])
                encoded[p] = (66, *cipher)
            coeff = edge_coefficients(setting, loci, schedule, np.array([initials]), False)
            assert make_packing(candidates(edge_labels(encoded, loci)), coeff, audit=True) == [[]]
            passed += 1
    return passed


def describe(packing):
    triples = [sum(len(i) == 3 for i in selection) for selection in packing]
    single = [sum(len(i) == 1 for i in selection) for selection in packing]
    counts = [len(selection) for selection in packing]
    return dict(
        min_bound=min(counts), max_bound=max(counts), zero_start=counts[0],
        min_singleton=min(single), max_singleton=max(single), zero_singleton=single[0],
        counts=counts, singletons=single, triples=triples,
        zero_start_witnesses=packing[0],
        weakest_start=GLOBAL_STARTS[counts.index(min(counts))].tolist(),
        weakest_witnesses=packing[counts.index(min(counts))],
    )


def main():
    before, clock = utc(), perf_counter()
    note = NOTE.read_text().split("### Follow-up 6", 1)[1].split("## What was run", 1)[0].strip()
    freeze = dict(utc=before, protocol_sha256=sha(note.encode()), seed=SEED,
                  scripts={s.name: sha(s.read_bytes()) for s in (
                      HERE / "wheel.py", HERE / "trial.py", HERE / "relabel.py",
                      HERE / "copy_certificate.py", HERE / "copy_robustness.py",
                  )})
    sources, hashes = source_data()
    cvs, _, reference, canonical, _, atlas, eye_hash = eye_data()
    hashes.update(eye_hash)
    exposure_sets, _ = build_exposures(canonical, reference, atlas)
    loci = exposure_sets["atlas-unique"]
    schedules = {s.name: {p: tuple(cursor_schedule(panel[2:], s)) for p, panel in cvs.items()}
                 for s in MENU}
    positive = exact_copy_positive(sources, schedules, loci)
    labels = edge_labels(canonical, loci)
    graph = candidates(labels)
    result, coeff_zero = {}, {}
    for setting in MENU:
        name = setting.name
        coeff = edge_coefficients(setting, loci, schedules[name], GLOBAL_STARTS, False)
        all_starts = make_packing(graph, coeff, audit=True)
        check_direct_singletons(labels, coeff, all_starts[0])
        result[name] = describe(all_starts)
        coeff_zero[name] = tuple(part[:, :1] for part in coeff)
    nulls = {}
    primary = json.loads((RESULTS / "primary.json").read_text())
    for arm, generator in (("histogram", histogram_packet), ("euler", euler_packet)):
        nulls[arm] = {s.name: [] for s in MENU}
        for entry in primary["null_details"][arm]:
            wire, _ = generator(canonical, entry["seed"])
            assert check_null(canonical, wire, arm == "euler") == entry["changes"]
            assert sha(json.dumps(wire).encode()) == entry["sha256"]
            possible = candidates(edge_labels(wire, loci))
            for name, coeff in coeff_zero.items():
                report, = make_packing(possible, coeff, audit=False)
                nulls[arm][name].append(len(report))
    receipt = dict(
        freeze=freeze, seconds=perf_counter() - clock, end_utc=utc(), hashes=hashes,
        positive=positive, checked_witnesses=sum(sum(entry["counts"]) for entry in result.values()),
        topology={str(size): sum(len(indices) == size for indices, _, _ in graph) for size in (1, 2, 3)},
        locations=loci, timings=result, null=nulls,
    )
    print(write_json(RESULTS / "copy_robustness.json", receipt))
    print(receipt["topology"], receipt["checked_witnesses"], positive)
    for name, data in result.items():
        print(name, {k: v for k, v in data.items() if isinstance(v, int)})


if __name__ == "__main__":
    main()
