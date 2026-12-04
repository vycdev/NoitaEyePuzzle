"""Screen the fixed W284 row-start crib with local injective charts."""

import csv
import hashlib
import json
import random
import sys
from collections import Counter
from dataclasses import dataclass
from itertools import chain, cycle, groupby, islice
from pathlib import Path
from string import ascii_uppercase

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CSV_PATH = ROOT / "data/derived/trigrams.csv"
RESULTS = ROOT / "results/work/W284"
MODELS = ("single", "orientation")
SPANS = ("HEREIMSAFEIAMSAFE", "ILEFTTHEOTHERSBEHIND", "ANDIHAVELOCKEDMYRESEARCH")
WIDTHS = tuple(map(len, SPANS))
TRAIN_END = sum(WIDTHS[:2])
PLANT_SEED = 28401
SHUFFLE_SEED = 28402
SHUFFLES = 199
SAFE = frozenset(range(6, 10)) | frozenset(range(13, 17))

# Reuse the earlier screen's corpus order and first forward/reverse contradiction.
sys.path.insert(0, str(HERE.parent))
from W042.screen import NAMES, first_conflict  # noqa: E402


@dataclass(frozen=True)
class Layout:
    panel: str
    pair: int
    skip: int
    starts: tuple
    capacities: tuple

    @property
    def label(self):
        return f"{self.panel}/{self.pair}/{self.skip}"

    def coordinates(self, mode):
        starts = self.starts
        if mode == "packed":
            first = starts[0]
            starts = (first, first + WIDTHS[0], first + TRAIN_END)
        return tuple(chain.from_iterable(range(start, start + width)
                                         for start, width in zip(starts, WIDTHS)))


def load_csv():
    panels = {name: [] for name in NAMES}
    with CSV_PATH.open(newline="") as stream:
        for rec in csv.DictReader(stream):
            name = rec["message"][0].upper() + rec["message"][-1]
            index, pair, value = (int(rec[field]) for field in ("index", "row_pair", "value"))
            orientation, digits = rec["type"], rec["digits_base5"]
            assert index == len(panels[name]) and int(digits, 5) == value
            panels[name].append((pair, orientation, digits, value))
    assert all(len(cells) >= 2 and cells[1][3] == 66 for cells in panels.values())
    return panels


def build_menu(panels):
    proposed = []
    for name, cells in panels.items():
        pairs = [(pair, tuple(indices)) for pair, indices in
                 groupby(range(len(cells)), key=lambda index: cells[index][0])]
        for first in range(len(pairs) - 2):
            triple = pairs[first:first + 3]
            assert [pair for pair, _ in triple] == list(range(first, first + 3))
            for skip in ((0, 1) if first == 0 else (0,)):
                starts = (triple[0][1][0] + skip, triple[1][1][0], triple[2][1][0])
                caps = (len(triple[0][1]) - skip, len(triple[1][1]), len(triple[2][1]))
                proposed.append(Layout(name, first, skip, starts, caps))
    row = [layout for layout in proposed
           if all(capacity >= width for capacity, width in zip(layout.capacities, WIDTHS))]
    packed = [layout for layout in proposed
              if layout.starts[0] + sum(WIDTHS) <= len(panels[layout.panel])]
    assert len({(layout.panel, layout.starts[0]) for layout in packed}) == len(packed)
    return proposed, {"row": row, "packed": packed}


def chart_conflict(letters, glyphs, slots):
    conflicts = []
    for slot in sorted(set(slots)):
        indices = [index for index, value in enumerate(slots) if value == slot]
        conflict = first_conflict([letters[index] for index in indices],
                                  [glyphs[index] for index in indices])
        if conflict is not None:
            left, right = (indices[index] for index in conflict["indices"])
            conflicts.append((right, left))
    if not conflicts:
        return None
    right, left = min(conflicts)
    return [left, right]


