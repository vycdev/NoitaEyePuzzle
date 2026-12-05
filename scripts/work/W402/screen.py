"""W402 fixed-source native seam charts, with independent physical and equality replay."""

import csv
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, combinations, groupby
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles

DATA = ROOT / "data" / "derived"
OUT = ROOT / "results" / "work" / "W402"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
DIAL = tuple(range(83))
SHIFTS = (0, 1)


def pairwise(items):
    return zip(items, items[1:])


def letters(text):
    return re.sub("[^A-Z]", "", text.upper())


FIRST = letters("IT IS NEITHER RELIGIOUS NOR WISE")
SECOND = letters("TO JUDGE THAT OF WHICH YOU KNOW NOTHING")
PHOTO = letters("IT IS NEITHER WISE NOR")
TERMINAL = 7


@dataclass(frozen=True, order=True)
class Site:
    panel: int
    join: int
    seam: int
    left_gap: int
    right_gap: int
    left_start: int
    left_stop: int
    right_start: int
    right_stop: int
    inside: bool

    @property
    def gap(self):
        return self.left_gap + self.right_gap

    def take(self, carrier):
        body = carrier[self.panel]
        return body[self.left_start:self.left_stop], body[self.right_start:self.right_stop]

    def intervals(self):
        return (self.left_start, self.left_stop), (self.right_start, self.right_stop)

    def occupied(self):
        return {(self.panel, position) for start, stop in self.intervals() for position in range(start, stop)}

    def record(self):
        return {"panel": PANELS[self.panel], "join": self.join + 1, "seam": self.seam,
                "gap_split": [self.left_gap, self.right_gap], "spans": self.intervals(),
                "whole_rows": self.inside, "after_66": self.left_start >= 2}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_inputs():
    """Take chart labels from JSON, replay all CSV records directly from raw physical rows."""
    messages = json.loads((DATA / "messages.json").read_text(encoding="utf-8"))["messages"]
    csv_panels = {name: [] for name in NAMES}
    with (DATA / "trigrams.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            csv_panels[row["message"]].append((int(row["index"]), int(row["row_pair"]), row["type"],
                                               row["digits_base5"], int(row["value"])))

    primary_values, csv_values, tags, lengths = [], [], [], []
    for index, name in enumerate(NAMES):
        message = messages[name]
        assert message["engine_id"] == index
        raw = triangles(message["rows"])
        physical = [(cell["index"], cell["row_pair"], cell["type"], "".join(map(str, cell["digits"])), cell["value"])
                    for cell in raw]
        assert raw == message["trigrams"]
        assert physical == csv_panels[name]
        primary_values.append(tuple(message["values"]))
        csv_values.append(tuple(row[4] for row in csv_panels[name]))
        tags.append(tuple(cell["row_pair"] for cell in message["trigrams"]))
        lengths.append(tuple((len(top) + len(bottom)) // 3
                             for top, bottom in zip(message["rows"][::2], message["rows"][1::2])))
        assert sum(lengths[-1]) == len(primary_values[-1])
    assert primary_values == csv_values
    assert {label for body in primary_values for label in body} == set(DIAL)
    assert all(body[1] == 66 for body in primary_values)
    return primary_values, csv_values, tags, lengths


def all_sites(tags, left_width, right_width, max_gap=3):
    """Primary placement construction through the ordered JSON row-pair tags."""
    sites = []
    for panel, row_tags in enumerate(tags):
        widths = [sum(1 for _ in group) for _, group in groupby(row_tags)]
        boundaries = (0, *accumulate(widths))
        for join, seam in enumerate(boundaries[1:-1]):
            for gap in range(max_gap + 1):
                for left_gap in range(gap + 1):
                    right_gap = gap - left_gap
                    left_stop, right_start = seam - left_gap, seam + right_gap
                    left_start, right_stop = left_stop - left_width, right_start + right_width
                    if not (0 <= left_start and right_stop <= len(row_tags)):
                        continue
                    if row_tags[left_stop - 1] != join or row_tags[right_start] != join + 1:
                        continue
                    inside = row_tags[left_start] == join and row_tags[right_stop - 1] == join + 1
                    sites.append(Site(panel, join, seam, left_gap, right_gap,
                                      left_start, left_stop, right_start, right_stop, inside))
    assert len(set(sites)) == len(sites)
    return sorted(sites, key=lambda site: (site.gap, site))


