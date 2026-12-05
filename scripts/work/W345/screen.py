#!/usr/bin/env python3
"""Score W345's fixed cross-opening cribs using sealed training charts."""

import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import random
import re
import subprocess
from time import perf_counter
import unicodedata

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
CSV = ROOT / "data/derived/trigrams.csv"
OUT = ROOT / "results/work/W345"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LABELS = tuple(label for label in range(83) if label != 66)
QUOTE = (
    "munasen alainen puoli",
    "alaiseksi maaemäksi",
    "munasen yläinen puoli",
    "yläiseksi taivahaksi",
)
ARMS = ("exact", "collapsed")
ASSIGNMENTS = ("earth-east", "earth-west")
PLACEMENTS = ("contiguous", "next-row")
MENU = tuple(product(ARMS, ASSIGNMENTS, PLACEMENTS))
N_SHUFFLES = 399


@dataclass(frozen=True)
class Panel:
    values: tuple
    # Positions use the W095 body index (66 at 0). -1 is the discarded raw cell.
    row_starts: tuple


@dataclass(frozen=True)
class Span:
    panel: str
    role: str
    start: int
    words: tuple

    @property
    def text(self):
        return "".join(self.words)


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def canonical_bytes(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def digest(raw):
    return sha256(raw).hexdigest()


def write(name, value):
    path = OUT / name
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def source_text(raw):
    lines = [line.strip() for line in raw.decode("utf-8-sig").splitlines()]
    first, last = (lines.index(title) for title in ("Ensimmäinen runo", "Toinen runo"))
    matches = [
        i for i in range(first + 1, last - 3)
        if tuple(line.rstrip(",;") for line in lines[i:i + 4]) == QUOTE
    ]
    assert len(matches) == 1
    i = matches[0]
    words = []
    for line in lines[i:i + 4]:
        upper = unicodedata.normalize("NFC", unicodedata.normalize("NFC", line).upper())
        words.append(tuple(re.findall(r"[^\W\d_]+", upper)))
    assert tuple(map(len, words)) == (3, 2, 3, 2)
    assert all(word.isalpha() for line in words for word in line)
    return tuple(words), tuple(range(i + 1, i + 5))


def normal_form(words, arm):
    if arm == "exact":
        return words
    assert arm == "collapsed"
    return tuple(
        tuple("".join(letter for letter, _ in groupby(word)) for word in line) for line in words
    )


def csv_panels(raw):
    rows = {name: [] for name in NAMES}
    for record in csv.DictReader(raw.decode().splitlines()):
        panel = rows[record["message"]]
        index, pair, label = (int(record[field]) for field in ("index", "row_pair", "value"))
        digits = record["digits_base5"]
        assert index == len(panel) and len(digits) == 3 and label == int(digits, 5)
        panel.append((pair, label))
    panels = {}
    for name, cells in rows.items():
        assert cells[0][0] == 0 and cells[1] == (0, 66)
        starts = tuple(i - 1 for i, (pair, _) in enumerate(cells)
                       if i == 0 or pair != cells[i - 1][0])
        assert all(cells[pos + 1][0] == i for i, pos in enumerate(starts))
        panels[name] = Panel(tuple(label for _, label in cells[1:]), starts)
    return panels


def spans(panels, words, assignment, placement, *, crosses=False):
    if assignment == "earth-east":
        east, west = 0, 2
    else:
        assert assignment == "earth-west"
        east, west = 2, 0
    records = []
    for names, index in ((NAMES[::2], east), (NAMES[1::2], west)):
        head = Span(names[0], "train", 1, words[index])
        records.append(head)
        stop = head.start + len(head.text)
        tail_start = stop
        if placement == "next-row":
            tail_start = next((p for p in panels[head.panel].row_starts if p >= stop), -1)
        elif placement != "contiguous":
            raise ValueError(placement)
        tail_index = (2 - index if crosses else index) + 1
        records.append(Span(names[0], "continuation", tail_start, words[tail_index]))
        records.extend(Span(name, "held_head", 1, words[index]) for name in names[1:3])
    return tuple(records)


def glyphs(panels, span):
    values = panels[span.panel].values
    stop = span.start + len(span.text)
    return values[span.start:stop] if span.start >= 1 and stop <= len(values) else None


def add_pairs(chart, inverse, text, tape):
    for letter, glyph in zip(text, tape):
        if chart.get(letter, glyph) != glyph or inverse.get(glyph, letter) != letter:
            return False
        chart[letter] = glyph
        inverse[glyph] = letter
    return True


def train(panels, words):
    charts = {}
    for arm, assignment in product(ARMS, ASSIGNMENTS):
        chart, inverse = {}, {}
        heads = spans(panels, normal_form(words, arm), assignment, "contiguous")[::4]
        for head in heads:
            tape = glyphs(panels, head)
            if tape is None or not add_pairs(chart, inverse, head.text, tape):
                chart = None
                break
        charts[(arm, assignment)] = chart
    return charts


def serialize_seal(charts):
    snapshot = [{"arm": arm, "assignment": assignment, "chart": chart}
                for (arm, assignment), chart in charts.items()]
    return {"charts": snapshot, "sha256": digest(canonical_bytes(snapshot))}


def score(panels, words, charts):
    records = []
    for arm, assignment, placement in MENU:
        layout = spans(panels, normal_form(words, arm), assignment, placement)
        tape = tuple(glyphs(panels, span) for span in layout)
        chart = charts[(arm, assignment)]
        fits = all(part is not None for part in tape)
        held = []
        joint = False
        if fits and chart is not None:
            extension = chart.copy()
            inverse = {glyph: letter for letter, glyph in chart.items()}
            joint = all(add_pairs(extension, inverse, span.text, symbols)
                        for span, symbols in zip(layout, tape))
            for span, symbols in zip(layout, tape):
                if span.role == "train":
                    continue
                predictions = [[span.start + i, letter, chart[letter], symbol]
                               for i, (letter, symbol) in enumerate(zip(span.text, symbols))
                               if letter in chart]
                correct = sum(expected == actual for _, _, expected, actual in predictions)
                adjective_exact = None
                if span.role == "held_head":
                    a = len(span.words[0])
                    b = a + len(span.words[1])
                    adjective_exact = all(chart.get(span.text[i]) == symbols[i] for i in range(a, b))
                held.append({"panel": span.panel, "role": span.role, "correct": correct,
                             "predictions": predictions, "adjective_exact": adjective_exact})
            if joint:
                for span, symbols in zip(layout, tape):
                    assert tuple(extension[letter] for letter in span.text) == symbols
                    assert "".join(inverse[glyph] for glyph in symbols) == span.text
        qualifies = joint and all(
            row["correct"] == len(row["predictions"]) and
            (row["correct"] >= 6 if row["role"] == "continuation" else row["adjective_exact"])
            for row in held
        )
        records.append({
            "setting": [arm, assignment, placement],
            "spans": [{"panel": span.panel, "role": span.role, "start": span.start,
                       "text": span.text, "tape": symbols}
                      for span, symbols in zip(layout, tape)],
            "eligible": fits,
            "trained": chart is not None,
            "joint": joint,
            "held": held,
            "qualifies": qualifies,
        })
    return records


def shuffle(words):
    rng = random.Random(2026120534599)
    for _ in range(N_SHUFFLES):
        lines = list(words)
        for index in (1, 3):
            mixed = []
            for word in words[index]:
                letters = list(word)
                rng.shuffle(letters)
                assert sorted(word) == sorted(letters)
                mixed.append("".join(letters))
            lines[index] = tuple(mixed)
        yield tuple(lines)


def plant(words, i):
    rng = random.Random(2026120534500 + i)
    arm, assignment, placement = MENU[i % len(MENU)]
    normalized = normal_form(words, arm)
    blanks = {
        name: Panel((66,) + (None,) * (95 + j), (-1, 24 + j % 3, 50, 75))
        for j, name in enumerate(NAMES)
    }
    alphabet = sorted(set("".join(word for line in normalized for word in line)))
    chart = dict(zip(alphabet, rng.sample(LABELS, len(alphabet))))
    independent = dict(zip(alphabet, rng.sample(LABELS, len(alphabet))))
    crossed = i < 8 or (i >= 16 and i % 2 == 0)
    background = {
        name: [rng.sample(LABELS, 3) for _ in panel.values] for name, panel in blanks.items()
    }

    def encode(rival):
        cells = {name: list(panel.values) for name, panel in blanks.items()}
        for span in spans(blanks, normalized, assignment, placement, crosses=rival and crossed):
            reader = independent if rival and not crossed and span.panel.startswith("west") else chart
            for offset, letter in enumerate(span.text, span.start):
                assert cells[span.panel][offset] is None
                cells[span.panel][offset] = reader[letter]
        for name, values in cells.items():
            for j in range(1, len(values)):
                if values[j] is None:
                    forbidden = {values[j - 1]}
                    if j + 1 < len(values):
                        forbidden.add(values[j + 1])
                    values[j] = next(glyph for glyph in background[name][j] if glyph not in forbidden)
        return {name: Panel(tuple(values), blanks[name].row_starts) for name, values in cells.items()}

    return ("crossed" if crossed else "independent"), encode(False), encode(True)


def tally(records):
    return sum(row["qualifies"] for row in records)


def run():
    import replay

    t0, started = perf_counter(), utc()
    raw_source = SOURCE.read_bytes()
    words, line_numbers = source_text(raw_source)
    assert (words, line_numbers) == replay.source(raw_source)
    for arm in ARMS:
        assert normal_form(words, arm) == replay.normalize(words, arm)
    plant_rows = []
    for i in range(24):
        kind, positive, rival = plant(words, i)
        packet_row = {"i": i, "setting": MENU[i % len(MENU)], "rival_type": kind}
        for name, panels in (("positive", positive), ("rival", rival)):
            charts = train(panels, words)
            records = score(panels, words, charts)
            replay.compare(panels, words, charts, records)
            planted_row = records[i % len(MENU)]
            packet_row[name] = {
                "nominated": planted_row["qualifies"], "whole_menu": tally(records),
                "trained": planted_row["trained"], "joint": planted_row["joint"],
                "continuation_forecasts": [len(item["predictions"]) for item in planted_row["held"]
                                           if item["role"] == "continuation"],
            }
        plant_rows.append(packet_row)
    positives = sum(row["positive"]["nominated"] for row in plant_rows)
    false_calls = sum(row["rival"]["nominated"] for row in plant_rows)
    write("calibration.json", {"positives": positives, "false_calls": false_calls, "rows": plant_rows})
    if positives < 18 or false_calls > 2:
        raise SystemExit("Planted geometry qualification failed before Eye file access")
    calibrated_seconds = perf_counter() - t0

    csv_raw = CSV.read_bytes()
    panels = csv_panels(csv_raw)
    physical_raw = replay.PHYSICAL.read_bytes()
    physical = replay.physical_panels(physical_raw, csv_raw)
    assert panels.keys() == physical.keys()
    for name in panels:
        assert (panels[name].values, panels[name].row_starts) == physical[name]
    charts = train(panels, words)
    seal = serialize_seal(charts)
    write("chart_seal.json", seal)
    assert json.loads((OUT / "chart_seal.json").read_text()) == seal
    eye = score(panels, words, charts)
    replay.compare(panels, words, charts, eye)
    assert serialize_seal(charts) == seal

    scores = []
    eligible_counts = []
    for mixed, check in zip(shuffle(words), replay.source_nulls(words, N_SHUFFLES)):
        assert mixed == check
        records = score(panels, mixed, charts)
        replay.compare(panels, mixed, charts, records)
        scores.append(tally(records))
        eligible_counts.append(sum(row["eligible"] for row in records))
    assert len(scores) == N_SHUFFLES
    statistic = tally(eye)
    tail_numerator = 1 + sum(score >= statistic for score in scores)
    write("screen.json", {
        "started_utc": started, "finished_utc": utc(),
        "elapsed_seconds": perf_counter() - t0, "calibration_seconds": calibrated_seconds,
        "input_sha256": {str(path.relative_to(ROOT)): digest(raw) for path, raw in
                         ((SOURCE, raw_source), (CSV, csv_raw), (replay.PHYSICAL, physical_raw))},
        "source_line_numbers": line_numbers,
        "source_words": {arm: normal_form(words, arm) for arm in ARMS},
        "framing": {name: {"body_length_including_66": len(panel.values),
                           "row_pair_starts": panel.row_starts,
                           "post_66_adjacent_doubles": sum(a == b for a, b in
                                                         zip(panel.values[1:], panel.values[2:]))}
                    for name, panel in panels.items()},
        "chart_seal_sha256": seal["sha256"],
        "eye": eye, "statistic": statistic, "null_scores": scores, "null_eligible": eligible_counts,
        "tail_numerator": tail_numerator, "tail_denominator": N_SHUFFLES + 1,
    })
    print(json.dumps({"positives": positives, "false_calls": false_calls, "eye": statistic,
                      "tail": [tail_numerator, N_SHUFFLES + 1]}))


if __name__ == "__main__":
    run()
