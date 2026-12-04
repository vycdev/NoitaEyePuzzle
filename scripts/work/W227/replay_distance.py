"""Independently verify the exact W227 costs without retaining adjusted streams."""

import itertools
import json
import random
from functools import lru_cache
from time import perf_counter

from replay import MAPS, RESULTS, digest, physical_bodies, pupils, repeat_null, write_morse
from replay_oriented import CATALOG, N, wire_letters


ROLES = ".-/"
FAR = 100000
POP8 = tuple(bin(x).count("1") for x in range(256))
LEGAL = [[] for _ in range(11)]


def pack(word):
    value = 0
    for role in word:
        value = (value << 2) | ROLES.index(role)
    return value


for a, b in itertools.permutations("ABCDEFGHIKLMNOPQRSTUVWXYZ", 2):
    emitted = write_morse(a + b)
    LEGAL[len(emitted)].append(pack(emitted))
assert sum(map(len, LEGAL)) == 600


@lru_cache(maxsize=60000)
def block_cost(size, encoded):
    best = size
    for value in LEGAL[size]:
        mismatch = encoded ^ value
        diff = (mismatch | (mismatch >> 1)) & 0x55555
        count = POP8[diff & 255] + POP8[(diff >> 8) & 255] + POP8[diff >> 16]
        if count < best:
            best = count
            if count == 0:
                return 0
    return best


@lru_cache(maxsize=12000)
def distance(wire):
    suffix_code = 0
    candidates = [0] + [FAR] * len(wire)
    for position, glyph in enumerate(wire, 1):
        suffix_code = ((suffix_code << 2) & 0xFFFFF) | ROLES.index(glyph)
        for width in range(4, min(position, 10) + 1):
            if candidates[position - width] < FAR:
                code = suffix_code & ((1 << (width * 2)) - 1)
                cost = candidates[position - width] + block_cost(width, code)
                candidates[position] = min(candidates[position], cost)
    return candidates[-1]


@lru_cache(maxsize=50000)
def div_automaton(size, mask):
    # State 0 is immediately after a divider. States 1..4 count the open marks.
    e0, e1, e2, e3, e4 = 0, FAR, FAR, FAR, FAR
    o0, o1, o2, o3, o4 = FAR, FAR, FAR, FAR, FAR
    for ch in f"{mask:0{size}b}":
        mark = ch == "1"
        divider = 1 - mark
        e0, e1, e2, e3, e4, o0, o1, o2, o3, o4 = (
            min(o1, o2, o3, o4) + divider, e0 + mark, e1 + mark, e2 + mark, e3 + mark,
            min(e1, e2, e3, e4) + divider, o0 + mark, o1 + mark, o2 + mark, o3 + mark,
        )
    return e0


def body_options(body, flags):
    out = [[], []]
    for face in (False, True):
        for (coordinate, directions), _ in CATALOG:
            bitset = 0
            for glyph, flag in zip(body, flags):
                bitset = (bitset << 1) | (face == flag and pupils(glyph)[coordinate] in directions)
            out[face].append(bitset)
    return out


def evaluate(packet, orientations, menu, maximum, expected):
    options_for_body = [body_options(body, flags) for body, flags in zip(packet, orientations)]
    minima = {}
    near = 0
    minimum_bound = FAR
    if menu == "primary":
        shapes = [(group, group) for group in range(len(CATALOG))]
    else:
        shapes = list(itertools.product(range(len(CATALOG)), repeat=2))
    bounds = []
    for up, down in shapes:
        bound = sum(div_automaton(len(body), lookup[0][up] | lookup[1][down])
                    for body, lookup in zip(packet, options_for_body))
        bounds.append(bound)
        minimum_bound = min(minimum_bound, bound)
        if bound > maximum:
            continue
        near += 1
        if menu == "primary":
            members = [(a, a) for a in CATALOG[up][1]]
        else:
            members = itertools.product(CATALOG[up][1], CATALOG[down][1])
        for a, b in members:
            costs = []
            for body, flags in zip(packet, orientations):
                roles = wire_letters(body, flags, a * N + b)
                costs.append(distance(roles))
                if sum(costs) > maximum:
                    break
            if len(costs) == len(packet) and sum(costs) <= maximum:
                identifier = a if menu == "primary" else a * N + b
                minima[identifier] = costs
    assert minima == {identifier: costs for identifier, costs in expected}
    assert all(sum(costs) == maximum for costs in minima.values())
    return {"minimum_edits": maximum, "divider_choices_replayed": len(shapes),
            "minimum_divider_bound": minimum_bound, "near_divider_groups": near,
            "ties_verified": len(minima), "distributions_sha256": digest(bounds)}


def main():
    before = perf_counter()
    bodies, orientations = physical_bodies()
    receipt = json.loads((RESULTS / "distance.json").read_text(encoding="utf-8"))
    report = {}
    for label, seed, preserve in (("primary", 227120402, False), ("oriented", 227120404, True)):
        case = receipt[label]
        threshold = case["target"]["min_edits"]
        report[label] = evaluate(bodies, orientations, label, threshold,
                                 case["target"]["tied_witness_counts_by_body"])
        if preserve:
            assert report[label]["minimum_divider_bound"] == case["target"]["min_divider_bound"]
        rng = random.Random(seed)
        scores = []
        for row in case["nulls"]:
            packet = [repeat_null(body, rng, flags if preserve else None, draws)
                      for body, flags, draws in zip(bodies, orientations, row["draws"])]
            assert digest(packet) == row["packet_sha256"]
            scores.append(row["minimum"])
        assert case["tail"] == [1 + sum(score <= threshold for score in scores), 1 + len(scores)]
        report[label]["null_packet_digests"] = len(scores)
    report["seconds"] = perf_counter() - before
    (RESULTS / "replay_distance.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
