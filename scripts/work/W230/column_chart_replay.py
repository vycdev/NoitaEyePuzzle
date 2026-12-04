"""Replay column partitions and enumerate fixed track permutations directly."""

import json
from collections import Counter
from itertools import combinations, permutations
from random import Random
from time import perf_counter

from column_chart import grade_case
from replay import independent_atlas, physical_bodies
from screen import OUTPUT, write_receipt
from shared_map_replay import replay_mask

TRACKS = tuple(range(9))
WIDTH = 25
OPENING = 24
PAIR_INDEX = tuple(combinations(TRACKS, 2))


def graph_column(column):
    profile = sorted(len([x for x in column if x == value]) for value in set(column))
    edges = frozenset((i, j) for i, j in PAIR_INDEX if column[i] == column[j])
    return tuple(profile), edges


def extract(packet):
    return tuple(tuple(track[pos] for track in packet)
                 for pos in range(OPENING, min(map(len, packet))))


def build_blocks(columns):
    precomputed = list(map(graph_column, columns))
    return {
        start + OPENING: (
            precomputed[start:start + WIDTH],
            len({tuple(col[i] for col in columns[start:start + WIDTH]) for i in TRACKS}),
        )
        for start in range(len(columns) - WIDTH + 1)
    }


def image_edges(edges, mapping):
    return frozenset((min(mapping[a], mapping[b]), max(mapping[a], mapping[b])) for a, b in edges)


def support(columns):
    if len(columns) < 6:
        return False
    return len(set().union(*columns)) >= 4


def profile_bound(first, second):
    return sum(a[0] != b[0] for a, b in zip(first[0], second[0]))


def oracle(first, second, limit):
    lhs, distinct_l = first
    rhs, distinct_r = second
    mandatory = [col for col in range(WIDTH) if lhs[col][0] != rhs[col][0]]
    if len(mandatory) > limit or min(distinct_l, distinct_r) < 7:
        return None
    tested = [(lhs[col][1], rhs[col][1]) for col in range(WIDTH)
              if col not in mandatory and lhs[col][1]]
    if not support([a for a, _ in tested]) or not support([b for _, b in tested]):
        return None
    # Large collisions are checked earlier so incompatible permutations stop quickly.
    tested.sort(key=lambda pair: -len(pair[0]))
    best = None
    for mapping in permutations(TRACKS):
        used = []
        lost = len(mandatory)
        for left, right in tested:
            for a, b in left:
                i, j = mapping[a], mapping[b]
                if ((i, j) if i < j else (j, i)) not in right:
                    lost += 1
                    break
            else:
                used.append((left, right))
            if lost > limit or (best is not None and lost >= best):
                break
        else:
            if sum(i != j for i, j in enumerate(mapping)) < 3:
                continue
            if support([a for a, _ in used]) and support([b for _, b in used]):
                best = lost
                if best == len(mandatory):
                    return best
    return best


def replay_chosen(blocks, match):
    left, right = (blocks[x][0] for x in match["starts"])
    choice = match["mapping"]
    assert sorted(choice) == list(TRACKS) and sum(i != j for i, j in enumerate(choice)) >= 3
    omissions = []
    collision_l, collision_r = [], []
    for col, ((_, source), (_, target)) in enumerate(zip(left, right)):
        if image_edges(source, choice) != target:
            omissions.append(col)
        elif source:
            collision_l.append(source)
            collision_r.append(target)
    assert omissions == match["dropped"]
    assert support(collision_l) and support(collision_r)


def conditioned(columns, case):
    rng = Random(f"W230|column-partition|{case}")
    result = []
    for col in columns:
        source_to_dest = [None] * len(TRACKS)
        for i, j in enumerate(rng.sample(range(len(TRACKS)), len(TRACKS))):
            source_to_dest[j] = i
        new = [None] * len(TRACKS)
        for i, glyph in enumerate(col):
            new[source_to_dest[i]] = glyph
        result.append(tuple(new))
    return tuple(result)


def main():
    began = perf_counter()
    receipt = json.loads((OUTPUT / "column_chart.json").read_text())
    for case, frozen in enumerate(receipt["qualification"]):
        (s, t), expected, attempts, packets = grade_case(case)
        assert frozen["starts"] == [s, t] and frozen["mapping"] == expected and frozen["attempts"] == attempts
        for packet, (bound, result) in zip(packets, frozen["outcomes"]):
            blocks = build_blocks(extract(packet))
            current = oracle(blocks[s], blocks[t], 2)
            assert profile_bound(blocks[s], blocks[t]) == bound
            if result is None:
                assert current is None
            else:
                assert current == len(result["dropped"])
                replay_chosen(blocks, {"starts": [s, t], **result})
    bodies = physical_bodies()
    catalogue = independent_atlas()
    lags = {abs(t - s) for _, _, s, _, _, t, _ in catalogue}
    columns = extract(bodies)
    blocks = build_blocks(columns)
    pairs = {arm: [] for arm in ("atlas", "absent")}
    for s, t in combinations(blocks, 2):
        pairs["atlas" if t - s in lags else "absent"].append((s, t))
    contenders = {}
    for arm, positions in pairs.items():
        counts = Counter()
        feasible = {}
        contenders[arm] = 0
        for s, t in positions:
            mismatch = profile_bound(blocks[s], blocks[t])
            counts[f"profile_mismatches_{mismatch}"] += 1
            if mismatch > 2:
                continue
            contenders[arm] += 1
            found = oracle(blocks[s], blocks[t], 2)
            if found is not None:
                counts[f"valid_drops_{found}"] += 1
                feasible[s, t] = found
        assert receipt["eye"][arm] == counts
        assert {tuple(hit["starts"]): len(hit["dropped"]) for hit in receipt["eye_hits"][arm]} == feasible
        for hit in receipt["eye_hits"][arm]:
            replay_chosen(blocks, hit)

    all_nulls = {}
    eye = receipt["eye"]["atlas"].get("valid_drops_0", 0)
    for arm, values in receipt["nulls"].items():
        for case, (observed, *attempts) in enumerate(values):
            if arm == "atlas_masked":
                packet, tries = replay_mask(catalogue, bodies, case)
                assert attempts == [tries]
                trial = build_blocks(extract(packet))
            else:
                trial = build_blocks(conditioned(columns, case))
            actual = sum(oracle(trial[s], trial[t], 0) == 0 for s, t in pairs["atlas"]
                         if profile_bound(trial[s], trial[t]) == 0)
            assert observed == actual
        assert receipt["tails"][arm]["numerator"] == 1 + sum(row[0] >= eye for row in values)
        assert receipt["tails"][arm]["denominator"] == 1 + len(values)
        all_nulls[arm] = len(values)
    write_receipt("column_chart_replay.json", {
        "qualification_packets": 120, "eye_profile_menus": {arm: len(values) for arm, values in pairs.items()},
        "eye_profile_near_candidates": contenders, "nulls_replayed": all_nulls,
        "elapsed_seconds": perf_counter() - began,
    })


if __name__ == "__main__":
    main()
