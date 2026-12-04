#!/usr/bin/env python3
"""Screen the attested Genoese marginal note at registered Eye row starts."""

import csv
import hashlib
import json
import random
import re
import string
import sys
import time
from collections import Counter
from dataclasses import asdict, dataclass
from itertools import accumulate, combinations, groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles

CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
GATHER = ROOT / "notes/gather/GATHER_2266.md"
CHECK = ROOT / "notes/check/CHECK_2266.md"
OUTPUT = ROOT / "results/work/W302/primary.json"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LITERAL = ("FACTUM IN CHARTA", "ITEM FACTUM DE MANDATO", "CONSULIS CIVIUM ET FORITANORUM")
TEXT = tuple(part.replace(" ", "") for part in LITERAL)
LENGTHS = (14, 19, 27)
ARMS = ("continued", "three-line", "contiguous")
MODES = ("shared", "split")
RAW_START = 25
NULL_SEED = 2026120430222667
PLANT_SEED = 302226670
NULL_DRAWS = 199


@dataclass(frozen=True)
class Cell:
    pair: int
    direction: int
    digits: tuple
    glyph: int


@dataclass(frozen=True)
class Layout:
    panel: str
    arm: str
    starts: tuple

    def positions(self):
        return tuple(start + offset for start, n in zip(self.starts, LENGTHS)
                     for offset in range(n))


def physical_cells(rows):
    return tuple(
        Cell(t["row_pair"], int(t["type"] == "down"), tuple(t["digits"]), t["value"])
        for t in triangles(rows)
    )


def read_packets():
    stored = {name: [] for name in NAMES}
    with CSV.open(encoding="utf-8", newline="") as stream:
        for record in csv.DictReader(stream):
            cells = stored[record["message"]]
            assert int(record["index"]) == len(cells)
            direction = ("up", "down").index(record["type"])
            cells.append(Cell(int(record["row_pair"]), direction,
                              tuple(map(int, record["digits_base5"])), int(record["value"])))
    physical = json.loads(JSON.read_text(encoding="utf-8"))["messages"]
    main = {panel: tuple(stored[name]) for panel, name in zip(PANELS, NAMES)}
    audit = {panel: physical_cells(physical[name]["rows"]) for panel, name in zip(PANELS, NAMES)}
    assert main == audit
    for panel, name in zip(PANELS, NAMES):
        assert tuple(c.glyph for c in audit[panel]) == tuple(physical[name]["values"])
    return main, audit


def registered_layouts(panels):
    layouts = []
    geometry = {}
    a, b, c = LENGTHS
    for panel, cells in panels.items():
        widths = tuple(sum(1 for _ in row) for _, row in groupby(cells, lambda cell: cell.pair))
        starts = (0,) + tuple(accumulate(widths))
        rows = []
        for pair, (start, width) in enumerate(zip(starts, widths)):
            if start < RAW_START:
                continue
            next_width = widths[pair + 1] if pair + 1 < len(widths) else 0
            third_width = widths[pair + 2] if pair + 2 < len(widths) else 0
            next_start = start + width
            third_start = next_start + next_width
            allowed = []
            if width >= a:
                if next_width and next_start + b + c <= len(cells):
                    layouts.append(Layout(panel, "continued", (start, next_start, next_start + b)))
                    allowed.append("continued")
                if next_width >= b and third_width >= c:
                    layouts.append(Layout(panel, "three-line", (start, next_start, third_start)))
                    allowed.append("three-line")
                if start + a + b + c <= len(cells):
                    layouts.append(Layout(panel, "contiguous", (start, start + a, start + a + b)))
                    allowed.append("contiguous")
            rows.append({"pair": pair, "raw_start": start, "widths": (width, next_width, third_width),
                         "room_after_next_start": len(cells) - next_start,
                         "allowed": allowed,
                         "middle_fits_pair": next_width >= b})
        geometry[panel] = {"all_raw_starts": starts[:-1], "widths": widths, "eligible_starts": rows}
    return layouts, geometry


def audit_layouts(panels):
    layouts = []
    for panel, cells in panels.items():
        firsts = [i for i, cell in enumerate(cells) if not i or cell.pair != cells[i - 1].pair]
        pair_ends = {start: end for start, end in zip(firsts, firsts[1:] + [len(cells)])}
        for row, start in enumerate(firsts):
            if start < RAW_START or pair_ends[start] < start + 14:
                continue
            if row + 1 < len(firsts):
                middle = firsts[row + 1]
                if middle + 19 + 27 <= len(cells):
                    layouts.append(Layout(panel, "continued", (start, middle, middle + 19)))
                if row + 2 < len(firsts):
                    last = firsts[row + 2]
                    if middle + 19 <= pair_ends[middle] and last + 27 <= pair_ends[last]:
                        layouts.append(Layout(panel, "three-line", (start, middle, last)))
            if start + 60 <= len(cells):
                layouts.append(Layout(panel, "contiguous", (start, start + 14, start + 33)))
    return layouts


