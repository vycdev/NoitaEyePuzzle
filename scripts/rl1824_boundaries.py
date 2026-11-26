"""Measure Noita copy boundaries and opening forks in glyph-stream coordinates."""

import argparse
import ctypes
import itertools
import json
import math
import random
import resource
import subprocess
import time
from collections import Counter, defaultdict
from fractions import Fraction

from rl1824_layout import GENERATED, NAMES, RESULTS, ROOT, clock, dump, read, rebuild, sha


FROZEN_DETECTOR = "scripts/m61_core751.cpp"
S3 = "results/coreskel3_1225_20261109/SKELETON1225.json"
REPLAY1246 = "results/extraties_1246_20261110/OVERLAP_REPLAY1246.json"
CONTRACT1267 = "results/editcells_1267_20261110/REPAIRED_CONTRACT.json"
OPENINGS = "results/postdiv_1272_20261110/EYE.json"
RECEIPTS = (S3, REPLAY1246, CONTRACT1267, OPENINGS)
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
DRAWS = 10_000
RADII = (0, 1)
SEEDS = {"copy": 182401, "overlap": 182402, "fork": 182403}
FORK_PHASES = 26
PLAN = RESULTS / "FREEZE.json"


def freeze():
    clock("stage1_freeze_before")
    assert not PLAN.exists()
    layout_path = RESULTS / "LAYOUT.json"
    inputs = (*RECEIPTS, FROZEN_DETECTOR, layout_path, __file__,
              "scripts/rl1824_layout.py")
    dump("FREEZE.json", dict(
        inputs={str((ROOT / path).relative_to(ROOT)): sha(path) for path in inputs},
        geometry="Internal row-pair seams only. A within-pair row edge intersects "
                 "every glyph formed by that pair. Neither message end is a seam.",
        trim="Zero. Use the original 18 S3 windows; exclude repaired fragments "
             "and additional U windows. Count all four half-open boundaries per window.",
        statistics="Count hits with nearest seam distance <=0 and <=1, separately "
                   "for copy sides (with multiplicity) and distinct opening tree nodes.",
        opening_forks="A node is a shared literal prefix that splits on the next "
                      "glyph. Count it once when all participant messages are within "
                      "the radius. They share the regular first two pair seams here.",
        copy_null="Independently place each side uniformly over all legal starts in "
                  "its message, same length. Retain each message's opening tree at its "
                  "original positions and the historical detector's start cutoff "
                  "(longest opening with any earlier-indexed message, zero for E1). "
                  "Windows may touch a cutoff or message end, as in the detector.",
        overlap_sensitivity="Within each message, rigidly shift each component of "
                            "overlapping or touching sides. Each component has uniform "
                            "legal positions under the same cutoff and body length.",
        fork_null="Translate the whole opening tree by one common uniform phase "
                  "from 0 to 25 glyphs. Keeps all group memberships, branch lengths "
                  "and simultaneous forks, and varies only its phase against the 26-glyph "
                  "regular row pairs. In the copy null the forks are held fixed.",
        inference="10,000 independently drawn placements per null. Central 95% "
                  "equal-tail discrete null intervals. Upper tail includes ties. "
                  "Report exact placement p by convolution or phase enumeration, and "
                  "the finite simulation tail with a plus-one correction.",
        threshold="Raw exact p <= 0.01 marks a candidate; report the four-primary "
                  "Bonferroni adjustment too. Open Stage 2 if any of those four "
                  "raw p values is <= 0.05, or Stage 0 records a geometry oddity.",
        practice="Two fixed-seed nine-body synthetic fixtures, two planted windows each. "
                 "The unchanged Core751 detector must extract exactly the known windows. "
                 "Check start/end glyph cuts against constants.",
        draws=DRAWS, seeds=SEEDS, fork_phases=FORK_PHASES, radii=RADII,
    ))
    clock("stage1_freeze_checkpoint", freeze_sha256=sha(PLAN))


