"""Exhaust the fixed W166 Music Machine crib placements."""

import csv
import json
import random
import re
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles


BODY_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
BODY_LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
LINES = (
    "One in the pond",
    "One in the tree",
    "One on the ledge",
    "One under the sun",
    "The secret lies in music!",
)
RESULT_DIR = ROOT / "results" / "work" / "W166"
LAWS = ("continuous", "reset")
SCOPES = ("functional", "injective")
ROLES = tuple(permutations(range(9), 3))


def letters(line):
    return re.sub("[^A-Z]", "", unicodedata.normalize("NFC", line).upper())


def bodies_from_csv(with_frame=False):
    raw = defaultdict(list)
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            seq = raw[row["message"]]
            assert int(row["index"]) == len(seq)
            seq.append(int(row["value"]))
    assert set(raw) == set(NAMES)
    start = 0 if with_frame else 1
    return tuple(tuple(raw[name][start:]) for name in NAMES)


def bodies_from_physical_rows(with_frame=False):
    data = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    result = []
    for name in NAMES:
        values = tuple(t["value"] for t in triangles(data[name]["rows"]))
        assert values == tuple(data[name]["values"])
        result.append(values if with_frame else values[1:])
    return tuple(result)


@dataclass(frozen=True)
class Crib:
    training: tuple
    fourth: tuple
    music_attached: tuple
    music_separate: tuple


def pair_lines(lines, law):
    previous = "^" if law == "initial_sentinel" else ""
    encoded = []
    for line in lines:
        if law == "reset":
            previous = "^"
        stream = previous + line
        encoded.append(tuple(a + b for a, b in zip(stream, stream[1:])))
        previous = line[-1]
    return tuple(encoded)


def crib(lines, law):
    p1, p2, p3, p4, music = pair_lines(lines, law)
    return Crib(p1 + p2 + p3, p4, music, pair_lines(lines[-1:], law)[0])


def incidence_crib(lines, law):
    """Derive positions from complete source lines and split their pair starts."""
    def overlapping_pairs(source):
        return tuple(re.findall(r"(?=(..))", source))

    if law in ("continuous", "initial_sentinel"):
        start = "^" if law == "initial_sentinel" else ""
        stream = overlapping_pairs(start + "".join(lines))
        end_training = len(start) + sum(map(len, lines[:3])) - 1
        end_fourth = end_training + len(lines[3])
        return Crib(stream[:end_training], stream[end_training:end_fourth],
                    stream[end_fourth:], overlapping_pairs(start + lines[-1]))
    line_streams = [overlapping_pairs("^" + line) for line in lines]
    return Crib(sum(line_streams[:3], ()), line_streams[3], line_streams[4],
                line_streams[4])


@dataclass(frozen=True)
class Evidence:
    train: tuple
    full: tuple
    forced: tuple = ((), (), (), ())
    hits: tuple = ((), ())

    @property
    def score(self):
        return sum(map(len, self.hits))

    @property
    def floors(self):
        fourth, music = map(len, self.hits)
        return fourth >= 4 and music >= 2


def bind(chart, observations):
    """A chart witnesses function consistency exactly when all bindings agree."""
    return all(chart.setdefault(pair, glyph) == glyph for pair, glyph in observations)


def agreed(chart, observations):
    misses = {pair for pair, glyph in observations if pair in chart and chart[pair] != glyph}
    return chart.keys() - misses


def evaluate(plan, bodies, roles):
    a, b, c = (bodies[i] for i in roles)
    training_end = len(plan.training)
    fourth_end = training_end + len(plan.fourth)
    chart = {}
    if not bind(chart, zip(plan.training, a[:training_end])):
        return Evidence((False, False), (False, False))
    if not bind(chart, zip(plan.training, b[:training_end])):
        return Evidence((False, False), (False, False))
    train_scope = (True, len(set(chart.values())) == len(chart))
    fourth = tuple(zip(plan.fourth, a[training_end:fourth_end])) + tuple(
        zip(plan.fourth, b[training_end:fourth_end]))
    attached = tuple(zip(plan.music_attached, a[fourth_end:]))
    separate = tuple(zip(plan.music_separate, c))
    forced_fourth = chart.keys() & set(plan.fourth)
    forced_attached = chart.keys() & set(plan.music_attached)
    forced_separate = chart.keys() & set(plan.music_separate)
    forced_music = forced_attached & forced_separate
    hits_fourth = forced_fourth & agreed(chart, fourth)
    hits_music = forced_music & agreed(chart, attached + separate)
    full_function = bind(chart, fourth + attached + separate)
    full_injection = full_function and len(set(chart.values())) == len(chart)
    return Evidence(
        train_scope, (full_function, full_injection),
        tuple(tuple(sorted(s)) for s in (forced_fourth, forced_attached, forced_separate, forced_music)),
        (tuple(sorted(hits_fourth)), tuple(sorted(hits_music))),
    )


