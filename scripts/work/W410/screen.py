"""Finite two-crib census for W410. Run with Python -B from the repository root."""

import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path
from random import Random
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.corpus import NAMES
from scripts.work.W019.screen import no_double_shuffle
from scripts.work.W306.sampling import euler_reorder

OUT = ROOT / "results/work/W410"
CSV = ROOT / "data/derived/trigrams.csv"
PHYSICAL = ROOT / "data/derived/messages.json"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
SPLASH = "SPLASHSOUNDCOULDBEHEARDWHENAPPROACHING"
REALITY = "MIGHTAFFECTYOURREALITY"
WIDTHS = (2, 3, 4)
SEED = 20261203410
NULL_SEEDS = {"quote": SEED + 1, "histogram": SEED + 2, "euler": SEED + 3}
NULL_COUNT = 399
ARMS = ("literal", "pattern")
FORECAST_MIN = 8
PREFIX = 24


@dataclass(frozen=True)
class Panel:
    body: tuple
    starts: tuple


@dataclass(frozen=True)
class Block:
    panel: int
    start: int
    text: tuple
    slot: tuple


@dataclass(frozen=True)
class Profile:
    names: dict
    conflicts: tuple
    positions: dict


def load_csv():
    rows = {name: [] for name in NAMES}
    with CSV.open(encoding="utf-8", newline="") as handle:
        for record in csv.DictReader(handle):
            line = rows[record["message"]]
            index, pair, value = (int(record[key]) for key in ("index", "row_pair", "value"))
            digits, direction = record["digits_base5"], record["type"]
            assert index == len(line) and len(digits) == 3 and value == int(digits, 5)
            line.append((index, pair, direction, digits, value))
    packet = []
    for line in rows.values():
        native = tuple(i - 1 for i, pair, *_ in line if i > 1 and pair != line[i - 1][1])
        packet.append(Panel(tuple(row[-1] for row in line[1:]), (1,) + native))
    check_packet(packet)
    return tuple(packet), rows


def check_packet(packet):
    assert len(packet) == 9
    assert len({glyph for panel in packet for glyph in panel.body}) == 83
    assert all(panel.body[0] == 66 and no_doubles(panel.body) for panel in packet)


def no_doubles(tape):
    return all(a != b for a, b in zip(tape, tape[1:]))


def eligible(panel, size, free=False):
    if free:
        return range(1, len(panel.body) - size + 1)
    return tuple(start for start in panel.starts if start + size <= len(panel.body))


def blocks(packet, width, left, nletters, free=False):
    for index, panel in enumerate(packet):
        for start in eligible(panel, width + nletters, free):
            end = start + width + nletters
            if left:
                text, slot = panel.body[start : end - width], panel.body[end - width : end]
            else:
                slot, text = panel.body[start : start + width], panel.body[start + width : end]
            yield Block(index, start, text, slot)


def profile(wire, letters):
    origins, positions = {}, defaultdict(list)
    conflicts = []
    for i, (glyph, letter) in enumerate(zip(wire, letters)):
        first, named = origins.setdefault(glyph, (i, letter))
        if named != letter:
            conflicts.append((first, i))
        positions[glyph].append(i)
    return Profile({glyph: row[1] for glyph, row in origins.items()}, tuple(conflicts), positions)


def pattern(wire):
    names = {}
    return tuple(names.setdefault(glyph, len(names)) for glyph in wire)


def gap_arms(left, right):
    arms = []
    if left == right:
        arms.append("literal")
    if len(set(left)) < len(left) and pattern(left) == pattern(right):
        arms.append("pattern")
    return tuple(arms)


def compatible(bindings, slot_pairs):
    """Check only forced equality and supplied names; leave unnamed groups alone."""
    roots = {}

    def root(glyph):
        while glyph in roots:
            glyph = roots[glyph]
        return glyph

    for left, right in slot_pairs:
        for a, b in zip(left, right):
            first, second = root(a), root(b)
            if first != second:
                roots[second] = first
    names = {}
    return all(names.setdefault(root(glyph), letter) == letter for glyph, letter in bindings)


def forecast(head, tail):
    seen = head.names.keys() & tail.positions.keys()
    mask = tuple(sorted(index for glyph in seen for index in tail.positions[glyph]))
    return mask


def evaluate(left, right, head, tail, reality=REALITY):
    mask = forecast(head, tail)
    correct = () if head.conflicts else tuple(i for i in mask if head.names[right.text[i]] == reality[i])
    arms = gap_arms(left.slot, right.slot)
    if head.conflicts:
        phase = "splash_conflict"
    elif len(correct) != len(mask):
        phase = "wrong_forecast"
    elif tail.conflicts:
        phase = "reality_conflict"
    elif len(mask) < FORECAST_MIN:
        phase = "short_forecast"
    elif not arms:
        phase = "gap_shape"
    else:
        bindings = list(head.names.items()) + list(tail.names.items())
        phase = "hit" if compatible(bindings, [(left.slot, right.slot)]) else "gap_name"
    return phase, mask, correct, arms


def matching(edges):
    neighbors = [0] * len(PANELS)
    for left, right in edges:
        neighbors[left] |= 1 << right
        neighbors[right] |= 1 << left

    @lru_cache(None)
    def maximum(available):
        if not available:
            return 0
        first = available & -available
        without_first = available ^ first
        choices = without_first & neighbors[first.bit_length() - 1]
        best = maximum(without_first)
        while choices:
            second = choices & -choices
            choices ^= second
            best = max(best, 1 + maximum(without_first ^ second))
        return best

    return maximum((1 << len(PANELS)) - 1)