class Hit(ctypes.Structure):
    _fields_ = [(name, ctypes.c_int) for name in
                ("i", "j", "s", "t", "u", "v", "d", "n", "rich", "literal")]
    _fields_.append(("mapping", ctypes.c_int * 83))


def practice_detector():
    library = GENERATED / "rl1824_core751.dylib"
    subprocess.run(["clang++", "-O3", "-std=c++17", "-dynamiclib",
                    str(ROOT / FROZEN_DETECTOR), "-o", str(library)], check=True)
    discover = ctypes.CDLL(str(library)).discover
    discover.argtypes = (ctypes.POINTER(ctypes.c_int), ctypes.POINTER(Hit), ctypes.c_int)
    discover.restype = ctypes.c_int
    return discover


def detect(discover, bodies):
    assert tuple(map(len, bodies)) == LENGTHS
    flat = list(itertools.chain.from_iterable(bodies))
    assert all(0 <= x < 83 for x in flat)
    data = (ctypes.c_int * len(flat))(*flat)
    hits = (Hit * 4096)()
    count = discover(data, hits, len(hits))
    assert 0 <= count <= len(hits)
    return sorted((hit.i, hit.s, hit.j, hit.u, hit.n) for hit in hits[:count])


def practice():
    discover = practice_detector()
    plants = (
        (182411, [(0, 25, 1, 50, 28), (6, 58, 7, 55, 25)],
         [[(0, 25), (0, 53), (1, 50), (1, 78)],
          [(6, 58), (6, 83), (7, 55), (7, 80)]]),
        (182412, [(2, 39, 8, 45, 32), (3, 50, 5, 71, 27)],
         [[(2, 39), (2, 71), (8, 45), (8, 77)],
          [(3, 50), (3, 77), (5, 71), (5, 98)]]),
    )
    rows = []
    for seed, planted, expected in plants:
        rng = random.Random(seed)
        bodies = [[rng.randrange(83) for _ in range(n)] for n in LENGTHS]
        for i, s, j, t, n in planted:
            labels = rng.sample(range(83), 20)
            pattern = labels + rng.sample(labels, n - len(labels))
            rng.shuffle(pattern)
            relabel = rng.sample(range(83), 83)
            bodies[i][s:s + n] = pattern
            bodies[j][t:t + n] = [relabel[x] for x in pattern]
            # Force the maximal map to stop at both planted edges.
            outside = next(x for x in range(83) if x not in {relabel[a] for a in labels})
            bodies[i][s - 1] = pattern[0]
            bodies[i][s + n] = pattern[-1]
            bodies[j][t - 1] = bodies[j][t + n] = outside
        windows = detect(discover, bodies)
        measured = [window_boundaries(window) for window in windows]
        assert windows == planted and measured == expected, (seed, windows, measured)
        rows.append(dict(seed=seed, windows=windows, boundaries=measured, passed=True))
    dump("PRACTICE.json", dict(packets=rows, detected_windows=4, boundary_checks=16))


def window_boundaries(window):
    i, s, j, t, n = window
    return [(i, s), (i, s + n), (j, t), (j, t + n)]


def pattern(values):
    labels = {}
    return [labels.setdefault(value, len(labels)) for value in values]


def prior_windows(bodies):
    original = read(S3)["windows"]
    repaired = read(CONTRACT1267)["selections"]["S3"]["original_windows"]
    assert [w["clause"] for w in original] == list(range(18))
    assert [w["id"] for w in repaired] == list(range(18))
    windows = [(w["i"], w["start"], w["j"], w["other_start"], w["length"])
               for w in original]
    assert windows == [(w["i"], w["s"], w["j"], w["t"], w["n"]) for w in repaired]
    assert [tuple(w) for w in read(REPLAY1246)["original_windows"]] == [windows[k] for k in (8, 9)]
    for i, s, j, t, n in windows:
        assert 0 <= s < s + n <= len(bodies[i])
        assert 0 <= t < t + n <= len(bodies[j])
        assert pattern(bodies[i][s:s + n]) == pattern(bodies[j][t:t + n])
    return windows


