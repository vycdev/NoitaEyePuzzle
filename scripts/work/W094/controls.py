"""Seeded planted anchors and small known-answer controls."""

import json
import random
from collections import Counter
from itertools import product

from audit import equality_disposition, replay_independence, replay_components, replay_rows
from wraps import BODY_ORDER, disposition, independent_component_control, maps, menu, score

PLANT_SEED = 94042026
PLANTS = 16


def build_pair(rng, index, pair, side, k):
    a, b = pair
    width = rng.randrange(25, 35)
    source_alphabet = rng.sample(range(83), 20)
    target_alphabet = rng.sample(range(83), 20)
    aliases = dict(zip(source_alphabet, target_alphabet))
    core = source_alphabet.copy()
    while len(core) < width:
        core.append(rng.choice([x for x in source_alphabet if x != core[-1]]))
    core_target = [aliases[x] for x in core]
    left = rng.sample(sorted(set(range(83)) - set(source_alphabet)), 8)
    right = rng.sample(sorted(set(range(83)) - set(target_alphabet)), 8)
    negative = {a: left[:4] + core + left[4:], b: right[:4] + core_target + right[4:]}
    positive = {body: glyphs.copy() for body, glyphs in negative.items()}

    reuse = rng.choice([x for x in source_alphabet if x not in (core[0], core[-1])])
    pos = rng.randrange(k)
    source_index, target_index = (4 - k + pos, 4 + width + pos) if side == "left" else (
        4 + width + pos, 4 - k + pos
    )
    positive[a][source_index] = reuse
    positive[b][target_index] = aliases[reuse]
    starts = {a: 4, b: 4}

    # With some seeds the planted window reaches an actual body end.
    if index % 4 == 0:
        early, late = (a, b) if side == "left" else (b, a)
        for packet in (positive, negative):
            packet[early] = packet[early][4 - k:]
            packet[late] = packet[late][:4 + width + k]
        starts[early] = k

    identifier = f"S{a}{b}"
    entry = (identifier, (a, starts[a], starts[a] + width), (b, starts[b], starts[b] + width))
    return positive, negative, entry, f"{identifier}:{side}:{k}"


def plants():
    rows = []
    covered = Counter()
    pairs = (BODY_ORDER[:2], BODY_ORDER[2:4])
    for index in range(PLANTS):
        rng = random.Random(PLANT_SEED + index)
        positive, negative, entries, planned = {}, {}, [], []
        for j, pair in enumerate(pairs):
            side = ("left", "right")[(index + j) % 2]
            k = 1 + (index // 2 + j) % 4
            yes, no, entry, key = build_pair(rng, index, pair, side, k)
            positive.update(yes)
            negative.update(no)
            entries.append(entry)
            planned.append(key)
            covered[side, k] += 1
        trials = menu(entries)
        yes = score(positive, trials, maps(positive, entries))
        no = score(negative, trials, maps(negative, entries))
        assert yes["T"] == 2 and set(planned) <= set(yes["hits"])
        assert not no["hits"] and no["counts"]["conflict"] == 0
        assert no["counts"]["compatible_without_reuse"] >= 2
        for packet, expected in ((positive, yes), (negative, no)):
            assert all(all(x != y for x, y in zip(body, body[1:])) for body in packet.values())
            replay_rows(packet, trials, expected)
        rows.append({"seed": PLANT_SEED + index, "planted": planned, "positive": yes, "negative": no})
    assert len(covered) == 8 and min(covered.values()) == 4
    return rows


def map_controls():
    core = ((0, 7), (1, 8), (0, 7), (2, 9))
    forward = dict(core)
    inverse = {v: k for k, v in core}
    cases = {
        "forward_conflict": (((0, 10),), (True,), "conflict"),
        "inverse_conflict": (((3, 7),), (True,), "conflict"),
        "new_arrow_conflict": (((0, 7), (3, 10), (4, 10)), (True,) * 3, "conflict"),
        "repeated_new_arrow": (((3, 10), (3, 10)), (True,) * 2, "compatible_without_reuse"),
        "already_aligned_coordinates": (((0, 7), (3, 10)), (False, True), "compatible_without_reuse"),
        "true_reuse": (((0, 7), (3, 10)), (True, True), "hit"),
    }
    for arrows, novel, expected in cases.values():
        assert disposition(arrows, novel, forward, inverse) == expected
        assert equality_disposition(core, arrows, novel) == expected

    checked = 0
    candidates = tuple(product(range(3), range(7, 10)))
    for tiny_core in (((0, 7),), ((0, 7), (1, 8)), core):
        tiny_f = dict(tiny_core)
        tiny_i = {v: k for k, v in tiny_core}
        for width in range(1, 5):
            for arrows in product(candidates, repeat=width):
                for novel in ((True,) * width, (False,) + (True,) * (width - 1), (False,) * width):
                    assert disposition(arrows, novel, tiny_f, tiny_i) == equality_disposition(
                        tiny_core, arrows, novel
                    )
                    checked += 1
    return {"named": list(cases), "exhaustive": checked}


def graph_controls():
    entries = [
        ("A", ("E1", 10, 14), ("W1", 10, 14)),
        ("B", ("E1", 11, 16), ("W1", 11, 16)),
        ("C", ("E1", 5, 9), ("E2", 20, 24)),
        ("D", ("E2", 30, 34), ("W2", 30, 34)),
        ("E", ("E1", 10, 14), ("E2", 23, 27)),
        ("F", ("E1", 30, 34), ("W1", 30, 34)),
    ]
    choices = {trial.key: trial for trial in menu(entries, (1,))}
    cases = (
        (("A:left:1", "B:right:1", "C:right:1", "D:right:1"), ([3, 1], 2)),
        (("A:left:1", "E:right:1"), ([1, 1], 1)),
        (("A:left:1", "F:left:1"), ([1, 1], 1)),
    )
    for keys, expected in cases:
        trials = [choices[key] for key in keys]
        independent_component_control(trials, expected)
        assert replay_independence(replay_components(trials)) == expected[1]
    return [{"rows": keys, "component_sizes": groups, "T": t} for keys, (groups, t) in cases]


def calibrate():
    return {"planted": plants(), "map_controls": map_controls(), "component_controls": graph_controls()}


if __name__ == "__main__":
    result = calibrate()
    print(json.dumps({"paired_plants": len(result["planted"]),
                      **{k: v for k, v in result.items() if k != "planted"}}))