def alignment(cells, positions, text, mode):
    return tuple(
        (cells[pos].direction if mode == "split" else 0, char, cells[pos].glyph)
        for pos, char in zip(positions, "".join(text))
    )


def extend(aligned, forward, inverse):
    for bank, char, glyph in aligned:
        if forward.setdefault((bank, char), glyph) != glyph:
            return False
        if inverse.setdefault((bank, glyph), char) != char:
            return False
    return True


def inspect(aligned, ordinals=None):
    ordinals = range(len(aligned)) if ordinals is None else ordinals
    train_length = sum(i < LENGTHS[0] for i in ordinals)
    train = aligned[:train_length]
    holdout = aligned[train_length:]
    forward, inverse = {}, {}
    if not extend(train, forward, inverse):
        return {"stage": "training_conflict"}
    forecasts = tuple(
        (i - LENGTHS[0], bank, char, forward[bank, char], glyph)
        for i, (bank, char, glyph) in zip(ordinals[train_length:], holdout) if (bank, char) in forward
    )
    correct = sum(predicted == actual for _, _, _, predicted, actual in forecasts)
    distinct = len({(bank, char) for _, bank, char, _, _ in forecasts})
    private = sum(not 4 <= i < 10 for i, *_ in forecasts)
    stage = "forecast_miss"
    if correct == len(forecasts):
        stage = "extension_conflict"
        if extend(holdout, forward, inverse):
            stage = "qualified" if len(forecasts) >= 6 and distinct >= 4 and private >= 3 else "below_floor"
            assert tuple(forward[bank, char] for bank, char, _ in aligned) == tuple(g for _, _, g in aligned)
            assert "".join(inverse[bank, glyph] for bank, _, glyph in aligned) == "".join(
                char for _, char, _ in aligned
            )
    return {"stage": stage, "forecasts": forecasts, "correct": correct,
            "bindings": distinct, "private": private}


def equivalent_partition(aligned):
    """A chart exists exactly when letter and glyph equality agree within each bank."""
    for (bank, char, glyph), (other_bank, other_char, other_glyph) in combinations(aligned, 2):
        if bank == other_bank and ((char == other_char) != (glyph == other_glyph)):
            return False
    return True


def audit_one(panel, layout, text, mode, observed):
    # Read each span independently through the physical packet and replay forecasts
    # directly from their first corresponding position in A.
    by_span = [
        [(cell.direction if mode == "split" else 0, letter, cell.glyph)
         for letter, cell in zip(span, panel[start:start + len(span)])]
        for start, span in zip(layout.starts, text)
    ]
    first, middle, last = by_span
    audit_alignment(first + middle + last, observed)


def audit_alignment(aligned, observed, ordinals=None):
    ordinals = range(len(aligned)) if ordinals is None else ordinals
    train_length = sum(i < LENGTHS[0] for i in ordinals)
    first, holdout = aligned[:train_length], aligned[train_length:]
    if not equivalent_partition(first):
        assert observed == {"stage": "training_conflict"}
        return
    predictions = []
    for i, (bank, char, glyph) in zip(ordinals[train_length:], holdout):
        for prior_bank, prior_char, expected in first:
            if bank == prior_bank and char == prior_char:
                predictions.append((i - LENGTHS[0], bank, char, expected, glyph))
                break
    correct = sum(p[3] == p[4] for p in predictions)
    distinct = len({p[1:3] for p in predictions})
    private = len([p for p in predictions if p[0] < 4 or p[0] > 9])
    exact = equivalent_partition(aligned)
    if correct < len(predictions):
        assert not exact
        stage = "forecast_miss"
    elif not exact:
        stage = "extension_conflict"
    elif len(predictions) >= 6 and distinct >= 4 and private >= 3:
        stage = "qualified"
    else:
        stage = "below_floor"
    assert observed == {"stage": stage, "forecasts": tuple(predictions), "correct": correct,
                        "bindings": distinct, "private": private}
    if exact:
        # Encode from first occurrence of each decoded letter in its own chart.
        for bank, char, glyph in aligned:
            assert next(item[2] for item in aligned if item[:2] == (bank, char)) == glyph


