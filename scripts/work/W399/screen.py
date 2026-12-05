"""Frozen W399 paired literal crib census and its synthetic controls."""

from __future__ import annotations

import csv
import hashlib
import json
import random
import unicodedata
from collections import Counter
from itertools import combinations
from pathlib import Path
from time import perf_counter
from typing import NamedTuple

from scripts import corpus

ROOT = corpus.ROOT
OUT = ROOT / "results/work/W399"
GENERATED = ROOT / "generated/work_W399"
SOURCE = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
ATLAS = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
CSV = ROOT / "data/derived/trigrams.csv"
PANELS = dict(zip(corpus.NAMES, "E1 W1 E2 W2 E3 W3 E4 W4 E5".split()))
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
STEM = "SATASILMÄ"
ORDERS = ("matched", "crossed")
LAWS = ("common", "shift")
RANKS = 83


class Placement(NamedTuple):
    passage: str
    reverse: int
    order: str
    legs: tuple

    @property
    def key(self):
        return self.passage, self.reverse, self.order


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def letters(text):
    return "".join(c for c in unicodedata.normalize("NFC", text).upper() if c in ALPHABET)


def read_quotes():
    printed = SOURCE.read_text(encoding="utf-8").splitlines()
    if (printed[12529].strip(), printed[21762].strip()) != ("Kuudeskolmatta runo", "Kahdeksasviidettä runo"):
        raise ValueError("Runo headings differ from the frozen source")
    exact = ("satasilmälle maolle", "satasilmä saa'akseni", "tuhatkieli-käärmehelle", "kalan kurjan tappajaksi")
    quoted = tuple(printed[i - 1].strip().rstrip(",.") for i in (13162, 21777, 13163, 21778))
    if quoted != exact:
        raise ValueError("Printed couplets differ from the frozen source")
    text = tuple(map(letters, quoted))
    if any(not head.startswith(STEM) for head in text[:2]):
        raise ValueError("Frozen stem is not a shared prefix")
    return text


def read_csv():
    values = {panel: [] for panel in PANELS.values()}
    with CSV.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            panel = values[PANELS[row["message"]]]
            if int(row["index"]) != len(panel):
                raise ValueError("Nonconsecutive CSV indices")
            panel.append(int(row["value"]))
    if any(panel[1] != 66 for panel in values.values()):
        raise ValueError("The atlas-framed bodies must start with 66")
    bodies = {name: panel[1:] for name, panel in values.items()}
    if sum(map(len, bodies.values())) != 1027 or set.union(*(set(panel) for panel in bodies.values())) != set(range(RANKS)):
        raise ValueError("Unexpected body count or glyph ranks")
    return bodies


def read_atlas():
    rows = json.loads(ATLAS.read_text(encoding="utf-8"))["rows"]
    if [row["id"] for row in rows] != [f"P{i:02}" for i in range(1, 19)]:
        raise ValueError("Unexpected atlas IDs")
    return {row["id"]: tuple((panel, *interval) for panel, interval in zip(row["bodies"], row["coordinates"]))
            for row in rows}


def placements(atlas):
    for passage, legs in atlas.items():
        for reverse in (0, 1):
            for order in ORDERS:
                yield Placement(passage, reverse, order, legs[::-1] if reverse else legs)


def split_quotes(quotes, order):
    heads, tails = quotes[:2], quotes[2:]
    return heads, tails if order == "matched" else tails[::-1]


def exposed(place, heads, tails):
    return tuple((panel, start, start + len(head) + len(tail))
                 for (panel, start, _), head, tail in zip(place.legs, heads, tails))


def disjoint(left, right):
    return all(a != b or a_stop <= b_start or b_stop <= a_start
               for a, a_start, a_stop in left for b, b_start, b_stop in right)


def extend_chart(cells, forward, inverse):
    for index, (letter, rank) in enumerate(cells):
        if forward.get(letter, rank) != rank or inverse.get(rank, letter) != letter:
            return index, letter, rank, forward.get(letter), inverse.get(rank)
        forward[letter] = rank
        inverse[rank] = letter
    return None