def witness_summary(left, right, mask):
    return {"splash": [PANELS[left.panel], left.start], "reality": [PANELS[right.panel], right.start],
            "forecast": mask, "left_slot": left.slot, "right_slot": right.slot}


def consistent_pair_of_pairs(hits, splash, reality, forbidden_slot_name=""):
    for (a, b, amask), (c, d, cmask) in combinations(hits, 2):
        if len({a.panel, b.panel, c.panel, d.panel}) < 4:
            continue
        bindings = list(zip(a.text + b.text + c.text + d.text, splash + reality + splash + reality))
        gap_glyphs = set(a.slot + b.slot + c.slot + d.slot)
        respects_slot_alphabet = all(
            name != forbidden_slot_name or glyph not in gap_glyphs for glyph, name in bindings
        )
        if respects_slot_alphabet and compatible(bindings, [(a.slot, b.slot), (c.slot, d.slot)]):
            return [witness_summary(a, b, amask), witness_summary(c, d, cmask)]
    return None


def scan(packet, splash=SPLASH, reality=REALITY, detail=False, free=False):
    settings, diagnostics = {}, {}
    for width in WIDTHS:
        left_windows = [(block, profile(block.text, splash))
                        for block in blocks(packet, width, True, len(splash), free)]
        right_windows = [(block, profile(block.text, reality))
                         for block in blocks(packet, width, False, len(reality), free)]
        hits = {arm: [] for arm in ARMS}
        phases = Counter()
        for left, head in left_windows:
            if head.conflicts and not detail:
                continue  # This unary contradiction rejects every pairing with this block.
            for right, tail in right_windows:
                if left.panel == right.panel:
                    continue
                if not detail and (tail.conflicts or not gap_arms(left.slot, right.slot)):
                    continue
                phase, mask, correct, arms = evaluate(left, right, head, tail, reality)
                if detail:
                    phases[phase] += 1
                if phase == "hit":
                    for arm in arms:
                        hits[arm].append((left, right, mask))
        for arm, found in hits.items():
            edges = {(left.panel, right.panel) for left, right, _ in found}
            setting = {"placements": len(found), "disjoint": matching(edges)}
            if detail:
                setting["same_chart_witness"] = consistent_pair_of_pairs(found, splash, reality)
                setting["hits"] = [witness_summary(*hit) for hit in found]
            settings[f"{arm}_{width}"] = setting
        if detail:
            diagnostics[width] = {
                "splash_count": len(left_windows), "reality_count": len(right_windows),
                "splash_compatible": [[PANELS[row.panel], row.start] for row, p in left_windows if not p.conflicts],
                "reality_compatible": [[PANELS[row.panel], row.start] for row, p in right_windows if not p.conflicts],
                "phases": dict(phases),
            }
    score = max(row["disjoint"] for row in settings.values())
    return {"score": score, "settings": settings, "windows": diagnostics}


def null_packets(packet, family, count=NULL_COUNT):
    seeds = Random(NULL_SEEDS[family])
    bodies = tuple(panel.body for panel in packet)
    for _ in range(count):
        seed = seeds.getrandbits(64)
        rng = Random(seed)
        if family == "quote":
            head, tail = list(SPLASH), list(REALITY)
            rng.shuffle(head)
            rng.shuffle(tail)
            yield seed, packet, "".join(head), "".join(tail), ()
            continue
        if family == "histogram":
            matched, attempts = no_double_shuffle([list(body) for body in bodies], seed)
        else:
            matched = [euler_reorder(body, rng, protected=PREFIX) for body in bodies]
            attempts = ()
        surrogate = tuple(Panel(tuple(body), panel.starts) for body, panel in zip(matched, packet))
        yield seed, surrogate, SPLASH, REALITY, attempts


def audit_null(original, surrogate, splash, reality, family):
    assert Counter(splash) == Counter(SPLASH)
    assert Counter(reality) == Counter(REALITY)
    for before, after in zip(original, surrogate):
        assert before.starts == after.starts
        a, b = before.body, after.body
        assert a[:PREFIX] == b[:PREFIX] and Counter(a) == Counter(b) and no_doubles(b)
        if family == "euler":
            assert a[PREFIX] == b[PREFIX] and a[-1] == b[-1]
            assert Counter(zip(a, a[1:])) == Counter(zip(b, b[1:]))


def write_json(name, data):
    with (OUT / name).open("w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")


def main():
    from controls import run_controls
    from replay import audit_carriers

    start = perf_counter()
    packet, csv_rows = load_csv()
    row_lengths = audit_carriers(packet, csv_rows)
    controls = run_controls(packet, row_lengths)
    eye = scan(packet, detail=True)
    nulls = {}
    for family in NULL_SEEDS:
        scores, max_attempts, unchanged = [], 0, 0
        for _, surrogate, splash, reality, attempts in null_packets(packet, family):
            audit_null(packet, surrogate, splash, reality, family)
            unchanged += sum(a.body == b.body for a, b in zip(packet, surrogate))
            max_attempts = max((max_attempts, *attempts))
            scores.append(scan(surrogate, splash, reality)["score"])
        tail = 1 + sum(value >= eye["score"] for value in scores)
        nulls[family] = {"seed": NULL_SEEDS[family], "scores": dict(Counter(scores)),
                         "tail_numerator": tail, "tail_denominator": NULL_COUNT + 1,
                         "unchanged_bodies": unchanged, "max_attempts": max_attempts}
    receipt = {"lengths": [len(panel.body) for panel in packet],
               "body_starts": [panel.starts for panel in packet],
               "controls": controls, "eye": eye, "nulls": nulls, "seconds": perf_counter() - start}
    write_json("primary.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("eye", "nulls", "seconds")}, indent=2))


if __name__ == "__main__":
    main()