def opening_tree(bodies):
    prefixes = defaultdict(list)
    pairs = []
    cutoffs = [0] * len(bodies)
    for i, j in itertools.combinations(range(len(bodies)), 2):
        depth = next((k for k, (a, b) in enumerate(zip(bodies[i], bodies[j])) if a != b),
                     min(len(bodies[i]), len(bodies[j])))
        pairs.append((i, j, depth))
        cutoffs[j] = max(cutoffs[j], depth)
        if depth:
            prefixes[tuple(bodies[i][:depth])].extend((i, j))
    prior = read(OPENINGS)["pairs"]
    assert pairs == [(row["i"], row["j"], row["L"]) for row in prior]
    forks = sorted((len(prefix), sorted(set(members))) for prefix, members in prefixes.items())
    assert [depth for depth, _ in forks] == [2, 5, 9, 20, 24]
    return forks, cutoffs


def exact_convolution(options):
    pmf = Counter({0: 1})
    for choices in options:
        updated = Counter()
        frequencies = Counter(choices)
        for a, na in pmf.items():
            for b, nb in frequencies.items():
                updated[a + b] += na * nb
        pmf = updated
    return pmf


def interval(counts):
    total = sum(counts.values())
    endpoints = []
    for q in (Fraction(1, 40), Fraction(39, 40)):
        cumulative = 0
        for count, ways in sorted(counts.items()):
            cumulative += ways
            if cumulative >= total * q:
                endpoints.append(count)
                break
    return endpoints


def score_null(observed, options, seed):
    assert len(observed) == len(RADII)
    units = list(zip(*options))
    assert all(len(a) == len(b) for a, b in units)
    rng = random.Random(seed)
    mc = [Counter() for _ in RADII]
    for _ in range(DRAWS):
        totals = [0, 0]
        for a, b in units:
            index = rng.randrange(len(a))
            totals[0] += a[index]
            totals[1] += b[index]
        for dst, value in zip(mc, totals):
            dst[value] += 1
    report = {}
    for radius, eye, choices, sampled in zip(RADII, observed, options, mc):
        exact = exact_convolution(choices)
        size = sum(exact.values())
        assert size == math.prod(map(len, choices))
        tail = Fraction(sum(n for x, n in exact.items() if x >= eye), size)
        exceed = sum(n for x, n in sampled.items() if x >= eye)
        report[radius] = dict(observed=eye, exact_mean=float(Fraction(
            sum(x * n for x, n in exact.items()), size)), exact_interval=interval(exact),
            exact_p=float(tail), exact_p_fraction=str(tail), mc_interval=interval(sampled),
            mc_exceedances=exceed, mc_p=(exceed + 1) / (DRAWS + 1),
            mc_p_ratio=f"{exceed + 1}/{DRAWS + 1}", mc_histogram=dict(sorted(sampled.items())),
            placements=size)
    return report


def distances(layouts):
    return [[min(abs(seam - x) for seam in layouts[name]["body_seams"])
             for x in range(n + 1)] for name, n in zip(NAMES, LENGTHS)]


def copy_null(sides, cutoffs, distance, overlap=False):
    groups = []
    if overlap:
        for i, sides_i in enumerate(sides):
            components = []
            for start, end in sorted(sides_i):
                if not components or start > max(b for _, b in components[-1]):
                    components.append([])
                components[-1].append((start, end))
            groups.extend((i, spans) for spans in components)
    else:
        groups = [(i, [side]) for i, sides_i in enumerate(sides) for side in sides_i]
    options = [[] for _ in RADII]
    for i, spans in groups:
        min_shift = cutoffs[i] - min(a for a, _ in spans)
        max_shift = LENGTHS[i] - max(b for _, b in spans)
        assert min_shift <= 0 <= max_shift
        ends = list(itertools.chain.from_iterable(spans))
        for radius, choices in zip(RADII, options):
            choices.append([sum(distance[i][x + d] <= radius for x in ends)
                            for d in range(min_shift, max_shift + 1)])
    return options, len(groups)