def run_menu(panels, audit_panels, layouts, text):
    stages = {arm: {mode: Counter() for mode in MODES} for arm in ARMS}
    qualifiers = {arm: set() for arm in ARMS}
    complete = []
    decisions = {}
    for layout in layouts:
        positions = layout.positions()
        for mode in MODES:
            cells = alignment(panels[layout.panel], positions, text, mode)
            result = inspect(cells)
            audit_one(audit_panels[layout.panel], layout, text, mode, result)
            decisions[layout, mode] = result
            stages[layout.arm][mode][result["stage"]] += 1
            if result["stage"] in ("qualified", "below_floor"):
                complete.append({**asdict(layout), "mode": mode, "text": text,
                                 "glyphs": tuple(cell[2] for cell in cells), **result})
            if result["stage"] == "qualified":
                qualifiers[layout.arm].add((layout.panel, layout.starts))
    return {arm: len(found) for arm, found in qualifiers.items()}, stages, complete, decisions


def shuffled_text(rng):
    output = []
    for text, held in zip(TEXT, (range(6), range(4, 10), ())):
        positions = [i for i in range(len(text)) if i not in held]
        letters = [text[i] for i in positions]
        rng.shuffle(letters)
        result = list(text)
        for i, char in zip(positions, letters):
            result[i] = char
        result = "".join(result)
        assert Counter(result) == Counter(text) and all(result[i] == text[i] for i in held)
        output.append(result)
    return tuple(output)


def render(values, widths):
    """Write each synthetic triangle as raw upper/lower orientation digits."""
    rows = []
    cursor = 0
    for width in widths:
        upper, lower = [], []
        for slot in range(width):
            a, tail = divmod(values[cursor], 25)
            b, c = divmod(tail, 5)
            if slot % 2:
                upper.append(c)
                lower.extend((b, a))
            else:
                upper.extend((a, b))
                lower.append(c)
            cursor += 1
        rows.extend((upper, lower))
    assert cursor == len(values)
    return rows


