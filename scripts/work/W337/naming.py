"""Anonymous-rank capacity bounds across the physical W337 clocks."""

import random
import time
from collections import Counter
from functools import reduce
from itertools import combinations
from operator import or_

from scripts.work.W337 import model, pupil_clocks, replay, support, trial


SIZE = model.SIZE
WIDTHS = (53, 66)
SEED = trial.SEED * 100 + 5
CPU_CAP = 720
PAIRS = tuple(combinations(range(9), 2))
PAIR_MASKS = {
    n: tuple(sum(1 << i for i, (a, b) in enumerate(PAIRS) if a in subset and b in subset)
             for subset in combinations(range(9), n))
    for n in range(9, 0, -1)
}


def count(mask):
    return bin(mask).count("1")


def bit_coordinates(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def polynomial(indices, size, reverse=False):
    return sum(1 << (8 * ((-i) % size if reverse else i)) for i in indices)


def overlap(left, reflected_right, size):
    coefficients = (left * reflected_right).to_bytes(2 * size, "little")
    return max(a + b for a, b in zip(coefficients, coefficients[size:]))


def rotated_overlap(left, right, size):
    full = (1 << size) - 1
    best = 0
    for _ in range(size):
        best = max(best, count(left & right))
        right = ((right << 1) & full) | (right >> (size - 1))
    return best


def rank_footprints(tagged, table):
    q, tail = 0, 0
    for index, tag in enumerate(tagged):
        rank = tag % SIZE
        if index and rank >= support.TAIL:
            tail |= 1 << ((rank - q) % SIZE)
        q += table[tag]
    marker = 1 << (tagged[0] % SIZE)
    return tail | marker, support.rotate_mask(tail, table[tagged[0]])


def physical_footprints(rows, arm, advances):
    sets = []
    for trim in range(2):
        q = 0
        seen = set()
        for rank, pupils in rows[trim:]:
            if rank >= support.TAIL:
                seen.add((rank - q) % SIZE)
            q = (q + advances[pupils[arm]]) % SIZE
        sets.append(sum(1 << rank for rank in seen))
    return tuple(sets)


def largest_clique(adjacency):
    best = 0

    def search(eligible, used):
        nonlocal best
        best = max(best, used)
        while eligible and used + count(eligible) > best:
            bit = eligible & -eligible
            node = bit.bit_length() - 1
            eligible ^= bit
            search(eligible & adjacency[node], used + 1)

    search((1 << len(adjacency)) - 1, 0)
    return best


def clique_from_pairs(unions, width, independent):
    adjacency = [0] * 9
    compatible = 0
    for index, ((a, b), size) in enumerate(zip(PAIRS, unions)):
        if size <= width:
            adjacency[a] |= 1 << b
            adjacency[b] |= 1 << a
            compatible |= 1 << index
    result = largest_clique(adjacency)
    if independent:
        explicit = next(n for n, masks in PAIR_MASKS.items() if any(mask & compatible == mask for mask in masks))
        assert result == explicit
    return result


def capacity(footprints, independent):
    indices = [tuple(bit_coordinates(mask)) for mask in footprints]
    lengths = list(map(len, indices))
    left = [polynomial(ranks, SIZE) for ranks in indices]
    right = [polynomial(ranks, SIZE, True) for ranks in indices]
    overlap_maxima = [overlap(left[a], right[b], SIZE) for a, b in PAIRS]
    if independent:
        assert overlap_maxima == [rotated_overlap(footprints[a], footprints[b], SIZE) for a, b in PAIRS]
    pair_unions = [lengths[a] + lengths[b] - common for (a, b), common in zip(PAIRS, overlap_maxima)]
    same = count(reduce(or_, footprints))
    total = sum(lengths)
    denominator = total + 2 * sum(overlap_maxima)
    cauchy = (total * total + denominator - 1) // denominator
    lower = max(cauchy, max(pair_unions))
    assert lower <= same
    return same, lower, min(pair_unions), [clique_from_pairs(pair_unions, width, independent) for width in WIDTHS]


def qualify(laws):
    rng = random.Random(SEED)
    size = 7
    for a in range(1 << size):
        for b in range(1 << size):
            direct = max(len({i for i in range(size) if a & (1 << i)} & {
                (j + shift) % size for j in range(size) if b & (1 << j)
            }) for shift in range(size))
            result = overlap(polynomial(bit_coordinates(a), size), polynomial(bit_coordinates(b), size, True), size)
            assert result == direct == rotated_overlap(a, b, size)
    positive_clocks = 0
    for case in range(24):
        arm = case % len(pupil_clocks.ARM)
        advances = tuple(rng.randint(1, 5) for _ in range(5))
        frame = pupil_clocks.FRAMES[case % 2]
        common = case < 12
        seed = rng.getrandbits(64)
        fixtures = []
        for panel in range(9):
            source = trial.PROSE[panel % len(trial.PROSE)]
            if common:
                source = "A " + source
            fixture = pupil_clocks.synthetic_fixture(source, arm, frame, advances,
                                                       random.Random(seed if common else seed + panel))
            fixtures.append(fixture)
        table = next((table for table, descriptor in laws.items() if descriptor == (arm, advances)), None)
        if table is None:
            # An aliased declaration has another canonical representative.
            representatives = {}
            for tag in range(2 * SIZE):
                c = tag % SIZE
                d = replay.digits(c)
                left, right = (d[0], d[1]) if tag < SIZE else (d[1], d[0])
                representatives[tag] = advances[(d + (left, right))[arm]]
            table = tuple(representatives.values())
            assert table in laws
        result = [rank_footprints(tagged, table) for tagged, _ in fixtures]
        assert result == [physical_footprints(rows, arm, advances) for _, rows in fixtures]
        actual = pupil_clocks.FRAMES.index(frame)
        same, lower, min_pair, clique = capacity([row[actual] for row in result], True)
        assert lower <= 38 and min_pair <= 38 and clique == [9, 9]
        assert not common or same <= 38
        positive_clocks += 1
    return {"exhaustive_seven_rank_pairs": (1 << size) ** 2, "supplied_clock_packets": positive_clocks}


def census(laws, layout, physical, deadline):
    histograms = {frame: {"common_union": Counter(), "independent_union_lower": Counter(),
                          "minimum_pair_union": Counter(), "clique53": Counter(), "clique66": Counter()}
                  for frame in pupil_clocks.FRAMES}
    for index, (table, (arm, advances)) in enumerate(laws.items()):
        if index % 256 == 0 and time.process_time() >= deadline:
            raise RuntimeError(f"Anonymous rank CPU cap at {index}/{len(laws)} in the active packet")
        footprints = [rank_footprints(body, table) for body in layout]
        if physical:
            assert footprints == [physical_footprints(body, arm, advances) for body in physical]
        for frame, masks in zip(pupil_clocks.FRAMES, zip(*footprints)):
            common, lower, pair, cliques = capacity(masks, bool(physical))
            measured = (common, lower, pair, *cliques)
            for histogram, value in zip(histograms[frame].values(), measured):
                histogram[value] += 1
    return histograms


def main():
    start, cpu = time.perf_counter(), time.process_time()
    laws = pupil_clocks.menu()
    checks = qualify(laws)
    eye, controls, ranks = support.load_inputs()
    assert all(glyph == rank for glyph, rank in ranks.items())
    raw, records = model.read_csv(model.CSV.read_bytes())
    panels, _ = replay.read_physical(model.JSON.read_bytes(), model.NAMES, records)
    raw_frames = tuple(body[0] for body in raw)
    key = pupil_clocks.layouts(eye, panels, raw_frames, native=True, both_routes=True)
    deadline = cpu + CPU_CAP
    observed = census(laws, *key, deadline)
    print("Eye support census and independent replay complete", flush=True)
    controls_done = {}
    for arm, cohort in controls.items():
        controls_done[arm] = {}
        for index in (0, len(cohort) - 1):
            tagged, independent = pupil_clocks.layouts(cohort[index], panels, raw_frames)
            controls_done[arm][index + 1] = census(laws, tagged, independent, deadline)
            print(f"{arm} packet {index + 1} complete", flush=True)
    result = {"regenerate": "python3 -B -m scripts.work.W337.naming", "seed": SEED,
              "checks": checks, "clocks": len(laws), "eye": observed, "control_tables": controls_done,
              "cpu_cap_seconds": CPU_CAP, "cpu_seconds": time.process_time() - cpu,
              "wall_seconds": time.perf_counter() - start}
    trial.dump(model.RESULTS / "naming.json", result)
    print(result["checks"], result["wall_seconds"], flush=True)


if __name__ == "__main__":
    main()
