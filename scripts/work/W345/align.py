#!/usr/bin/env python3
"""Exhaustively check slack first-row starts and one fixed-crib alignment slip."""

from collections import Counter, defaultdict
from dataclasses import dataclass
import json
import random
from time import perf_counter

from obstructions import cover_size
import replay
import screen

POLICIES = ("panel", "span")


@dataclass(frozen=True)
class Leg:
    start: int
    end: int
    operator: str
    offset: int
    points: tuple

    @property
    def key(self):
        return self.start, self.end, self.operator, self.offset


def alignments(text, start, end_limit, *, allow_slip):
    length = len(text)
    if start + length <= end_limit:
        yield Leg(start, start + length, "none", -1, tuple(enumerate(text, start)))
    if not allow_slip:
        return
    if start + length - 1 <= end_limit:
        for missing in range(length):
            points = tuple((start + i - (i > missing), letter)
                           for i, letter in enumerate(text) if i != missing)
            yield Leg(start, start + length - 1, "missing", missing, points)
    if start + length + 1 <= end_limit:
        for extra in range(length + 1):
            points = tuple((start + i + (i >= extra), letter) for i, letter in enumerate(text))
            yield Leg(start, start + length + 1, "extra", extra, points)


def candidates(panel, head, tail, placement):
    row_end = panel.row_starts[1]
    for start in range(1, row_end):
        for h in alignments(head, start, row_end, allow_slip=True):
            if tail is None:
                yield (h,)
                continue
            next_start = h.end
            if placement == "next-row":
                next_start = next((p for p in panel.row_starts if p >= h.end), len(panel.values))
            for t in alignments(tail, next_start, len(panel.values), allow_slip=h.operator == "none"):
                yield h, t


def replay_legs(text, start, limit, slip_allowed):
    for size in (len(text), len(text) + 1, len(text) - 1):
        stops = start + size
        if stops > limit or (size != len(text) and not slip_allowed):
            continue
        tape = list(range(start, stops))
        if size == len(text):
            yield Leg(start, stops, "none", -1, tuple(zip(tape, text)))
        elif size > len(text):
            for i in range(size):
                yield Leg(start, stops, "extra", i, tuple(zip(tape[:i] + tape[i + 1:], text)))
        else:
            for i in range(len(text)):
                yield Leg(start, stops, "missing", i, tuple(zip(tape, text[:i] + text[i + 1:])))


def replay_candidates(values, row_starts, head, tail, placement):
    fit = {}
    row_limits = sorted(i for i in row_starts if i >= 1)
    for start in range(1, row_limits[0]):
        for h in replay_legs(head, start, row_limits[0], True):
            if tail is None:
                fit[(h.key,)] = (h,)
                continue
            start_tail = h.end
            if placement == "next-row":
                start_tail = min((i for i in row_limits if i >= h.end), default=len(values))
            for t in replay_legs(tail, start_tail, len(values), h.operator == "none"):
                fit[(h.key, t.key)] = h, t
    return fit


def modal(groups):
    counts = defaultdict(Counter)
    for symbol, letter in groups:
        counts[symbol][letter] += 1
    return sum(sum(bucket.values()) - max(bucket.values()) for bucket in counts.values())


def cover(aligned):
    groups = defaultdict(list)
    for symbol, letter in aligned:
        groups[symbol].append(letter)
    return sum(map(cover_size, groups.values()))


def costs(values, legs, metric):
    by_leg = [tuple((values[position], letter) for position, letter in leg.points) for leg in legs]
    slip_cost = sum(leg.operator != "none" for leg in legs)
    local_span_cost = sum(metric(events) for events in by_leg)
    full_cost = metric(tuple(event for events in by_leg for event in events))
    return full_cost + slip_cost, local_span_cost + slip_cost


def evaluate_panel(panel, head, tail, placement, verify, physical=None):
    primary = {}
    minima = {"panel": None, "span": None}
    for legs in candidates(panel, head, tail, placement):
        key = tuple(leg.key for leg in legs)
        assert key not in primary
        totals = costs(panel.values, legs, modal)
        primary[key] = (legs, totals)
        for policy, value in zip(POLICIES, totals):
            if minima[policy] is None or value < minima[policy]["cost"]:
                minima[policy] = {"cost": value, "ties": 1, "witness": key}
            elif value == minima[policy]["cost"]:
                minima[policy]["ties"] += 1
    assert primary
    if verify:
        check = replay_candidates(panel.values, panel.row_starts, head, tail, placement)
        assert set(check) == set(primary)
        for key, legs in check.items():
            assert primary[key] == (legs, costs(panel.values, legs, cover))
    if physical is not None:
        for minimum in minima.values():
            legs = primary[minimum["witness"]][0]
            for leg in legs:
                for i in range(leg.start, leg.end):
                    cell = physical["trigrams"][i + 1]
                    coordinates = cell["coordinates"]
                    digits = [physical["rows"][r][c] for r, c in coordinates]
                    assert cell["index"] == i + 1
                    assert int("".join(map(str, digits)), 5) == panel.values[i]
    return minima, len(primary)