def test_placement(place, quotes, bodies):
    heads, tails = split_quotes(quotes, place.order)
    spans = exposed(place, heads, tails)
    record = {"key": place.key, "spans": spans}
    if any(not 0 <= start < stop <= len(bodies[panel]) for panel, start, stop in spans):
        return dict(record, stage="boundary")
    snake, net = (bodies[panel][start:stop] for panel, start, stop in spans)
    delta = (net[0] - snake[0]) % RANKS
    aligned = snake, [(value - delta) % RANKS for value in net]
    stem_equal = [left == right for left, right in zip(aligned[0][:len(STEM)], aligned[1][:len(STEM)])]
    record.update(delta=delta, stem_equal=stem_equal)
    if not all(stem_equal):
        return dict(record, stage="stem")
    forward, inverse = {}, {}
    training = [(letter, rank) for tape, head in zip(aligned, heads) for letter, rank in zip(head, tape)]
    conflict = extend_chart(training, forward, inverse)
    if conflict is not None:
        return dict(record, stage="teacher", conflict=conflict)
    holdout = [list(zip(tail, tape[len(head):])) for tape, head, tail in zip(aligned, heads, tails)]
    correct = [sum(forward.get(letter) == rank for letter, rank in leg) for leg in holdout]
    opportunities = [sum(letter in forward for letter, _ in leg) for leg in holdout]
    record.update(correct=correct, opportunities=opportunities)
    conflict = extend_chart(holdout[0] + holdout[1], forward, inverse)
    if conflict is not None:
        return dict(record, stage="continuation", conflict=conflict)
    encoded = [[(forward[letter] + leg_shift) % RANKS for letter in head + tail]
               for head, tail, leg_shift in zip(heads, tails, (0, delta))]
    if encoded != [snake, net]:
        raise ValueError("Completed chart failed to re-encrypt both literal spans")
    stage = "hit" if min(correct) >= 5 else "fit_below_transfer"
    return dict(record, stage=stage, chart=forward)


def packet_summary(rows):
    scores = {}
    for order in ORDERS:
        for law in LAWS:
            hits = [row for row in rows if row["key"][2] == order and row["stage"] == "hit"
                    and (law == "shift" or row["delta"] == 0)]
            pair = next(([left["key"], right["key"]] for left, right in combinations(hits, 2)
                         if disjoint(left["spans"], right["spans"])), None)
            scores[f"{order}/{law}"] = {"score": 2 if pair else int(bool(hits)),
                                        "hits": [row["key"] for row in hits], "pair": pair}
    return scores


def menu_score(summary):
    return max(arm["score"] for arm in summary.values())


def relabel(text, groups, rng):
    table = {}
    for group in groups:
        group = sorted(group)
        values = group.copy()
        rng.shuffle(values)
        table.update(zip(group, values))
    return "".join(table.get(letter, letter) for letter in text)


def shuffle_tail(tail, taught, rng):
    return relabel(tail, (set(tail) & taught, set(tail) - taught), rng)


def source_null(quotes, rng):
    taught = set(quotes[0] + quotes[1])
    heads = tuple(relabel(head, (set(head) - set(STEM),), rng) for head in quotes[:2])
    return heads + tuple(shuffle_tail(tail, taught, rng) for tail in quotes[2:])


def alternate_tail(tail, taught, rng):
    alternate = shuffle_tail(tail, taught, rng)
    first = next(i for i, letter in enumerate(tail) if letter in taught)
    if alternate[first] == tail[first]:
        a = alternate[first]
        b = next(letter for letter in alternate if letter in taught and letter != a)
        alternate = alternate.translate(str.maketrans(a + b, b + a))
    return alternate, first


