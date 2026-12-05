"""Replay W390 from physical pupils, the printed atlas, and exact offset counts."""

import random
import re
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import prod
from time import perf_counter

import screen


sys.path.insert(0, str(screen.ROOT / "scripts"))
from corpus import load, triangles
from work.W086.replay import physical_panels


def printed_atlas():
    path = screen.ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
    regex = re.compile(
        r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) "
        r"\[(\d+),(\d+)\) \| -?\d+ \| (\d+) \| (\d+)/(\d+) \|",
        re.MULTILINE,
    )
    rows = {}
    for fields in regex.findall(path.read_text()):
        pid, a, i, j, b, k, m, n, d, r = fields
        assert int(j) - int(i) == int(m) - int(k) == int(n) == int(d) + int(r)
        rows[pid] = ([(a, int(i), int(j)), (b, int(k), int(m))], int(r))
    assert len(rows) == 18
    return rows


def rebuild_panels(geometry):
    pupil_panels = physical_panels()
    messages = load()
    body = {}
    starts = {}
    for name in screen.PANELS:
        message = messages[name]
        rebuilt = triangles(message["rows"])
        assert rebuilt == message["trigrams"]
        rows = [tile["row_pair"] for tile in rebuilt]
        cells_by_pair = Counter(rows)
        body_starts = []
        running = -1
        for pair in range(len(cells_by_pair)):
            if pair:
                body_starts.append(running)
            running += cells_by_pair[pair]
        by_pupil = [i - 1 for i, (here, before) in enumerate(
            zip(pupil_panels[name][1:], pupil_panels[name]), start=1) if here[0] != before[0]]
        assert body_starts == by_pupil
        panel = screen.short(name)
        starts[panel] = body_starts
        body[panel] = [cell[3] for cell in pupil_panels[name][1:]]
        assert geometry[panel]["starts"] == body_starts
        assert geometry[panel]["last_pair"] == len(cells_by_pair) - 1
        assert geometry[panel]["raw_length"] == len(rebuilt)
    return body, starts


def occupied(legs):
    return {(panel, i) for panel, start, end in legs for i in range(start, end)}


def verify_max_sets(catalogue, receipt):
    cells = {pid: occupied(legs) for pid, (legs, _) in catalogue.items()}
    feasible = Counter()
    max_sets = []
    for size in range(len(cells) + 1):
        for subset in combinations(cells, size):
            union = set()
            for pid in subset:
                if cells[pid] & union:
                    break
                union.update(cells[pid])
            else:
                feasible[size] += 1
                max_sets.append(list(subset))
        if not feasible[size]:
            break
    sizes = {int(size): count for size, count in receipt["feasible_by_size"].items()}
    assert dict(feasible) == sizes
    assert max_sets[-sizes[max(sizes)]:] == receipt["max_sets"]
    assert receipt["max_sets"][0] == receipt["primary"]
    assert [list(pair) for pair in combinations(cells, 2)
            if cells[pair[0]] & cells[pair[1]]] == receipt["conflicts"]
    return sorted(feasible.items())


def physical_exposures(catalogue, starts, geometry):
    near = {panel: {index for seam in seams for index in range(seam - 2, seam + 3)}
            for panel, seams in starts.items()}
    exposures = {}
    for pid, (legs, repeat_count) in catalogue.items():
        left, right = [{i - lo for i in range(lo, hi) if i in near[panel]}
                       for panel, lo, hi in legs]
        exposures[pid] = dict(zip(screen.SETS, (left, right, left & right)))
        logged = geometry[pid]
        assert logged["legs"] == [list(leg) for leg in legs]
        assert logged["repeats"] == repeat_count
        assert logged["length"] == legs[0][2] - legs[0][1]
        assert exposures[pid] == {key: set(value) for key, value in logged["exposed"].items()}
    return exposures


def earliest_equal(values):
    return [next(j for j in range(i + 1) if values[j] == value)
            for i, value in enumerate(values)]


def orbit_vectors(masks, regions, lengths):
    return [[sum((i - shift) % n in hits for i in region) for shift in range(n)]
            for hits, region, n in zip(masks, regions, lengths)]