def physical_sites(lengths, left_width, right_width, max_gap=3):
    """Independent geometry via raw physical row lengths and extremal cells."""
    sites = []
    for panel, row_widths in enumerate(lengths):
        for row in range(len(row_widths) - 1):
            row_start = sum(row_widths[:row])
            next_start = sum(row_widths[:row + 1])
            next_end = sum(row_widths[:row + 2])
            for left_end in range(max(row_start, next_start - 1 - max_gap), next_start):
                for right_start in range(next_start, min(next_end, next_start + 1 + max_gap)):
                    gap = right_start - left_end - 1
                    left_start = left_end + 1 - left_width
                    right_stop = right_start + right_width
                    if gap > max_gap or left_start < 0 or right_stop > sum(row_widths):
                        continue
                    sites.append(Site(panel, row, next_start, next_start - left_end - 1,
                                      right_start - next_start, left_start, left_end + 1,
                                      right_start, right_stop, left_start >= row_start and right_stop <= next_end))
    return sorted(sites, key=lambda site: (site.gap, site))


def registered_sites(sites):
    menu = []
    exposure = []
    for gap in range(4):
        at_gap = [site for site in sites if site.gap == gap]
        whole = [site for site in at_gap if site.inside]
        first_two = [site for site in at_gap if site.join < 2]
        active = whole or first_two
        exposure.append({"gap": gap, "whole_rows": len(whole), "first_two": len(first_two),
                         "all_joins": len(at_gap), "active": len(active),
                         "after_66": sum(site.left_start >= 2 for site in active),
                         "arm": "whole-rows" if whole else "first-two-overhang"})
        menu.extend(active)
    return menu, exposure


def teach(source, observed, forward=None, inverse=None):
    """Join two partial functions, with a positional proof of the first conflict."""
    forward = {} if forward is None else forward.copy()
    inverse = {} if inverse is None else inverse.copy()
    assert len(source) == len(observed)
    for position, (letter, glyph) in enumerate(zip(source, observed)):
        if letter in forward and forward[letter] != glyph:
            return None, None, ["split", position, letter, forward[letter], glyph]
        if glyph in inverse and inverse[glyph] != letter:
            return None, None, ["merge", position, glyph, inverse[glyph], letter]
        forward[letter] = glyph
        inverse[glyph] = letter
    return forward, inverse, None


def undo_shift(observed, shift):
    return tuple((glyph - shift) % len(DIAL) for glyph in observed)


def predictions(source, known):
    return tuple(i for i, letter in enumerate(source) if letter in known)


def equality_pairs(sequence):
    classes = defaultdict(list)
    for index, value in enumerate(sequence):
        classes[value].append(index)
    return frozenset(pair for members in classes.values() for pair in combinations(members, 2))


def count_terminal(positions, width):
    return sum(i >= width - TERMINAL for i in positions)


def check(first, second, left, right, shift, minimum=8):
    right_base = undo_shift(right, shift)
    eligible = predictions(second, set(first))
    forward, inverse, left_conflict = teach(first, left)
    _, _, right_conflict = teach(second, right_base)
    matched, joint_conflict, call = (), None, False
    if forward is not None:
        matched = tuple(i for i in eligible if forward[second[i]] == right_base[i])
        joined, reverse, joint_conflict = teach(second, right_base, forward, inverse)
        if joined is not None:
            assert tuple(joined[letter] for letter in first) == tuple(left)
            assert tuple((joined[letter] + shift) % len(DIAL) for letter in second) == tuple(right)
            assert "".join(reverse[glyph] for glyph in left) == first
            assert "".join(reverse[glyph] for glyph in right_base) == second
            call = len(matched) >= minimum and len(matched) == len(eligible) and count_terminal(matched, len(second)) > 0
    return (left_conflict, right_conflict, joint_conflict, matched, call)


def replay(first, second, left, right, shift, minimum=8):
    """The equality relation of the corrected labels must equal the source relation."""
    right_base = tuple((glyph + 83 - shift) % 83 for glyph in right)
    left_valid = equality_pairs(first) == equality_pairs(left)
    right_valid = equality_pairs(second) == equality_pairs(right)
    if not left_valid:
        return left_valid, right_valid, False, (), False
    matched = tuple(i for i, letter in enumerate(second) if any(
        letter == earlier and right_base[i] == left[j] for j, earlier in enumerate(first)))
    complete = equality_pairs(first + second) == equality_pairs(tuple(left) + right_base)
    known = sum(letter in first for letter in second)
    call = complete and len(matched) == known and len(matched) >= minimum and any(
        i in matched for i in range(len(second) - TERMINAL, len(second)))
    return left_valid, right_valid, complete, matched, call


