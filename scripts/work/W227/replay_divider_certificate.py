"""Replay shared-divider certificates by directly measuring runs at every shape."""

import itertools
import json
import random
from collections import Counter
from time import perf_counter

from replay import RESULTS, digest, physical_bodies, repeat_null
from replay_relations import GROUPED, divider_by_face

MENUS = ("primary", "split", "relation")
INFINITY = 10000


def shape_ids(menu):
    if menu == "primary":
        return [(i, i) for i in range(75)]
    if menu == "split":
        return list(itertools.product(range(75), repeat=2))
    return [(i, j) for i in range(len(GROUPED)) for j in range(75 if i < 75 else 0, len(GROUPED))]


def earliest_violation(divider, width, cap):
    double = divider & (divider >> 1)
    first = (double & -double).bit_length() + 1 if double else INFINITY
    marks = ((1 << width) - 1) ^ divider
    long = marks
    for i in range(1, cap + 1):
        long &= marks >> i
    last = (long & -long).bit_length() + cap if long else INFINITY
    return min(first, last)


def max_run(divider, width):
    if divider & (divider >> 1):
        return 9
    marks = ((1 << width) - 1) ^ divider
    starts = marks
    for length in range(1, 9):
        starts &= marks >> length
        if not starts:
            return length
    return 9


def earliest_joint(prepared, menu):
    longest = 0
    for i, j in shape_ids(menu):
        fail = INFINITY
        for width, ups, downs in prepared:
            fail = min(fail, earliest_violation(ups[i] | downs[j], width, 4))
            if fail <= longest:
                break
        if fail == INFINITY:
            return None
        longest = max(longest, fail)
    return longest


def build_prepared(packet, faces):
    return [(len(body), *divider_by_face(body, flags)) for body, flags in zip(packet, faces)]


def replay_full(packet, flags, menu, truth):
    prepared = build_prepared(packet, flags)
    ids = shape_ids(menu)
    assert len(ids) == truth["divider_menu_size"]
    joint = Counter()
    survivors = [set() for _ in prepared]
    for i, j in ids:
        rank = []
        for panel, (width, up, down) in enumerate(prepared):
            distance = max_run(up[i] | down[j], width)
            rank.append(distance)
            if distance <= 4:
                survivors[panel].add((i, j))
        joint[max(rank)] += 1
    assert [sum(n for k, n in joint.items() if k <= cap) for cap in range(1, 9)] == truth["joint_counts_by_max_run_1_through_8"]
    assert list(map(len, survivors)) == truth["cap_4_panel_counts"]
    sets = []
    for size in range(1, len(prepared) + 1):
        for chosen in itertools.combinations(range(len(prepared)), size):
            if not set.intersection(*(survivors[i] for i in chosen)):
                sets.append(list(chosen))
        if sets:
            break
    assert sets == truth["cap_4_smallest_obstructing_panels"]
    prefix = earliest_joint(prepared, menu)
    assert prefix == truth["cap_4_first_common_prefix_length"]
    minimum = min(joint)
    return {"minimum_joint_cap_through_eight": minimum if minimum <= 8 else None,
            "shortest_prefix": prefix, "smallest_sets": sets}


def main():
    before = perf_counter()
    bodies, faces = physical_bodies()
    receipt = json.loads((RESULTS / "divider_certificate.json").read_text(encoding="utf-8"))
    report = {}
    for menu in MENUS:
        stored = receipt[menu]
        taken = replay_full(bodies, faces, menu, stored["eye"])
        seed = 227120402 if menu == "primary" else 227120404
        rng = random.Random(seed)
        scores = []
        for row in stored["nulls"]:
            packet = [repeat_null(body, rng, None if menu == "primary" else flags, draws)
                      for body, flags, draws in zip(bodies, faces, row["draws"])]
            assert digest(packet) == row["sha"]
            cut = earliest_joint(build_prepared(packet, faces), menu)
            assert cut == row["earliest"]
            scores.append(cut)
        observed = taken["shortest_prefix"]
        if observed is not None:
            compare = [1 + sum(n is not None and n <= observed for n in scores), 1 + len(scores)]
        else:
            compare = None
        assert compare == stored["prefix_lower_tail"]
        report[menu] = taken | {"nulls_verified": len(scores)}
    report["seconds"] = perf_counter() - before
    (RESULTS / "replay_divider_certificate.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