def replay(plan, bodies, roles):
    """Verify all binding and prediction outcomes by source-pair incidence sets."""
    a, b, c = roles
    train_end = len(plan.training)
    place_end = train_end + len(plan.fourth)

    def incidence(pair_types, panel, offset):
        table = defaultdict(set)
        for position, pair in enumerate(pair_types, offset):
            table[pair].add(bodies[panel][position])
        return table

    def combine(*tables):
        return {
            pair: set.union(*(table.get(pair, set()) for table in tables))
            for pair in set().union(*(table.keys() for table in tables))
        }

    def scopes(table):
        function = all(len(labels) == 1 for labels in table.values())
        injection = function and len(set().union(*table.values())) == len(table)
        return function, injection

    # Identical pair streams in the two training bodies require identical glyph streams.
    # This relational check precedes the within-stream pair incidence calculation.
    if bodies[a][:train_end] != bodies[b][:train_end]:
        return Evidence((False, False), (False, False))
    training = incidence(plan.training, a, 0)
    train_scope = scopes(training)
    if not train_scope[0]:
        return Evidence((False, False), (False, False))
    fourth = combine(incidence(plan.fourth, a, train_end), incidence(plan.fourth, b, train_end))
    attached = incidence(plan.music_attached, a, place_end)
    separate = incidence(plan.music_separate, c, 0)
    known_fourth = training.keys() & fourth.keys()
    known_attached = training.keys() & attached.keys()
    known_separate = training.keys() & separate.keys()
    known_music = known_attached & known_separate
    return Evidence(
        train_scope, scopes(combine(training, fourth, attached, separate)),
        tuple(tuple(sorted(s)) for s in (known_fourth, known_attached, known_separate, known_music)),
        (tuple(sorted(p for p in known_fourth if fourth[p] == training[p])),
         tuple(sorted(p for p in known_music if training[p] == attached[p] == separate[p]))),
    )


def count_menu(lines, bodies, replay_bodies=None):
    independently_read = bodies if replay_bodies is None else replay_bodies
    menu = {}
    overall_maximum = 0
    for law in LAWS:
        plan = crib(lines, law)
        replay_plan = incidence_crib(lines, law)
        assert plan == replay_plan
        assert min(map(len, bodies)) >= sum(map(len, (plan.training, plan.fourth, plan.music_attached)))
        summary = {scope: Counter(training=0, full=0, full_with_floors=0, max_count=0)
                   for scope in SCOPES}
        compatible = []
        for roles in ROLES:
            row = evaluate(plan, bodies, roles)
            assert row == replay(replay_plan, independently_read, roles), (law, roles, row)
            for index, scope in enumerate(SCOPES):
                counts = summary[scope]
                counts["training"] += row.train[index]
                counts["full"] += row.full[index]
                counts["full_with_floors"] += row.full[index] and row.floors
                if row.train[index]:
                    counts["max_count"] = max(counts["max_count"], row.score)
            if row.full[0]:
                compatible.append({
                    "roles": [BODY_NAMES[i] for i in roles], "injective": row.full[1],
                    "counts": list(map(len, row.hits)), "score": row.score, "floors": row.floors,
                })
        overall_maximum = max(overall_maximum, *(counts["max_count"] for counts in summary.values()))
        menu[law] = {"scopes": summary, "compatible": compatible}
    return {"by_law": menu, "maximum": overall_maximum}