def integer_histogram(vectors):
    # The base exceeds the total number of tuples, so no coefficient carries.
    denominator = prod(map(len, vectors))
    base = 1 << denominator.bit_length()
    polynomial = prod(sum(base ** exponent for exponent in vector) for vector in vectors)
    coefficients = []
    while polynomial:
        polynomial, remainder = divmod(polynomial, base)
        coefficients.append(remainder)
    assert sum(coefficients) == denominator
    return coefficients


def cartesian_histogram(vectors):
    # Factor out only constant-score vectors, retaining each offset's multiplicity.
    constant = [vector for vector in vectors if len(set(vector)) == 1]
    varying = [vector for vector in vectors if len(set(vector)) > 1]
    offset = sum(vector[0] for vector in constant)
    factor = prod(map(len, constant))
    counts = Counter(offset + sum(scores) for scores in product(*varying))
    return [factor * counts[i] for i in range(max(counts) + 1)], sum(counts.values())


def compare(masks, regions, lengths, observed, direct=False):
    vectors = orbit_vectors(masks, regions, lengths)
    hist = integer_histogram(vectors)
    visited = 0
    if direct:
        alternate, visited = cartesian_histogram(vectors)
        assert alternate == hist
    hits = [sum(i in mask for i in region) for mask, region in zip(masks, regions)]
    denominator = prod(lengths)
    offsets_at_least = sum(hist[sum(hits):])
    capable = sum(max(vector) > 0 for vector in vectors)
    assert hist == observed["null_histogram"]
    assert hits == observed["hits"]
    assert sum(hits) == observed["total"]
    assert sum(map(bool, hits)) == observed["contributors"]
    assert capable == observed["max_contributing_cores"]
    assert hist[-1] == observed["max_score_mass"]
    assert len(hist) - 1 == observed["max_score"]
    assert offsets_at_least == observed["null_numerator"]
    assert denominator == observed["null_denominator"]
    assert offsets_at_least / denominator == observed["p"]
    assert observed["calls"] == (offsets_at_least * 100 <= denominator and sum(map(bool, hits)) >= 3)
    assert observed["underexposed"] == (capable < 3 or hist[-1] * 100 > denominator)
    assert [dict(Counter(vector)) for vector in vectors] == [
        {int(hits): count for hits, count in row.items()} for row in observed["null_orbits"]
    ]
    if "exposed" in observed:
        mean = Fraction(sum(i * count for i, count in enumerate(hist)), denominator)
        assert observed["expected"] == float(mean)
        assert observed["exposed"] == sum(map(len, regions))
        assert observed["exposed_cores"] == sum(map(bool, regions))
    return visited


def tiny_audit():
    rng = random.Random(3903001)
    suites = [
        [({0, 2, 4}, {1, 3, 5}, 6), ({0, 2}, {0, 1}, 4)],
        [(set(), {0, 1}, 2), ({0, 1, 2}, set(), 3)],
        [({0, 1}, {0, 1}, 2), ({0, 2}, {0, 2}, 3)],
    ]
    for _ in range(128):
        case = []
        for _ in range(rng.randint(1, 4)):
            length = rng.randint(2, 7)
            case.append(tuple({i for i in range(length) if rng.getrandbits(1)}
                              for _ in range(2)) + (length,))
        suites.append(case)
    calls = 0
    max_full = 0
    for case in suites:
        masks, regions, lengths = zip(*case)
        vectors = orbit_vectors(masks, regions, lengths)
        direct = Counter(sum(values) for values in product(*vectors))
        primary = screen.score(masks, regions, lengths)
        assert [direct[i] for i in range(max(direct) + 1)] == primary["null_histogram"]
        compare(masks, regions, lengths, primary, direct=True)
        calls += prod(lengths)
        max_full = max(max_full, prod(lengths))
    return dict(menus=len(suites), direct_tuples=calls, max_tuples=max_full)