def forms(normalized, assignment, name):
    east_is_earth = assignment == "earth-east"
    earth = name.startswith("east") == east_is_earth
    line = 0 if earth else 2
    head = "".join(normalized[line])
    tail = "".join(normalized[line + 1]) if name.endswith("1") else None
    return head, tail


def evaluate(panels, words, setting, verify, physical=None):
    arm, assignment, placement = setting
    normalized = screen.normal_form(words, arm)
    rows = []
    for name in screen.NAMES[:6]:
        head, tail = forms(normalized, assignment, name)
        minima, count = evaluate_panel(panels[name], head, tail, placement, verify,
                                       physical[name] if physical is not None else None)
        rows.append({"panel": name, "alignments": count, "minima": minima})
    return {"setting": setting, "rows": rows,
            "sums": {policy: sum(row["minima"][policy]["cost"] for row in rows) for policy in POLICIES}}


def synthetic(words, setting, packet):
    rng = random.Random(20261205345200 + packet)
    arm, assignment, placement = setting
    normalized = screen.normal_form(words, arm)
    panels = {}
    aliases_in_west2 = set()
    for i, name in enumerate(screen.NAMES):
        length = 96 + i
        starts = (-1, 24 + i % 3, 50, 75)
        cells = [66] + [None] * (length - 1)
        if i < 6:
            head, tail = forms(normalized, assignment, name)
            alphabet = sorted(set(head + (tail or "")))
            labels = rng.sample(screen.LABELS, 2 * len(alphabet))
            chart = {letter: labels[j:j + 2] for j, letter in zip(range(0, len(labels), 2), alphabet)}
            if name == "west2":
                aliases_in_west2.update(labels)

            def encode(text):
                wire = []
                for letter in text:
                    wire.append(rng.choice([g for g in chart[letter] if not wire or g != wire[-1]]))
                return wire

            head_wire = encode(head)
            if name == "east1":
                offset = 5
                other = [g for letter, glyphs in chart.items() if letter != head[offset]
                         for g in glyphs if g not in head_wire[offset - 1:offset + 1]]
                head_wire.insert(offset, rng.choice(other))
            stop = 3 + len(head_wire)
            cells[3:stop] = head_wire
            if tail is not None:
                tail_start = stop if placement == "contiguous" else starts[1]
                tail_wire = encode(tail)
                if tail_start == stop and tail_wire[0] == head_wire[-1]:
                    tail_wire[0] = next(g for g in chart[tail[0]] if g != head_wire[-1])
                    assert len(tail_wire) == 1 or tail_wire[0] != tail_wire[1]
                cells[tail_start:tail_start + len(tail_wire)] = tail_wire

        for j in range(1, length):
            if cells[j] is None:
                forbidden = {cells[j - 1], cells[j + 1] if j + 1 < length else None}
                cells[j] = rng.choice([glyph for glyph in screen.LABELS if glyph not in forbidden])
        assert all(a != b for a, b in zip(cells, cells[1:]))
        panels[name] = screen.Panel(tuple(cells), starts)

    rival = panels.copy()
    west = panels["west2"]
    right_border = west.row_starts[1]
    bad_labels = rng.sample([g for g in screen.LABELS
                             if g not in aliases_in_west2 and g != west.values[right_border]], 2)
    replacement = tuple(bad_labels[i % 2] for i in range(right_border - 1))
    rival["west2"] = screen.Panel(west.values[:1] + replacement + west.values[right_border:],
                                  west.row_starts)
    assert all(a != b for a, b in zip(rival["west2"].values, rival["west2"].values[1:]))
    return panels, rival


def run():
    t0, started = perf_counter(), screen.utc()
    words, _ = screen.source_text(screen.SOURCE.read_bytes())
    controls = []
    for i in range(24):
        setting = screen.MENU[i % len(screen.MENU)]
        positive, negative = synthetic(words, setting, i)
        p = evaluate(positive, words, setting, verify=True)
        n = evaluate(negative, words, setting, verify=True)
        controls.append({"packet": i, "setting": setting, "planted_slip": p["sums"],
                         "slip_and_damaged_row": n["sums"],
                         "planted_east1": p["rows"][0]["minima"],
                         "nominated_alignments": sum(row["alignments"] for row in p["rows"])})
    qualification = {
        policy: [
            sum(row["planted_slip"][policy] <= 1 for row in controls),
            sum(row["slip_and_damaged_row"][policy] <= 1 for row in controls),
        ]
        for policy in POLICIES
    }
    assert all(positives >= 18 and false_calls <= 2 for positives, false_calls in qualification.values())

    csv = screen.CSV.read_bytes()
    physical = replay.PHYSICAL.read_bytes()
    panels = screen.csv_panels(csv)
    assert replay.physical_panels(physical, csv) == {
        name: (panel.values, panel.row_starts) for name, panel in panels.items()
    }
    reconstructed = json.loads(physical)["messages"]
    eye = [evaluate(panels, words, setting, verify=True, physical=reconstructed)
           for setting in screen.MENU]
    screen.write("alignment.json", {
        "started_utc": started, "finished_utc": screen.utc(), "elapsed_seconds": perf_counter() - t0,
        "qualification": qualification, "controls": controls, "eye": eye,
    })
    print(json.dumps({"qualification": qualification,
                      "eye": [row["sums"] for row in eye]}))


if __name__ == "__main__":
    run()
