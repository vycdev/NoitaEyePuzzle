"""Check two fixed Celestial Ruby cribs under a chart trained on the first leg."""

import csv
import hashlib
import json
import random
import re
import sys
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from time import perf_counter

SCRIPTS = Path(__file__).resolve().parents[2]
ROOT = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))
from corpus import NAMES, triangles

ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
DATA = ROOT / "data/derived"
OUT = ROOT / "results/work/W347"
SHORT_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
FULL = ("THE KNOWLEDGE WHICH I DECLARE", "THE MOST SECRET CHAMBERS OF KNOWLEDGE")
LABELS = tuple(range(83))


def letters(text):
    return re.sub("[^A-Z]", "", text.upper())


def tokenize(text, width):
    normalized = letters(text)
    return tuple(normalized[i:i + width] for i in range(0, len(normalized), width))


@dataclass(frozen=True)
class Arm:
    name: str
    first: tuple
    second: tuple
    width: int

    @property
    def threshold(self):
        return 6 if self.width == 1 else 3


def source_arms():
    short = tuple(" ".join(text.split()[-2:]) for text in FULL)
    return [Arm(f"{name}-{kind}", *(tokenize(text, width) for text in pair), width)
            for name, pair in (("full", FULL), ("short", short))
            for width, kind in ((1, "letters"), (2, "digraphs"))]


@dataclass(frozen=True)
class Slice:
    panel: int
    start: int
    stop: int

    def take(self, bodies):
        return bodies[self.panel][self.start:self.stop]

    def cells(self):
        return {(self.panel, position) for position in range(self.start, self.stop)}

    def coordinates(self):
        return [SHORT_NAMES[self.panel], self.start, self.stop]


@dataclass(frozen=True)
class Placement:
    name: str
    first: Slice
    second: Slice
    within_core: bool

    def cells(self):
        return self.first.cells() | self.second.cells()


def atlas_rows():
    pattern = r"^\| (P\d\d) \| (\w+) \[(\d+),(\d+)\) / (\w+) \[(\d+),(\d+)\) \|"
    rows = []
    for match in re.finditer(pattern, ATLAS.read_text(encoding="utf-8"), re.M):
        name, left, begin, end, right, begin2, end2 = match.groups()
        size = int(end) - int(begin)
        assert size == int(end2) - int(begin2) > 0
        rows.append((name, (SHORT_NAMES.index(left), int(begin)),
                     (SHORT_NAMES.index(right), int(begin2)), size))
    assert [row[0] for row in rows] == [f"P{i:02}" for i in range(1, 19)]
    return rows


def menu(arm, atlas):
    first, second = len(arm.first), len(arm.second)
    placed = []
    for panel, length in enumerate(LENGTHS):
        if 1 + first + second <= length:
            placed.append(Placement(SHORT_NAMES[panel], Slice(panel, 1, 1 + first),
                                    Slice(panel, length - second, length), False))
    for name, left, right, size in atlas:
        for order, (a, x), (b, y) in (("LR", left, right), ("RL", right, left)):
            if x + first <= LENGTHS[a] and y + second <= LENGTHS[b]:
                placed.append(Placement(f"{name}-{order}", Slice(a, x, x + first),
                                        Slice(b, y, y + second), max(first, second) <= size))
    assert len({(place.first, place.second) for place in placed}) == len(placed)
    return placed