def score(spans, slots, training, withheld):
    letters = "".join(spans)
    train_slots = slots[:TRAIN_END]
    train_letters = letters[:TRAIN_END]
    held_letters = letters[TRAIN_END:]
    held_slots = slots[TRAIN_END:]
    train_conflict = chart_conflict(train_letters, training, train_slots)
    predictions = ()
    if train_conflict is None:
        training_chart = tuple(sorted(set(zip(train_slots, train_letters, training))))
        by_binding = {(slot, letter): glyph for slot, letter, glyph in training_chart}
        predictions = tuple(
            (index, slot, letter, by_binding[slot, letter])
            for index, (slot, letter) in enumerate(zip(held_slots, held_letters))
            if (slot, letter) in by_binding
        )
    suffix = withheld()
    full = training + suffix
    full_conflict = train_conflict or chart_conflict(letters, full, slots)
    observed_forecasts = [[index, slot, letter, expected, suffix[index]]
                          for index, slot, letter, expected in predictions]
    bindings = len({(slot, letter) for _, slot, letter, _ in predictions})
    correct = sum(expected == suffix[index] for index, _, _, expected in predictions)
    if full_conflict is None:
        chart = dict(zip(zip(slots, letters), full))
        assert tuple(chart[key] for key in zip(slots, letters)) == full
    individual = []
    start = 0
    for width in WIDTHS:
        end = start + width
        individual.append(chart_conflict(letters[start:end], full[start:end], slots[start:end]))
        start = end
    return {
        "first_conflict": full_conflict,
        "train_exact": train_conflict is None,
        "full_exact": full_conflict is None,
        "span_conflicts": individual,
        "forecasts": observed_forecasts,
        "bindings": bindings,
        "correct": correct,
        "qualifies": full_conflict is None and len(predictions) >= 8 and bindings >= 4
                     and correct == len(predictions),
    }


def evaluate(panels, menu, values, spans=SPANS, grader=score):
    scores = {}
    for mode, layouts in menu.items():
        rows = {}
        for layout in layouts:
            indices = layout.coordinates(mode)
            body = values[layout.panel]
            cells = panels[layout.panel]
            training = tuple(body[index] for index in indices[:TRAIN_END])
            held_indices = indices[TRAIN_END:]

            def withheld():
                return tuple(body[index] for index in held_indices)

            for model in MODELS:
                slots = tuple(cells[index][1] if model == "orientation" else "all"
                              for index in indices)
                rows[f"{layout.label}/{model}"] = grader(spans, slots, training, withheld)
        scores[mode] = rows
    return scores


def random_values(panels, layout, model, rng):
    cells = panels[layout.panel]
    alphabet = rng.sample([value for value in range(83) if value != 66],
                          52 if model == "orientation" else 26)
    chart = dict(zip(ascii_uppercase, alphabet[:26]))
    charts = {"all": chart, "up": chart}
    if model == "orientation":
        charts["down"] = dict(zip(ascii_uppercase, alphabet[26:]))
    coords = layout.coordinates("row")
    planted = tuple(charts[cells[index][1] if model == "orientation" else "all"][letter]
                    for index, letter in zip(coords, "".join(SPANS)))
    fixed = dict(zip(coords, planted))
    positive = {}
    for name, source in panels.items():
        prescribed = {0: 66}
        if name == layout.panel:
            prescribed.update(fixed)
        stream = []
        for index in range(len(source)):
            if index in prescribed:
                stream.append(prescribed[index])
            else:
                previous = stream[-1]
                following = prescribed.get(index + 1)
                stream.append(rng.choice([value for value in range(83)
                                          if value not in (previous, following)]))
        positive[name] = tuple(stream)
    body = positive[layout.panel]
    assert tuple(body[index] for index in coords) == planted
    start = layout.starts[-1]
    stop = start + WIDTHS[-1]
    negative = dict(positive)
    negative[layout.panel] = body[:start] + (body[stop],) + body[start:stop] + body[stop + 1:]
    return positive, negative, charts


