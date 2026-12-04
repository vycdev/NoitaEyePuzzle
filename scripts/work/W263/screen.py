"""Evaluate the fixed two-line W263 crib menu and its qualifications."""

from __future__ import annotations

import csv
import json
import re
from collections import Counter
from dataclasses import dataclass
from itertools import permutations, product
from pathlib import Path
from random import Random
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W263"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
BOOK = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
SOURCE_NOTE = ROOT / "notes/gather/GATHER_2253.md"
PRINTED = {
    "A": (13154, "SATA SILMEÄ MAOLLA"),
    "B": (13156, "SILMÄT SEULAN SUURUHISET"),
    "C": (13162, "SATASILMÄLLE MAOLLE"),
}
ORDER = tuple(permutations(PRINTED, 2))
CHARTS = ("tagged", "stationary")
SPACING = ("compact", "spaced")
PANELS = {f"{letter}{number}": f"{name}{number}"
          for number in range(1, 6) for letter, name in [("E", "east"), ("W", "west")]
          if (letter, number) != ("W", 5)}


@dataclass(frozen=True)
class Placement:
    passage: str
    lines: tuple[str, str]
    spacing: str
    offset: int
    glyphs: tuple[int, ...] | None

    def label(self):
        return [self.passage, "".join(self.lines), self.spacing, self.offset]


def load_lines():
    source = BOOK.read_text(encoding="utf-8-sig").splitlines()
    gathering = next(row for row in SOURCE_NOTE.read_text(encoding="utf-8").splitlines()
                     if row.startswith("| F2253-22 |"))
    lines = {}
    for label, (number, expected) in PRINTED.items():
        words = re.findall(r"[A-ZÅÄÖ]+", source[number - 1].upper())
        if " ".join(words) != expected or expected not in gathering.upper():
            raise ValueError(f"Printed source and gathering receipt disagree on line {label}")
        lines[label] = tuple(words)
    return lines


def load_atlas():
    pattern = re.compile(r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)")
    atlas = {}
    for row in ATLAS.read_text(encoding="utf-8").splitlines():
        match = pattern.match(row)
        if match:
            p, left, a, b, right, c, d = match.groups()
            atlas[p] = ((left, int(a), int(b)), (right, int(c), int(d)))
    if list(atlas) != [f"P{i:02}" for i in range(1, 19)]:
        raise ValueError("Invalid atlas row order or count")
    return atlas