def agreement(result, independent):
    a, b, joint, matched, call = result
    assert (a is None, b is None, a is None and joint is None, matched, call) == independent


def score(calls):
    if any(a.panel != b.panel or all(x1 <= y0 or y1 <= x0
           for x0, x1 in a.intervals() for y0, y1 in b.intervals()) for a, b in combinations(calls, 2)):
        return 2
    return int(bool(calls))


def replay_score(calls):
    footprints = [site.occupied() for site in calls]
    return 2 if any(footprints[i].isdisjoint(footprints[j])
                    for i in range(len(footprints)) for j in range(i)) else int(bool(footprints))


def evaluate(first, second, menu, carrier, csv_carrier, details=False):
    modes = {shift: [] for shift in SHIFTS}
    independent_modes = {shift: [] for shift in SHIFTS}
    records = []
    for site in menu:
        left, right = site.take(carrier)
        replay_left, replay_right = site.take(csv_carrier)
        for shift in SHIFTS:
            result = check(first, second, left, right, shift)
            independent = replay(first, second, replay_left, replay_right, shift)
            agreement(result, independent)
            if result[-1]:
                modes[shift].append(site)
            if independent[-1]:
                independent_modes[shift].append(site)
            if details:
                before, after, joint, matched, call = result
                records.append({**site.record(), "shift": shift, "left_conflict": before,
                                "right_conflict": after, "joint_conflict": joint,
                                "held_out_matches_1based": [i + 1 for i in matched], "call": call})
    scores = [score(modes[shift]) for shift in SHIFTS]
    assert scores == [replay_score(independent_modes[shift]) for shift in SHIFTS]
    return max(scores), [len(modes[shift]) for shift in SHIFTS], records


def draw_chart(text, rng):
    labels = tuple(dict.fromkeys(text))
    return dict(zip(labels, rng.sample(DIAL, len(labels))))


def emit(text, chart, shift=0):
    return tuple((chart[cell] + shift) % len(DIAL) for cell in text)


def fill(length, site, left, right, rng):
    """Condition unused cells against their two neighbors without changing supplied spans."""
    values = [None] * length
    values[site.left_start:site.left_stop] = left
    values[site.right_start:site.right_stop] = right
    for i, value in enumerate(values):
        if value is None:
            before = values[i - 1] if i else None
            after = values[i + 1] if i + 1 < length else None
            values[i] = rng.choice([glyph for glyph in DIAL if glyph not in (before, after)])
    return tuple(values)


def random_right(width, rng):
    out = [rng.choice(DIAL)]
    for _ in range(1, width):
        out.append(rng.choice([glyph for glyph in DIAL if glyph != out[-1]]))
    return tuple(out)