def synthetic_packet(values, widths):
    rows = render(values, widths)
    cells = tuple(Cell(pair, slot % 2, (glyph // 25, glyph // 5 % 5, glyph % 5), glyph)
                  for pair, width in enumerate(widths)
                  for slot, glyph in enumerate(values[sum(widths[:pair]):sum(widths[:pair]) + width]))
    physical = physical_cells(rows)
    assert cells == physical
    return {"plant": cells}, {"plant": physical}


def plant_values(positions, widths, mode, rng, letters=None):
    physical_dirs = tuple(slot % 2 for width in widths for slot in range(width))
    letters = "".join(TEXT) if letters is None else letters
    assert len(positions) == len(letters)
    placed = dict(zip(positions, letters))
    banks = {pos: physical_dirs[pos] if mode == "split" else 0 for pos in placed}
    while True:
        charts = [dict(zip(string.ascii_uppercase, rng.sample(range(83), 26)))
                  for _ in range(2 if mode == "split" else 1)]
        marked = {pos: charts[banks[pos]][char] for pos, char in placed.items()}
        has_double = any(marked.get(pos + 1) == glyph for pos, glyph in marked.items())
        accepts_shared = equivalent_partition(tuple((0, char, marked[pos]) for pos, char in placed.items()))
        if not has_double and (mode == "shared" or not accepts_shared):
            break
    unused = sorted(set(range(83)) - {glyph for chart in charts for glyph in chart.values()})
    values = []
    for pos in range(sum(widths)):
        if pos in marked:
            values.append(marked[pos])
        else:
            legal_fillers = [glyph for glyph in unused if not values or glyph != values[-1]]
            values.append(rng.choice(legal_fillers))
    return values, charts, banks, placed


def wrong_tails(positions, values, charts, banks, placed):
    tail_positions = positions[-LENGTHS[2]:]
    training = {(banks[pos], placed[pos]) for pos in positions[:LENGTHS[0]]}
    tail_counts = Counter((banks[pos], placed[pos]) for pos in tail_positions)
    for bank, chart in enumerate(charts):
        eligible = [char for char in string.ascii_uppercase if (bank, char) in training]
        for left, right in combinations(eligible, 2):
            if not tail_counts[bank, left] == tail_counts[bank, right] > 0:
                continue
            swap = {chart[left]: chart[right], chart[right]: chart[left]}
            wrong = values.copy()
            for pos in tail_positions:
                if banks[pos] == bank:
                    wrong[pos] = swap.get(values[pos], values[pos])
            assert Counter(wrong) == Counter(values)
            assert all(wrong[pos] == values[pos] for pos in range(tail_positions[0]))
            assert equivalent_partition(tuple((banks[pos], placed[pos], wrong[pos]) for pos in tail_positions))
            yield (bank, left, right), wrong


def synthetic_control(case):
    arm, mode = ARMS[case // 2 % len(ARMS)], MODES[case % 2]
    rng = random.Random(PLANT_SEED + case)
    parity = case % 2
    widths = (26, 14 + parity, 20 + parity, 28 + parity, 27)
    starts = (26, 26 + widths[1], 26 + widths[1] + widths[2])
    if arm == "continued":
        starts = (starts[0], starts[1], starts[1] + LENGTHS[1])
    elif arm == "contiguous":
        starts = (26, 26 + LENGTHS[0], 26 + sum(LENGTHS[:2]))
    intended = Layout("plant", arm, starts)
    positions = intended.positions()
    values, charts, banks, placed = plant_values(positions, widths, mode, rng)
    swap, wrong = next(wrong_tails(positions, values, charts, banks, placed))
    receipt = {"case": case, "seed": PLANT_SEED + case, "layout": asdict(intended), "mode": mode,
               "row_widths": widths, "wrong_tail_swap": swap, "charts": charts}
    for variant, glyphs in (("positive", values), ("wrong_tail", wrong)):
        main, independent = synthetic_packet(glyphs, widths)
        layouts, _ = registered_layouts(main)
        assert layouts == audit_layouts(independent)
        counts, _, complete, decisions = run_menu(main, independent, layouts, TEXT)
        intended_result = decisions[intended, mode]
        assert intended_result["stage"] == ("qualified" if variant == "positive" else "forecast_miss")
        if variant == "positive":
            assert all(charts[banks[pos]][char] == glyphs[pos] for pos, char in placed.items())
        receipt[variant] = {"counts": counts, "intended": intended_result, "complete": complete,
                            "adjacent_doubles": sum(a == b for a, b in zip(glyphs, glyphs[1:]))}
    return receipt


def attest_source():
    gather_line = next(line for line in GATHER.read_text(encoding="utf-8").splitlines()
                       if line.startswith("| F2266-67 |"))
    check_line = next(line for line in CHECK.read_text(encoding="utf-8").splitlines()
                      if line.startswith("| F2266-67 |"))
    excerpt = re.search(r'"(factum in charta[^"]+)"', gather_line).group(1)
    compact = "".join(c for c in excerpt.upper() if c in string.ascii_uppercase)
    assert compact == "".join(TEXT)
    assert "left margin" in check_line and "document XXII (p. 54)" in check_line
    return {"excerpt": excerpt, "normalized": compact, "document": "XXII", "printed_page": 54,
            "pdf_page": 46, "register_location": "left margin, at the notula"}


def main():
    start = time.monotonic()
    assert tuple(map(len, TEXT)) == LENGTHS
    assert TEXT[0][:6] == TEXT[1][4:10] == "FACTUM"
    source = attest_source()
    controls = [synthetic_control(case) for case in range(16)]
    panels, physical = read_packets()
    layouts, geometry = registered_layouts(panels)
    assert layouts == audit_layouts(physical)
    counts, stages, complete, _ = run_menu(panels, physical, layouts, TEXT)
    rng = random.Random(NULL_SEED)
    null = [run_menu(panels, physical, layouts, shuffled_text(rng))[0] for _ in range(NULL_DRAWS)]
    null_max = [max(draw.values()) for draw in null]

    def tail(score):
        return 1 + sum(value >= score for value in null_max)

    paths = (CSV, JSON, GATHER, CHECK)
    receipt = {
        "text": TEXT,
        "source": source,
        "input_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                         for path in paths},
        "raw_cells_checked": sum(map(len, panels.values())),
        "geometry": geometry,
        "layouts": [asdict(layout) for layout in layouts],
        "counts": counts,
        "stages": stages,
        "complete_eye_candidates": complete,
        "null_seed": NULL_SEED,
        "null_counts": null,
        "tail_denominator": NULL_DRAWS + 1,
        "anchor_tail_numerator": tail(max(counts[arm] for arm in ("continued", "three-line"))),
        "contiguous_tail_numerator": tail(counts["contiguous"]),
        "controls": controls,
        "elapsed_seconds": time.monotonic() - start,
    }
    OUTPUT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("raw_cells_checked", "counts", "stages",
                     "anchor_tail_numerator", "contiguous_tail_numerator", "elapsed_seconds")}, indent=2))


if __name__ == "__main__":
    main()