def plants(panels, menu):
    rng = random.Random(PLANT_SEED)
    eligible = [layout for layout in menu["row"]
                if layout.starts[0] != 0 and layout.capacities[-1] > WIDTHS[-1]]
    rng.shuffle(eligible)
    chosen = islice(cycle(eligible), 16)
    for number, layout in enumerate(chosen):
        model = MODELS[number // 8]
        positive, negative, chart = random_values(panels, layout, model, rng)
        yield number, layout, model, positive, negative, chart


def shuffled_spans():
    rng = random.Random(SHUFFLE_SEED)
    for _ in range(SHUFFLES):
        permuted = []
        for span_index, span in enumerate(SPANS):
            moves = [index for index in range(len(span)) if span_index != 0 or index not in SAFE]
            dest = list(span)
            letters = [span[index] for index in moves]
            rng.shuffle(letters)
            for index, letter in zip(moves, letters):
                dest[index] = letter
            permuted.append("".join(dest))
        assert list(map(Counter, permuted)) == list(map(Counter, SPANS))
        assert permuted[0][6:10] == permuted[0][13:17] == "SAFE"
        yield tuple(permuted)


def qualifying(scores):
    return {mode: [key for key, record in rows.items() if record["qualifies"]]
            for mode, rows in scores.items()}


def null_counts(scores):
    return {mode: {
        "train": sum(record["train_exact"] for record in rows.values()),
        "full": sum(record["full_exact"] for record in rows.values()),
        "qualifies": sum(record["qualifies"] for record in rows.values()),
    } for mode, rows in scores.items()}


def digest(score_records):
    return hashlib.sha256(json.dumps(score_records, sort_keys=True).encode()).hexdigest()


def write_receipt(filename, result):
    (RESULTS / filename).write_text(json.dumps(result, indent=2) + "\n")


def main():
    panels = load_csv()
    proposed, menu = build_menu(panels)
    values = {name: tuple(cell[3] for cell in body) for name, body in panels.items()}
    observed = evaluate(panels, menu, values)
    controls = []
    for number, layout, model, positive, negative, chart in plants(panels, menu):
        passing = evaluate(panels, menu, positive)
        displaced = evaluate(panels, menu, negative)
        key = f"{layout.label}/{model}"
        good = passing["row"][key]
        bad = displaced["row"][key]
        assert good["qualifies"] and bad["train_exact"] and not bad["full_exact"]
        assert 0 <= bad["correct"] < len(bad["forecasts"])
        assert not qualifying(displaced)["row"]
        assert all(candidate.startswith(layout.label + "/")
                   for candidate in qualifying(passing)["row"])
        controls.append({
            "number": number, "key": key, "chart": chart,
            "positive": good, "displaced": bad,
            "positive_qualifying": qualifying(passing), "displaced_qualifying": qualifying(displaced),
            "positive_digest": digest(passing), "displaced_digest": digest(displaced),
            "positive_adjacent_repeats": sum(a == b for body in positive.values()
                                             for a, b in zip(body, body[1:])),
            "displaced_adjacent_repeats": sum(a == b for body in negative.values()
                                              for a, b in zip(body, body[1:])),
        })
    assert len(controls) == 16
    draws = []
    for spans in shuffled_spans():
        scored = evaluate(panels, menu, values, spans)
        draws.append({"spans": spans, "counts": null_counts(scored), "digest": digest(scored)})
    tail = 1 + sum(draw["counts"]["row"]["qualifies"] >= len(qualifying(observed)["row"])
                   for draw in draws)
    receipt = {
        "spans": SPANS, "widths": WIDTHS, "seeds": [PLANT_SEED, SHUFFLE_SEED],
        "input_sha256": hashlib.sha256(CSV_PATH.read_bytes()).hexdigest(),
        "proposed": [layout.__dict__ for layout in proposed],
        "menus": {mode: [layout.label for layout in layouts] for mode, layouts in menu.items()},
        "eye": observed, "controls": controls, "shuffles": draws,
        "exact_width_count": sum(layout.capacities == WIDTHS for layout in proposed),
        "inclusive_tail": [tail, len(draws) + 1],
    }
    write_receipt("screen.json", receipt)
    print({"proposed": len(proposed), "eye": null_counts(observed),
           "exact_widths": receipt["exact_width_count"], "tail": receipt["inclusive_tail"]})


if __name__ == "__main__":
    main()