def check_controls(geometry, exposures):
    calibration = screen.load("calibration.json")
    group = geometry["primary"]
    rows = [geometry["passages"][pid] for pid in group]
    lengths = [row["length"] for row in rows]
    regions = [exposures[pid]["joint"] for pid in group]
    plants = []
    uniforms = []
    visited = 0
    for index, packet in enumerate(calibration["packets"], start=1):
        rng = random.Random(3902000 + index)
        assert packet["plant_seed"] == 3901000 + index
        assert packet["uniform_seed"] == 3902000 + index
        assert packet["uniform_shifts"] == [rng.randrange(n) for n in lengths]
        masks = []
        uniform_masks = []
        for n, row, region, (left, right), shift in zip(
                lengths, rows, regions, packet["plants"], packet["uniform_shifts"]):
            assert len(left) == len(right) == n
            signature = earliest_equal(left)
            assert signature == earliest_equal(right)
            assert all(a != b for leg in (left, right) for a, b in zip(leg, leg[1:]))
            mask = {i for i, j in enumerate(signature) if i != j}
            assert min(mask) >= 2 and len(mask) == row["repeats"]
            assert len(mask & region) == min(row["repeats"], len(region - {0, 1}))
            masks.append(mask)
            uniform_masks.append({i for i in range(n) if (i - shift) % n in mask})
        assert list(map(sorted, masks)) == packet["plant_masks"]
        assert list(map(sorted, uniform_masks)) == packet["uniform_masks"]
        visited += compare(masks, regions, lengths, packet["plant"], direct=True)
        visited += compare(uniform_masks, regions, lengths, packet["uniform"], direct=True)
        plants.append(packet["plant"]["calls"])
        uniforms.append(packet["uniform"]["calls"])
    assert len(plants) == len(uniforms) == 16
    assert sum(plants) == calibration["plant_calls"]
    assert sum(uniforms) == calibration["uniform_calls"]
    assert calibration["qualified"] == (sum(plants) >= 12 and sum(uniforms) <= 1)
    return dict(plant_calls=sum(plants), uniform_calls=sum(uniforms), direct_tuples=visited)


def check_eye(catalogue, body, exposures, geometry):
    receipt = screen.load("eye.json")
    masks = {}
    comparisons = 0
    for pid, (legs, repeat_count) in catalogue.items():
        left, right = [body[panel][start:end] for panel, start, end in legs]
        for i, j in combinations(range(len(left)), 2):
            assert (left[i] == left[j]) == (right[i] == right[j])
            comparisons += 1
        signature = earliest_equal(right)
        mask = {i for i, previous in enumerate(signature) if i > previous}
        assert len(mask) == repeat_count
        assert receipt["passages"][pid]["repeats"] == sorted(mask)
        assert receipt["passages"][pid]["partition"] == signature
        assert receipt["passages"][pid]["counts"] == {
            key: len(mask & region) for key, region in exposures[pid].items()
        }
        masks[pid] = mask
    visited = 0
    menus = 0
    assert [item["group"] for item in receipt["max_sets"]] == geometry["max_sets"]
    for panel_set in receipt["max_sets"]:
        group = panel_set["group"]
        lengths = [geometry["passages"][pid]["length"] for pid in group]
        assert panel_set["columns"] == sum(lengths)
        assert panel_set["repeat_columns"] == sum(len(masks[pid]) for pid in group)
        for key in screen.SETS:
            regions = [exposures[pid][key] for pid in group]
            these_masks = [masks[pid] for pid in group]
            visited += compare(these_masks, regions, lengths, panel_set["sides"][key],
                               direct=group == geometry["primary"] and key == "joint")
            menus += 1
    return dict(equality_pairs=comparisons, menus=menus, primary_joint_direct_tuples=visited)


def run():
    started = perf_counter()
    geometry = screen.load("geometry.json")
    body, starts = rebuild_panels(geometry["geometry"])
    catalogue = printed_atlas()
    exposures = physical_exposures(catalogue, starts, geometry["passages"])
    screen.dump("replay.json", dict(
        body_cells=sum(map(len, body.values())), joins=sum(map(len, starts.values())),
        triangle_cells=sum(len(panel) + 1 for panel in body.values()),
        pupil_cells=3 * sum(len(panel) + 1 for panel in body.values()),
        subset_sizes=verify_max_sets(catalogue, geometry), small_cartesian=tiny_audit(),
        calibration=check_controls(geometry, exposures),
        eye=check_eye(catalogue, body, exposures, geometry),
    ), started)


if __name__ == "__main__":
    run()