def plant(lines, law, injective, rng):
    plan = crib(lines, law)
    placed = (plan.training + plan.fourth + plan.music_attached,
              plan.training + plan.fourth, plan.music_separate)
    pairs = sorted(set().union(*placed))
    chart = dict(zip(pairs, rng.sample(range(83), len(pairs))))
    if not injective:
        adjacent = {frozenset((a, b)) for stream in placed for a, b in zip(stream, stream[1:])}
        pair_a, pair_b = rng.choice([pair for pair in combinations(pairs, 2)
                                     if frozenset(pair) not in adjacent])
        chart[pair_b] = chart[pair_a]
    roles = tuple(rng.sample(range(9), 3))
    prefixes = dict(zip(roles, placed))
    bodies = []
    for i, size in enumerate(BODY_LENGTHS):
        body = [chart[pair] for pair in prefixes.get(i, ())]
        while len(body) < size:
            value = rng.randrange(83)
            if not body or body[-1] != value:
                body.append(value)
        assert all(g != h for g, h in zip(body, body[1:]))
        bodies.append(tuple(body))
    return tuple(bodies), roles, chart


def shuffle_lines(rng):
    fixed = {"ONE", "IN", "THE"}
    words = {}
    transformed = []
    for line in LINES:
        items = []
        for word in re.findall("[A-Z]+", unicodedata.normalize("NFC", line).upper()):
            if word not in words:
                if word in fixed:
                    words[word] = word
                else:
                    chars = list(word)
                    rng.shuffle(chars)
                    words[word] = "".join(chars)
            items.append(words[word])
        transformed.append("".join(items))
    return tuple(transformed)


def run():
    start = time.perf_counter()
    lines = tuple(map(letters, LINES))
    plant_rng = random.Random(166001)
    plants = []
    for law in LAWS:
        for injective in (True, False):
            for _ in range(4):
                packet, roles, chart = plant(lines, law, injective, plant_rng)
                plan = incidence_crib(lines, law)
                a, b, c = roles
                a_pairs = plan.training + plan.fourth + plan.music_attached
                b_pairs = plan.training + plan.fourth
                c_pairs = plan.music_separate
                for position, pair_stream in ((a, a_pairs), (b, b_pairs), (c, c_pairs)):
                    assert tuple(chart[pair] for pair in pair_stream) == packet[position][:len(pair_stream)]
                target = replay(plan, packet, roles)
                menu = count_menu(lines, packet)
                plants.append({
                    "law": law, "injective_plant": injective, "roles": [BODY_NAMES[i] for i in roles],
                    "true_full": target.full, "true_counts": list(map(len, target.hits)),
                    "true_floors": target.floors,
                    "qualified": target.full == (True, injective) and target.floors,
                    "exact_crib_cells": len(a_pairs) + len(b_pairs) + len(c_pairs),
                    "menu": menu,
                })

    eyes = bodies_from_csv()
    independently_read = bodies_from_physical_rows()
    assert eyes == independently_read
    assert tuple(map(len, eyes)) == BODY_LENGTHS
    eye = count_menu(lines, eyes, independently_read)
    null_rng = random.Random(166002)
    nulls = [shuffle_lines(null_rng) for _ in range(199)]
    null_maxima = [count_menu(shuffle, eyes, independently_read)["maximum"] for shuffle in nulls]

    def tail(score):
        return (1 + sum(value >= score for value in null_maxima)) / (1 + len(null_maxima))

    eye["observed_maximum_tail"] = tail(eye["maximum"])
    for law_result in eye["by_law"].values():
        for row in law_result["compatible"]:
            row["max_count_tail"] = tail(row["score"])
            row["lead"] = row["floors"] and row["max_count_tail"] <= 0.05

    receipt = {
        "normalized_lines": lines, "body_lengths": BODY_LENGTHS,
        "physical_body_values_replayed": sum(BODY_LENGTHS),
        "layouts_per_law_per_packet": len(ROLES),
        "incidence_layouts_replayed": len(ROLES) * len(LAWS) * (1 + len(plants) + len(nulls)),
        "plant_seed": 166001, "plants": plants, "eye": eye,
        "null_seed": 166002, "distinct_null_texts": len(set(nulls)), "null_maxima": null_maxima,
        "wall_seconds": time.perf_counter() - start,
    }
    (RESULT_DIR / "primary.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: receipt[key] for key in
                      ("eye", "incidence_layouts_replayed", "distinct_null_texts", "wall_seconds")}, indent=2))


if __name__ == "__main__":
    run()