def read_eyes():
    """Use JSON values as primary and verify every cell via CSV and physical rows."""
    geometry = json.loads((DATA / "messages.json").read_text(encoding="utf-8"))["messages"]
    csv_records = {name: [] for name in NAMES}
    with (DATA / "trigrams.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            records = csv_records[row["message"]]
            assert int(row["index"]) == len(records)
            records.append((int(row["row_pair"]), row["type"], row["digits_base5"], int(row["value"])))
    from_json, from_csv = [], []
    for name, length in zip(NAMES, LENGTHS):
        message = geometry[name]
        cells = triangles(message["rows"])
        assert cells == message["trigrams"]
        physical = [(cell["row_pair"], cell["type"], "".join(map(str, cell["digits"])), cell["value"])
                    for cell in cells]
        assert csv_records[name] == physical
        json_values = tuple(message["values"])
        assert len(json_values) == length + 1 and json_values[1] == 66
        from_json.append(json_values[1:])
        from_csv.append(tuple(row[3] for row in csv_records[name][1:]))
    assert from_json == from_csv
    assert len({glyph for body in from_json for glyph in body}) == 83
    assert all(all(a != b for a, b in zip(body, body[1:])) for body in from_json)
    return from_json, from_csv


def teach(tokens, glyphs, forward, inverse, first_occurrence, first_glyph, offset):
    """Extend partial inverse maps or return the first conflicting position pair."""
    for index, (token, glyph) in enumerate(zip(tokens, glyphs), offset):
        if token in forward and forward[token] != glyph:
            return ["split", first_occurrence[token], index]
        if glyph in inverse and inverse[glyph] != token:
            return ["merge", first_glyph[glyph], index]
        forward[token] = glyph
        inverse[glyph] = token
        first_occurrence.setdefault(token, index)
        first_glyph.setdefault(glyph, index)
    return None


def checked_pair(arm, left, right):
    a, b = arm.first, arm.second
    assert len(a) == len(left) and len(b) == len(right)
    forward, inverse, first_occurrence, first_glyph = {}, {}, {}, {}
    training_failure = teach(a, left, forward, inverse, first_occurrence, first_glyph, 0)
    if training_failure is not None:
        return None, training_failure, False
    matches = tuple(j for j, token in enumerate(b) if token in forward and forward[token] == right[j])
    failure = teach(b, right, forward, inverse, first_occurrence, first_glyph, len(a))
    if failure is not None:
        return matches, failure, False
    assert tuple(forward[token] for token in a + b) == left + right
    assert tuple(inverse[glyph] for glyph in left + right) == a + b
    return matches, None, len(matches) >= arm.threshold


def first_indices(sequence):
    """Independent canonical labels, represented by first occurrence indices."""
    return tuple(sequence.index(value) for value in sequence)


def independent_pair(arm, left, right):
    a, b = arm.first, arm.second
    source = first_indices(a + b)
    cipher = first_indices(left + right)
    train = len(a)
    matches = None
    if source[:train] == cipher[:train]:
        matches = tuple(i for i, index in enumerate(source[train:]) if index < train and left[index] == right[i])
    if source != cipher:
        return matches, False, False
    # Replay via a canonical position lookup, independent of the forward/inverse tables.
    assert tuple((left + right)[position] for position in source) == left + right
    assert tuple((a + b)[position] for position in cipher) == a + b
    return matches, True, len(matches) >= arm.threshold


def verified_pair(arm, primary, replay):
    matches, witness, call = checked_pair(arm, *primary)
    other = independent_pair(arm, *replay)
    assert (matches, witness is None, call) == other
    if witness:
        kind, first, second = witness
        tokens, glyphs = arm.first + arm.second, replay[0] + replay[1]
        assert (tokens[first] == tokens[second], glyphs[first] == glyphs[second]) == (
            (True, False) if kind == "split" else (False, True))
    return matches, witness, call


def stage_opportunities(arm):
    seen = set(arm.first)
    positions = [i for i, token in enumerate(arm.second) if token in seen]
    offset = sum(map(len, arm.second)) - len("KNOWLEDGE")
    starts = [sum(map(len, arm.second[:i])) for i in range(len(arm.second))]
    return {
        "positions": positions,
        "distinct_tokens": sorted({arm.second[i] for i in positions}),
        "within_knowledge": [i for i in positions if starts[i] >= offset],
        "boundary_crossing": [i for i in positions if starts[i] < offset < starts[i] + len(arm.second[i])],
        "all_knowledge_cells": [i for i, start in enumerate(starts) if start >= offset],
    }


def drawn_chart(tokens, rng):
    unique = tuple(dict.fromkeys(tokens))
    return dict(zip(unique, rng.sample(LABELS, len(unique))))


def carrier(place, left, right, rng):
    bodies = [[66] + [None] * (length - 1) for length in LENGTHS]
    for slab, values in ((place.first, left), (place.second, right)):
        bodies[slab.panel][slab.start:slab.stop] = values
    for body in bodies:
        previous = None
        for i, glyph in enumerate(body):
            if glyph is None:
                next_glyph = body[i + 1] if i + 1 < len(body) else None
                choices = [value for value in LABELS if value not in (previous, next_glyph)]
                body[i] = rng.choice(choices)
            assert body[i] != previous
            previous = body[i]
    # Add and cut the external frame separately from the registered body coordinates.
    raw = [(0, *body) for body in bodies]
    a, b = place.first, place.second
    replay = (raw[a.panel][a.start + 1:a.stop + 1], raw[b.panel][b.start + 1:b.stop + 1])
    body_view = [tuple(body) for body in bodies]
    assert a.take(body_view) == left and b.take(body_view) == right
    return (a.take(body_view), b.take(body_view)), replay


def qualify(arms, menus):
    rng = random.Random("W347:plants:v1")
    results = {}
    for arm in arms:
        names = {place.name: place for place in menus[arm.name]}
        pos_calls, neg_calls = 0, 0
        rows = []
        opportunities = stage_opportunities(arm)
        for i in range(24):
            if i % 2 == 0:
                name = SHORT_NAMES[i % 9]
            else:
                half = i // 2
                name = f"P{half + 1:02}-" + ("RL" if half % 2 else "LR")
            place = names[name]
            mapping = drawn_chart(arm.first + arm.second, rng)
            while place.first.start == 1 and mapping[arm.first[0]] == 66:
                mapping = drawn_chart(arm.first + arm.second, rng)
            left = tuple(mapping[token] for token in arm.first)
            right = tuple(mapping[token] for token in arm.second)
            positive = verified_pair(arm, *carrier(place, left, right, rng))
            assert positive[1] is None
            pos_calls += positive[2]
            if i < 12:
                bad = drawn_chart(arm.second, rng)
                negative_right = tuple(bad[token] for token in arm.second)
                kind, replaced = "independent", None
            else:
                terminal_matches = opportunities["within_knowledge"]
                replaced = terminal_matches[-1] if terminal_matches else len(right) - 1
                fresh = rng.choice([glyph for glyph in LABELS if glyph not in mapping.values()])
                negative_right = right[:replaced] + (fresh,) + right[replaced + 1:]
                kind = "tail edit"
            negative = verified_pair(arm, *carrier(place, left, negative_right, rng))
            neg_calls += negative[2]
            rows.append({"site": name, "negative": kind, "edited_position": replaced,
                         "positive_call": positive[2], "negative_call": negative[2],
                         "negative_exact": negative[1] is None, "negative_conflict": negative[1]})
        results[arm.name] = {"positive_calls": pos_calls, "negative_calls": neg_calls,
                             "calibrated": pos_calls >= 18 and neg_calls <= 2, "rows": rows}
    return results


def interval_disjoint(left, right):
    return left.panel != right.panel or left.stop <= right.start or right.stop <= left.start


def menu_score(calls):
    primary = int(bool(calls))
    if any(not a.cells() & b.cells() for a, b in combinations(calls, 2)):
        primary = 2
    replay = int(bool(calls))
    for a, b in combinations(calls, 2):
        if all(interval_disjoint(left, right) for left in (a.first, a.second) for right in (b.first, b.second)):
            replay = 2
            break
    assert primary == replay
    return primary


def check_menu(arms, menus, eyes, csv_eyes, details):
    scores, receipts = {}, {}
    for arm in arms:
        calls, rows = [], []
        for place in menus[arm.name]:
            slices = (place.first, place.second)
            a = tuple(slab.take(eyes) for slab in slices)
            b = tuple(slab.take(csv_eyes) for slab in slices)
            matches, witness, call = verified_pair(arm, a, b)
            if call:
                calls.append(place)
            if details:
                rows.append({"placement": place.name, "first": place.first.coordinates(),
                             "second": place.second.coordinates(), "atlas_core": place.within_core,
                             "first_self": first_indices(arm.first) == first_indices(b[0]),
                             "second_self": first_indices(arm.second) == first_indices(b[1]),
                             "prediction_matches": matches, "witness": witness, "call": call,
                             "glyphs": b})
        scores[arm.name] = menu_score(calls)
        if details:
            distinct_panels = [[a.name, b.name] for a, b in combinations(calls, 2)
                               if {a.first.panel, a.second.panel}.isdisjoint((b.first.panel, b.second.panel))]
            receipts[arm.name] = {"opportunities": stage_opportunities(arm),
                                  "score": scores[arm.name], "panel_disjoint": distinct_panels, "rows": rows}
    return scores, receipts


def shuffled(tokens, width, rng):
    single = tokens[-1:] if len(tokens[-1]) < width else ()
    prefix = list(tokens[:-1] if single else tokens)
    rng.shuffle(prefix)
    result = (*prefix, *single)
    assert Counter(result) == Counter(tokens)
    return result


def saved_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(start_utc):
    tick = perf_counter()
    arms = source_arms()
    atlas = atlas_rows()
    menus = {arm.name: menu(arm, atlas) for arm in arms}
    plants = qualify(arms, menus)
    for arm in arms:
        enough = len(stage_opportunities(arm)["positions"]) >= arm.threshold
        assert plants[arm.name]["calibrated"] == enough
    eyes, replay = read_eyes()
    scores, receipts = check_menu(arms, menus, eyes, replay, details=True)
    observed = max(scores.values())
    rng = random.Random("W347:source:v1")
    nulls = []
    for _ in range(399):
        packet = [Arm(arm.name, shuffled(arm.first, arm.width, rng),
                      shuffled(arm.second, arm.width, rng), arm.width) for arm in arms]
        null_scores, _ = check_menu(packet, menus, eyes, replay, details=False)
        nulls.append(null_scores)
    at_least = sum(max(scores.values()) >= observed for scores in nulls)
    result = {
        "started_utc": start_utc, "wall_seconds": perf_counter() - tick,
        "inputs": {str(path.relative_to(ROOT)): saved_hash(path) for path in
                   (ATLAS, DATA / "messages.json", DATA / "trigrams.csv", Path(__file__).resolve())},
        "sources": FULL,
        "arm_tokens": {arm.name: [arm.first, arm.second] for arm in arms},
        "plants": plants, "eye": receipts, "eye_score": observed,
        "eligible_placements": sum(map(len, menus.values())),
        "null_scores": nulls, "null_at_least_eye": at_least, "inclusive_tail": (1 + at_least) / 400,
        "physical_raw_cells": sum(LENGTHS) + len(LENGTHS),
    }
    OUT.joinpath("screen.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("eye_score", "eligible_placements", "inclusive_tail", "wall_seconds")}))


if __name__ == "__main__":
    main(sys.argv[1])