def load_csv():
    values = {key: [] for key in PANELS.values()}
    with (ROOT / "data/derived/trigrams.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            panel = values[row["message"]]
            glyph = int(row["value"])
            if len(panel) != int(row["index"]) or not 0 <= glyph < 83:
                raise ValueError("Out-of-order index or invalid glyph")
            if int(row["digits_base5"], 5) != glyph:
                raise ValueError("CSV value disagrees with base-five digits")
            panel.append(glyph)
    if [panel[1] for panel in values.values()] != [66] * 9:
        raise ValueError("Unexpected body framing")
    return values


def normalize(words, spacing):
    return (" " if spacing == "spaced" else "").join(words)


def double_locations(text):
    return tuple(i for i in range(1, len(text)) if text[i] == text[i - 1])


def tokens(text, chart):
    doubles = set(double_locations(text)) if chart == "tagged" else set()
    return tuple((character, int(i in doubles)) for i, character in enumerate(text))


def prepare(lines):
    return {(label, spacing, chart): tokens(normalize(words, spacing), chart)
            for label, words in lines.items() for spacing, chart in product(SPACING, CHARTS)}


def compile_menu(lines, atlas, bodies):
    for pair, legs in atlas.items():
        for panel, start, stop in legs:
            if not 0 <= start < stop <= len(bodies[panel]):
                raise ValueError(f"Bad body interval in {pair}")
        for labels, spacing, offset in product(ORDER, SPACING, range(4)):
            lengths = [len(normalize(lines[label], spacing)) for label in labels]
            glyphs = None
            if all(offset + size <= stop - start for size, (_, start, stop) in zip(lengths, legs)):
                glyphs = tuple(g for size, (leg, start, _) in zip(lengths, legs)
                               for g in bodies[leg][start + offset:start + offset + size])
            yield Placement(pair, labels, spacing, offset, glyphs)


def match(first, second, glyphs):
    """Return the earliest violated cell pair or the sealed transfer and legal inverse."""
    source = first + second
    split = len(first) + len(second) // 2
    if len(source) != len(glyphs):
        raise ValueError("Source and glyph spans differ")
    forward, inverse = {}, {}

    def bind(i):
        token, glyph = source[i], glyphs[i]
        forward_origin = forward.get(token)
        inverse_origin = inverse.get(glyph)
        conflicts = []
        if forward_origin is not None and glyphs[forward_origin] != glyph:
            conflicts.append(forward_origin)
        if inverse_origin is not None and source[inverse_origin] != token:
            conflicts.append(inverse_origin)
        if conflicts:
            return min(conflicts), i
        forward.setdefault(token, i)
        inverse.setdefault(glyph, i)
        return None

    for i in range(split):
        conflict = bind(i)
        if conflict:
            return conflict, 0, 0
    frozen = {token: glyphs[index] for token, index in forward.items()}
    predicted = [i for i in range(split, len(source)) if source[i] in frozen]
    for i in range(split, len(source)):
        conflict = bind(i)
        if conflict:
            return conflict, 0, 0

    if any(frozen[source[i]] != glyphs[i] for i in predicted):
        raise RuntimeError("A sealed prediction disagrees after a complete fit")
    rebuilt = tuple(glyphs[forward[token]] for token in source)
    decoded = tuple(source[inverse[glyph]] for glyph in glyphs)
    if rebuilt != glyphs or decoded != source:
        raise RuntimeError("Re-encryption or inverse replay failed")
    return None, len(predicted), len({source[i] for i in predicted})


def witness(index, first, second, glyphs, placement, atlas):
    is_second = index >= len(first)
    local = index - len(first) if is_second else index
    panel, start, _ = atlas[placement.passage][is_second]
    base, tag = (second if is_second else first)[local]
    return [panel, start + placement.offset + local, base, tag, glyphs[index]]


def evaluate(menu, prepared, atlas, records=None):
    max_score, counts = 0, {chart: Counter() for chart in CHARTS}
    for placement, chart in product(menu, CHARTS):
        row = {"cell": placement.label() + [chart]} if records is not None else None
        if placement.glyphs is None:
            status, score = "length", 0
        else:
            first, second = (prepared[label, placement.spacing, chart] for label in placement.lines)
            conflict, predicted, bindings = match(first, second, placement.glyphs)
            if conflict:
                status, score = "conflict", 0
                if row is not None:
                    row["first_conflict"] = [witness(index, first, second, placement.glyphs,
                                                     placement, atlas) for index in conflict]
                    row["flat_indices"] = conflict
            else:
                score = predicted if predicted >= 4 and bindings >= 2 else 0
                status = "hit" if score else "fit_below_transfer"
                if row is not None:
                    row.update(predicted=predicted, bindings=bindings, glyphs=placement.glyphs)
        counts[chart][status] += 1
        max_score = max(max_score, score)
        if row is not None:
            records.append({**row, "status": status, "score": score})
    return max_score, counts


def qualify(atlas, prepared):
    rng = Random(26320261204)
    domain = list(product("ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ", (0, 1)))
    passages = list(atlas)
    rows = []
    for offset, (order_index, labels) in product(range(4), enumerate(ORDER)):
        ordinal = len(rows)
        spacing = SPACING[(offset + order_index) % 2]
        first, second = (prepared[label, spacing, "tagged"] for label in labels)
        start = ordinal % len(passages)
        passage = next(passage for passage in passages[start:] + passages[:start]
                       if all(offset + len(part) <= end - begin
                              for part, (_, begin, end) in zip((first, second), atlas[passage])))
        source = first + second
        split = len(first) + len(second) // 2
        chart = dict(zip(domain, rng.sample(range(83), len(domain))))
        sequence = tuple(chart[token] for token in source)
        buffers = []
        for part, (_, start, end) in zip((first, second), atlas[passage]):
            buffer = rng.sample(range(83), end - start)
            buffer[offset:offset + len(part)] = [chart[token] for token in part]
            if len(buffer) != end - start:
                raise ValueError("Synthetic placement does not fit")
            buffers.append(buffer)
        extracted = tuple(glyph for buf, part in zip(buffers, (first, second))
                          for glyph in buf[offset:offset + len(part)])
        trained = set(source[:split])
        positive = match(first, second, extracted)
        if extracted != sequence or positive[0] or positive[1] < 4 or positive[2] < 2:
            raise RuntimeError(f"Supplied-chart control failed for {labels} at {offset}")
        site = next(i for i in range(split, len(source)) if source[i] in trained)
        if ordinal % 2:
            altered_glyph = min(chart[token] for token in trained - {source[site]})
        else:
            altered_glyph = min(set(range(83)) - set(chart.values()))
        mutated = sequence[:site] + (altered_glyph,) + sequence[site + 1:]
        negative = match(first, second, mutated)
        if negative[0] is None or negative[0][1] != site or mutated[:split] != sequence[:split]:
            raise RuntimeError(f"Mutation did not fail as designed at {site}")
        rows.append({"cell": [passage, "".join(labels), spacing, offset], "buffers": buffers,
                     "glyphs": sequence, "predicted": positive[1], "bindings": positive[2],
                     "mutated_site": site, "mutated_glyph": altered_glyph, "conflict": negative[0],
                     "chart": [[*token, chart[token]] for token in domain]})
    return rows


def scrambles(lines):
    rng = Random(2632253)
    masks = {label: [double_locations(normalize(words, spacing)) for spacing in SPACING]
             for label, words in lines.items()}
    for _ in range(199):
        draw, attempts = {}, {}
        for label, words in lines.items():
            for attempt in range(1, 100_001):
                trial = tuple("".join(rng.sample(word, len(word))) for word in words)
                if [double_locations(normalize(trial, spacing)) for spacing in SPACING] == masks[label]:
                    draw[label], attempts[label] = trial, attempt
                    break
            else:
                raise RuntimeError(f"Decoy resampling capped for {label}")
        yield draw, attempts


def write_json(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n",
                            encoding="utf-8")


def main():
    start = perf_counter()
    lines, atlas = load_lines(), load_atlas()
    prepared = prepare(lines)
    controls = qualify(atlas, prepared)
    decoys = list(scrambles(lines))
    raw = load_csv()
    menu = list(compile_menu(lines, atlas, {label: raw[key][1:] for label, key in PANELS.items()}))
    eye = []
    score, counts = evaluate(menu, prepared, atlas, eye)
    null_rows = []
    for drawn, attempts in decoys:
        maximum, null_counts = evaluate(menu, prepare(drawn), atlas)
        null_rows.append({"lines": drawn, "attempts": attempts, "maximum": maximum, "counts": null_counts})
    for row in eye:
        if row["score"]:
            row["tail"] = (1 + sum(item["maximum"] >= row["score"] for item in null_rows)) / 200
    summary = {"lines": lines, "coordinate_origin": "values[1:]", "placements": len(menu),
               "positive_controls": len(controls), "negative_controls": len(controls),
               "eye_counts": counts, "eye_maximum": score, "null_packets": len(null_rows),
               "tail_at_eye_maximum": (1 + sum(item["maximum"] >= score for item in null_rows)) / 200,
               "null_maxima": Counter(item["maximum"] for item in null_rows),
               "wall_seconds": perf_counter() - start}
    write_json("SCREEN.json", {"summary": summary, "rows": eye})
    write_json("CONTROLS.json", {"supplied_and_mutated": controls, "decoys": null_rows})
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