def controls(menu, lengths):
    rng = random.Random("W402:primary-plants:v1")
    records = []
    for shift in SHIFTS:
        for index in range(12):
            options = [site for site in menu if site.gap == index % 4]
            site = options[(index // 4 + 3 * shift) % len(options)]
            chart = draw_chart(FIRST + SECOND, rng)
            left = emit(FIRST, chart)
            for kind in ("positive", "crossed", "first-only"):
                for attempt in range(10_000):
                    if kind == "positive":
                        right = emit(SECOND, chart, shift)
                    elif kind == "crossed":
                        right = emit(SECOND, draw_chart(SECOND, rng), shift)
                    else:
                        right = random_right(len(SECOND), rng)
                    if site.gap or left[-1] != right[0]:
                        break
                    if kind == "positive":
                        chart = draw_chart(FIRST + SECOND, rng)
                        left = emit(FIRST, chart)
                else:
                    raise RuntimeError("primary plant conditioning cap")
                packet = fill(sum(lengths[site.panel]), site, left, right, rng)
                read_left = packet[site.left_start:site.left_stop]
                read_right = packet[site.right_start:site.right_stop]
                assert read_left == left and read_right == right
                assert [i for i, (a, b) in enumerate(pairwise(packet)) if a == b] == [site.left_start + 10]
                result = check(FIRST, SECOND, read_left, read_right, shift)
                agreement(result, replay(FIRST, SECOND, read_left, read_right, shift))
                records.append({**site.record(), "shift": shift, "index": index, "control": kind,
                                "attempts": attempt + 1, "left_fit": result[0] is None,
                                "right_fit": result[1] is None, "call": result[-1],
                                "held_out_correct": len(result[3])})
    return records


def photo_diagnostic(menu, primary, replay_values, lengths):
    active = {(site.panel, site.seam, site.left_gap) for site in menu}
    inside = {(panel, seam, offset) for panel, widths in enumerate(lengths)
              for seam, width in zip(accumulate(widths[:-1]), widths[:-1])
              for offset in range(4) if width >= len(PHOTO) + offset}
    records = []
    for panel, seam, gap in sorted(active | inside):
        stop = seam - gap
        start = stop - len(PHOTO)
        observed = primary[panel][start:stop]
        assert start >= 0 and len(observed) == len(PHOTO)
        result = teach(PHOTO, observed)
        assert (result[2] is None) == (equality_pairs(PHOTO) == equality_pairs(replay_values[panel][start:stop]))
        records.append({"panel": PANELS[panel], "seam": seam, "left_gap": gap, "span": [start, stop],
                        "active_long_projection": (panel, seam, gap) in active,
                        "photo_inside_row": (panel, seam, gap) in inside, "conflict": result[2]})
    return records


def shuffled(text, rng):
    return "".join(rng.sample(text, len(text)))


def main(start_utc):
    started = perf_counter()
    primary, csv_carrier, tags, row_widths = read_inputs()
    sites = all_sites(tags, len(FIRST), len(SECOND))
    assert sites == physical_sites(row_widths, len(FIRST), len(SECOND))
    menu, exposure = registered_sites(sites)
    plant_records = controls(menu, row_widths)
    qualification = [{"shift": shift, **{kind: sum(row["call"] for row in plant_records
                     if row["shift"] == shift and row["control"] == kind)
                     for kind in ("positive", "crossed", "first-only")}} for shift in SHIFTS]
    qualified = [entry["positive"] == 12 and entry["crossed"] <= 1 and entry["first-only"] <= 1
                 for entry in qualification]

    observed, counts, records = evaluate(FIRST, SECOND, menu, primary, csv_carrier, True)
    rng = random.Random("W402:primary-null:v1")
    null = [evaluate(shuffled(FIRST, rng), shuffled(SECOND, rng), menu, primary, csv_carrier)[:2]
            for _ in range(399)]
    inclusive_numerator = 1 + sum(statistic >= observed for statistic, _ in null)
    eligible = predictions(SECOND, set(FIRST))
    doubles = [{"panel": PANELS[i], "left_indices": [j for j, (a, b) in enumerate(pairwise(body)) if a == b]}
               for i, body in enumerate(primary)]
    photo = photo_diagnostic(menu, primary, csv_carrier, row_widths)
    payload = {"start_utc": start_utc, "runtime_seconds": perf_counter() - started,
               "input_sha256": {name: digest(DATA / name) for name in ("messages.json", "trigrams.csv")},
               "source": {"first": FIRST, "second": SECOND, "photo": PHOTO,
                          "eligible_positions_1based": [i + 1 for i in eligible],
                          "eligible_terminal_cells": count_terminal(eligible, len(SECOND))},
               "row_widths": dict(zip(PANELS, row_widths)), "adjacent_doubles": doubles,
               "physical_cells_replayed": sum(map(len, primary)), "exposure": exposure,
               "menu_size": len(menu) * len(SHIFTS), "controls": plant_records,
               "control_summary": qualification, "qualified": qualified,
               "eye_counts_by_shift": counts, "eye_score": observed, "positions": records,
               "photo_diagnostic": photo, "null_scores_and_counts": null,
               "null_score_histogram": dict(Counter(stat for stat, _ in null)),
               "inclusive_p": [inclusive_numerator, 400]}
    (OUT / "primary.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: payload[key] for key in ("runtime_seconds", "row_widths", "exposure", "menu_size",
                     "control_summary", "qualified", "eye_counts_by_shift", "null_score_histogram", "inclusive_p")},
                     indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