def children_cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return children.ru_utime + children.ru_stime


def stage1():
    cpu = time.process_time() + children_cpu()
    clock("stage1_before")
    assert not (RESULTS / "STAGE1.json").exists()
    for path, digest in read(PLAN)["inputs"].items():
        assert sha(path) == digest, path
    practice()
    clock("stage1_practice_checkpoint", packets=2, windows=4)
    bodies, layouts = rebuild()
    assert tuple(map(len, bodies)) == LENGTHS
    windows = prior_windows(bodies)
    forks, cutoffs = opening_tree(bodies)
    distance = distances(layouts)
    observed = [0, 0]
    sides = [[] for _ in NAMES]
    receipt = []
    for index, window in enumerate(windows):
        ends = window_boundaries(window)
        for start, end in zip(ends[::2], ends[1::2]):
            assert start[0] == end[0]
            sides[start[0]].append((start[1], end[1]))
        nearest = [distance[i][x] for i, x in ends]
        for k, radius in enumerate(RADII):
            observed[k] += sum(d <= radius for d in nearest)
        receipt.append(dict(window=index, length=window[-1], bounds=[
            [NAMES[i], x, distance[i][x]] for i, x in ends]))
    fork_rows = [dict(index=x, messages=[NAMES[i] for i in members],
                      distances=[distance[i][x] for i in members]) for x, members in forks]
    fork_options = [[[
        sum(all(distance[i][x + d] <= radius for i in members) for x, members in forks)
        for d in range(FORK_PHASES)
    ]] for radius in RADII]
    independent, independent_units = copy_null(sides, cutoffs, distance)
    overlap, overlap_units = copy_null(sides, cutoffs, distance, overlap=True)
    copy_result = score_null(observed, independent, SEEDS["copy"])
    overlap_result = score_null(observed, overlap, SEEDS["overlap"])
    fork_result = score_null([v[0][0] for v in fork_options], fork_options, SEEDS["fork"])
    for result in (copy_result, fork_result):
        for row in result.values():
            row["bonferroni_four_p"] = min(1.0, 4 * row["exact_p"])
    minimum = min(row["exact_p"] for report in (copy_result, fork_result)
                  for row in report.values())
    stage0 = read(RESULTS / "STAGE0.json")
    run_stage2 = minimum <= 0.05 or stage0["geometry_oddity_for_stage2"]
    result = dict(
        exact_p_minimum_primary=minimum, candidate_excess=minimum <= 0.01,
        stage2_triggered=run_stage2, copy_sides=independent_units,
        copy_window_endpoints=4 * len(windows), overlap_components=overlap_units,
        placements_per_null=DRAWS, message_cutoffs=dict(zip(NAMES, cutoffs)),
        copy=copy_result, copy_overlap=overlap_result, forks=fork_result)
    dump("BOUNDARIES.json", dict(copy_columns=["message", "body_cut", "distance_to_pair_seam"],
                                copy=receipt, fork=fork_rows))
    result["cpu_seconds"] = time.process_time() + children_cpu() - cpu
    dump("STAGE1.json", result)
    clock("stage1_checkpoint", cpu_seconds=result["cpu_seconds"],
          primary_p_min=minimum, stage2_triggered=run_stage2)
    if not run_stage2:
        clock("stage2_gate_before")
        dump("STAGE2.json", dict(status="NOT_TRIGGERED", smallest_primary_p=minimum,
                                 threshold=0.05, stage0_oddity=False,
                                 practice_decks=0, eye_order_counts=0))
        clock("stage2_gate_checkpoint", status="NOT_TRIGGERED")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "stage1"))
    args = parser.parse_args()
    {"freeze": freeze, "stage1": stage1}[args.stage]()