def make_controls(quotes, atlas, lengths):
    menu = tuple(placements(atlas))
    cohorts = ((24, 39920261205, True), (6, 39920261206, False))
    for count, seed, positive in cohorts:
        rng = random.Random(seed)
        for order in ORDERS:
            heads, tails = split_quotes(quotes, order)
            spans = {place: exposed(place, heads, tails) for place in menu if place.order == order}
            eligible = [place for place, legs in spans.items()
                        if all(stop <= lengths[panel] for panel, _, stop in legs)]
            for law in LAWS:
                for ordinal in range(count):
                    # Cycle directions independently of which physical starts survive clipping.
                    direction = ordinal % 2
                    choices = [place for place in eligible if place.reverse == direction
                               and any(disjoint(spans[place], spans[other]) for other in eligible)]
                    first = choices[(ordinal // 2) % len(choices)]
                    second = rng.choice([place for place in eligible if disjoint(spans[first], spans[place])])
                    bodies = {panel: [rng.randrange(RANKS) for _ in range(length)] for panel, length in lengths.items()}
                    truth = []
                    for place in (first, second):
                        chart = dict(zip(ALPHABET, rng.sample(range(RANKS), len(ALPHABET))))
                        delta = 0 if law == "common" else rng.randrange(1, RANKS)
                        used_tails, changed_sites = tails, ()
                        if not positive:
                            taught = set(heads[0] + heads[1])
                            used_tails, changed_sites = zip(*(alternate_tail(tail, taught, rng) for tail in tails))
                        for (panel, start, stop), head, tail, leg_shift in zip(spans[place], heads, used_tails, (0, delta)):
                            bodies[panel][start:stop] = [(chart[letter] + leg_shift) % RANKS for letter in head + tail]
                        truth.append({"key": place.key, "chart": chart, "delta": delta,
                                      "tails": used_tails, "changed_sites": changed_sites})
                    rows = [test_placement(place, quotes, bodies) for place in menu]
                    primary = {row["key"]: row for row in rows}
                    summary = packet_summary(rows)
                    expected_stage = "hit" if positive else "continuation"
                    if any(primary[item["key"]]["stage"] != expected_stage for item in truth):
                        raise ValueError(f"Synthetic control failed: {positive}, {order}, {law}, {ordinal}")
                    if positive and summary[f"{order}/{law}"]["score"] != 2:
                        raise ValueError("Synthetic replication was not detected")
                    yield {"positive": positive, "order": order, "law": law, "ordinal": ordinal,
                           "truth": truth, "bodies": bodies, "summary": summary}


def main():
    start = perf_counter()
    quotes, atlas, bodies = read_quotes(), read_atlas(), read_csv()
    menu = tuple(placements(atlas))
    controls = list(make_controls(quotes, atlas, {panel: len(body) for panel, body in bodies.items()}))
    controls_path = GENERATED / "controls.json"
    write_json(controls_path, controls)
    rng = random.Random(3992253)
    nulls = []
    for _ in range(399):
        decoy = source_null(quotes, rng)
        rows = [test_placement(place, decoy, bodies) for place in menu]
        nulls.append({"quotes": decoy, "score": menu_score(packet_summary(rows)),
                      "stages": dict(Counter(row["stage"] for row in rows))})
    rows = [test_placement(place, quotes, bodies) for place in menu]
    summary = packet_summary(rows)
    matched_score = max(summary[f"matched/{law}"]["score"] for law in LAWS)
    compact = {"quotes": quotes, "checksums": {"atlas": digest(ATLAS), "csv": digest(CSV), "source": digest(SOURCE),
                                              "generated_controls": digest(controls_path)},
               "rows": rows, "summary": summary, "nulls": nulls,
               "matched_inclusive_tail_numerator": 1 + sum(null["score"] >= matched_score for null in nulls),
               "matched_inclusive_tail_denominator": 400,
               "control_scores": {"matched_plants": dict(Counter(menu_score(case["summary"]) for case in controls
                                                                  if case["positive"])),
                                  "unrelated_tails": dict(Counter(menu_score(case["summary"]) for case in controls
                                                                  if not case["positive"]))},
               "runtime_seconds": perf_counter() - start}
    write_json(OUT / "PRIMARY.json", compact)
    print(json.dumps({"eye_stages_anchored": dict(Counter(row["stage"] for row in rows)),
                      "control_scores": compact["control_scores"], "tail": compact["matched_inclusive_tail_numerator"],
                      "runtime_seconds": compact["runtime_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
