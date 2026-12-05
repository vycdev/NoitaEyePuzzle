"""Exact homophones and physical chart changes for the W402 maxim."""

import csv
import json
import random
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from time import perf_counter

from boundary import rename_tail, shape_name_groups
from screen import (DATA, DIAL, FIRST, NAMES, OUT, PANELS, SECOND, all_sites, fill, pairwise, physical_sites,
                    read_inputs, replay_score, score)


@dataclass(frozen=True)
class Law:
    name: str
    group: str
    homophones: bool = False
    pulse: int = 0
    staircase: bool = False

    def layout(self, rows, faces, right=False):
        if self.group == "face":
            groups = faces
        elif self.group == "row":
            groups = rows
        elif self.group == "row-face":
            groups = tuple(zip(rows, faces))
        else:
            groups = (None,) * len(rows)
        phases = rows if self.staircase else ((self.pulse if right else 0),) * len(rows)
        return tuple(zip(groups, phases))


LAWS = (
    Law("inverse-flat", "one", True), Law("inverse-pulse", "one", True, pulse=1),
    Law("injective-staircase", "one", staircase=True), Law("inverse-staircase", "one", True, staircase=True),
    Law("injective-face-flat", "face"), Law("injective-face-pulse", "face", pulse=1),
)
PARTITIONS = (Law("injective-row", "row"), Law("injective-row-face", "row-face"),
              Law("inverse-row", "row", True), Law("inverse-row-face", "row-face", True))


@dataclass(frozen=True)
class Window:
    panel: int
    first: int
    gap: int

    @property
    def second(self):
        return self.first + len(FIRST) + self.gap

    def take(self, carrier):
        body = carrier[self.panel]
        return body[self.first:self.first + len(FIRST)], body[self.second:self.second + len(SECOND)]

    def intervals(self):
        return ((self.first, self.first + len(FIRST)), (self.second, self.second + len(SECOND)))

    def occupied(self):
        return {(self.panel, position) for start, end in self.intervals() for position in range(start, end)}

    def record(self):
        return {"panel": PANELS[self.panel], "spans": self.intervals(), "gap": self.gap}


def physical_metadata(lengths):
    messages = json.loads((DATA / "messages.json").read_text(encoding="utf-8"))["messages"]
    faces = [tuple(row["type"] for row in messages[name]["trigrams"]) for name in NAMES]
    csv_faces = {name: [] for name in NAMES}
    csv_rows = {name: [] for name in NAMES}
    with (DATA / "trigrams.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            csv_faces[row["message"]].append(row["type"])
            csv_rows[row["message"]].append(int(row["row_pair"]))
    replay_faces = [tuple(csv_faces[name]) for name in NAMES]
    replay_rows = [tuple(row for row, width in enumerate(panel) for _ in range(width)) for panel in lengths]
    assert replay_rows == [tuple(csv_rows[name]) for name in NAMES]
    assert faces == replay_faces
    # Each physical row-pair list starts with an upward triangle and alternates.
    assert replay_faces == [tuple("up" if i % 2 == 0 else "down" for width in panel for i in range(width))
                            for panel in lengths]
    return faces, replay_faces, replay_rows


def corrected(observed, layout):
    return tuple((group, (value - phase) % 83) for value, (group, phase) in zip(observed, layout))


def teach(source, cells, homophones, known=None):
    forward, inverse = ({}, {}) if known is None else tuple(table.copy() for table in known)
    for letter, (group, glyph) in zip(source, cells):
        if (group, glyph) in inverse and inverse[(group, glyph)] != letter:
            return None
        if not homophones and (group, letter) in forward and forward[(group, letter)] != glyph:
            return None
        forward[(group, letter)] = glyph
        inverse[(group, glyph)] = letter
    return forward, inverse


def matches_by_pair(source, cells, homophones):
    """Independent feasibility via implications on every pair in the same chart group."""
    for (a, (ga, ca)), (b, (gb, cb)) in combinations(zip(source, cells), 2):
        if ga != gb:
            continue
        if ca == cb and a != b:
            return False
        if not homophones and a == b and ca != cb:
            return False
    return True


def stats(stencil, observed, layout, law, independent_stencil, independent_observed, independent_layout):
    normalized = tuple(corrected(leg, phase) for leg, phase in zip(observed, layout))
    independent_cells = tuple(tuple((group, (value + 83 - phase) % 83)
                              for value, (group, phase) in zip(leg, phases))
                              for leg, phases in zip(independent_observed, independent_layout))
    local = tuple(teach(source, cells, law.homophones) is not None for source, cells in zip(stencil, normalized))
    assert local == tuple(matches_by_pair(source, cells, law.homophones)
                          for source, cells in zip(independent_stencil, independent_cells))
    return local, normalized, independent_cells


def link(law, first, second, before, after):
    trained = teach(first, before, law.homophones)
    if trained is None:
        return False, (), (), False
    forward, inverse = trained
    eligible, correct = [], []
    for i, (letter, (group, glyph)) in enumerate(zip(second, after)):
        key = (group, glyph) if law.homophones else (group, letter)
        chart = inverse if law.homophones else forward
        if key in chart:
            eligible.append(i)
            if chart[key] == (letter if law.homophones else glyph):
                correct.append(i)
    final = teach(second, after, law.homophones, trained)
    if final is not None:
        reencoded, decoded = final
        for text, cells in ((first, before), (second, after)):
            assert "".join(decoded[cell] for cell in cells) == text
            if not law.homophones:
                assert tuple((group, reencoded[group, letter]) for letter, (group, _) in zip(text, cells)) == cells
    call = (final is not None and len(eligible) == len(correct) >= 8 and
            any(i >= len(second) - 7 for i in correct))
    return final is not None, tuple(eligible), tuple(correct), call


def replay_link(law, first, second, before, after):
    if not matches_by_pair(first, before, law.homophones):
        return False, (), (), False
    eligible = []
    correct = []
    for i, (b, (gb, cb)) in enumerate(zip(second, after)):
        group_matches = [(a, ca) for a, (ga, ca) in zip(first, before) if ga == gb]
        if (any(ca == cb for a, ca in group_matches) if law.homophones
                else any(a == b for a, ca in group_matches)):
            eligible.append(i)
        if (b, cb) in group_matches:
            correct.append(i)
    joint = matches_by_pair(first + second, before + after, law.homophones)
    call = joint and correct == eligible and len(correct) >= 8 and any(i in correct for i in range(25, 32))
    return joint, tuple(eligible), tuple(correct), call


def phase_layout(law, window, rows, faces):
    left_rows, right_rows = window.take(rows)
    left_faces, right_faces = window.take(faces)
    return law.layout(left_rows, left_faces), law.layout(right_rows, right_faces, True)


def restore_glyphs(cells, phases):
    return tuple((glyph + phase) % 83 for (_, glyph), (_, phase) in zip(cells, phases))


def chart_labels(stencil, layout, homophones, rng):
    keys = defaultdict(list)
    for text, leg in zip(stencil, layout):
        for symbol, (group, _) in zip(text, leg):
            if symbol not in keys[group]:
                keys[group].append(symbol)
    chart = {}
    for group, symbols in keys.items():
        width = 2 if homophones else 1
        labels = rng.sample(DIAL, len(symbols) * width)
        for i, symbol in enumerate(symbols):
            chart[group, symbol] = labels[i * width:(i + 1) * width]
    return chart


def plant_emit(text, layout, chart, alternate_r=False):
    return tuple((chart[group, letter][int(alternate_r and i == 11)] + phase) % 83
                 for i, (letter, (group, phase)) in enumerate(zip(text, layout)))


def model_controls(windows, rows, faces, lengths, native):
    rng = random.Random("W402:native-charts-plants:v1")
    receipts = []
    for law in LAWS:
        available_native, available_other = [], []
        for window in windows:
            a, b = phase_layout(law, window, rows, faces)
            if not law.homophones and a[10] == a[11]:
                continue
            known = {(group, token) for token, (group, phase) in zip(FIRST, a)}
            slots = [i for i, (token, (group, phase)) in enumerate(zip(SECOND, b)) if (group, token) in known]
            if len(slots) < 8 or not any(i >= 25 for i in slots):
                continue
            (available_native if window in native else available_other).append(window)
        assert len(available_native + available_other) >= 12
        for i in range(12):
            group = available_native if available_native and i % 2 == 0 else available_other or available_native
            window = group[(i * len(group) // 12) % len(group)]
            a, b = phase_layout(law, window, rows, faces)
            alternate_r = law.homophones
            for attempt in range(10_000):
                shared = chart_labels((FIRST, SECOND), (a, b), law.homophones, rng)
                left = plant_emit(FIRST, a, shared, alternate_r)
                right = plant_emit(SECOND, b, shared)
                independent = chart_labels((SECOND,), (b,), law.homophones, rng)
                crossed = plant_emit(SECOND, b, independent)
                if any(c == d for leg in (left, right, crossed) for c, d in pairwise(leg)):
                    continue
                if not window.gap and left[-1] in (right[0], crossed[0]):
                    continue
                break
            else:
                raise RuntimeError(f"control conditioning cap under {law.name}")
            for kind, last in (("positive", right), ("crossed", crossed)):
                site = window
                # The fill implementation only needs the four interval bounds.
                (left_start, left_stop), (right_start, right_stop) = site.intervals()
                bound = PlantBounds(left_start, left_stop, right_start, right_stop)
                body = fill(sum(lengths[site.panel]), bound, left, last, rng)
                assert not any(c == d for c, d in pairwise(body))
                recovered = (body[left_start:left_stop], body[right_start:right_stop])
                assert recovered == (left, last)
                normalized = corrected(recovered[0], a), corrected(recovered[1], b)
                result = link(law, FIRST, SECOND, *normalized)
                assert result == replay_link(law, FIRST, SECOND, *normalized)
                assert restore_glyphs(normalized[0], a) == left and restore_glyphs(normalized[1], b) == last
                receipts.append({"law": law.name, "control": kind, "call": result[-1], "known": len(result[1]),
                                 "correct": len(result[2]), "native": site in native, "attempts": attempt + 1,
                                 **site.record()})
    return receipts


@dataclass(frozen=True)
class PlantBounds:
    left_start: int
    left_stop: int
    right_start: int
    right_stop: int


def all_windows(lengths):
    windows = [Window(panel, left, gap) for panel, widths in enumerate(lengths)
               for left in range(2, sum(widths) - len(FIRST) - len(SECOND) + 1)
               for gap in range(4) if left + len(FIRST) + gap + len(SECOND) <= sum(widths)]
    return windows


def evaluate(laws, partitions, windows, eye, csv_eye, tags, faces, csv_rows, csv_faces, native, registered):
    reports, feasible, hits = [], {}, []
    for law in (*laws, *partitions):
        table = {scope: Counter() for scope in ("all", "native", "registered")}
        eligible, calls = [], []
        for window in windows:
            layout = phase_layout(law, window, tags, faces)
            independent_layout = phase_layout(law, window, csv_rows, csv_faces)
            assert layout == independent_layout
            observed = window.take(eye)
            replayed_values = window.take(csv_eye)
            local, normalized, independent = stats((FIRST, SECOND), observed, layout, law,
                                                    (FIRST, SECOND), replayed_values, independent_layout)
            tallies = [table["all"]]
            if window in native:
                tallies.append(table["native"])
            if window in registered:
                tallies.append(table["registered"])
            for tally in tallies:
                tally["windows"] += 1
                tally["rr_group_or_phase_split"] += layout[0][10] != layout[0][11]
                tally["prefix_fits"] += local[0]
                tally["close_fits"] += local[1]
                tally["both_local"] += all(local)
            if not all(local):
                continue
            outcome = link(law, FIRST, SECOND, *normalized)
            assert outcome == replay_link(law, FIRST, SECOND, *independent)
            for tally in tallies:
                tally["joint_fits"] += outcome[0]
                tally["heldout_calls"] += outcome[-1] and law in laws
                tally["maximum_correct_locally_compatible"] = max(
                    tally["maximum_correct_locally_compatible"], len(outcome[2]))
            if law in laws:
                eligible.append((window, normalized, independent))
                if outcome[-1]:
                    assert tuple(restore_glyphs(leg, phases) for leg, phases in zip(normalized, layout)) == observed
                    calls.append(window)
                    hits.append({"law": law.name, "known_1based": [i + 1 for i in outcome[1]],
                                 "read": [FIRST, SECOND], **window.record()})
        reports.append({"law": law.name, "score": score(calls), "table": table})
        assert score(calls) == replay_score(calls)
        feasible[law.name] = eligible
    return reports, feasible, hits


def null_scan(tail, laws, feasible):
    scores = []
    for law in laws:
        calls, replay_calls = [], []
        for window, normalized, independent in feasible[law.name]:
            result = link(law, FIRST, tail, *normalized)
            reference = replay_link(law, FIRST, tail, *independent)
            assert result == reference
            if result[-1]:
                calls.append(window)
            if reference[-1]:
                replay_calls.append(window)
        assert score(calls) == replay_score(replay_calls)
        scores.append(score(calls))
    return max(scores)


def main(start_utc):
    started = perf_counter()
    eye, csv_eye, tags, lengths = read_inputs()
    faces, csv_faces, csv_rows = physical_metadata(lengths)
    actual = all_sites(tags, len(FIRST), len(SECOND))
    assert actual == physical_sites(lengths, len(FIRST), len(SECOND))
    native = {Window(site.panel, site.left_start, site.gap) for site in actual if site.left_start >= 2}
    first_two = {Window(site.panel, site.left_start, site.gap) for site in actual if site.join < 2 and site.left_start >= 2}
    windows = all_windows(lengths)
    assert native <= set(windows)
    assert windows == [Window(panel, left, gap) for panel, body in enumerate(csv_eye)
                       for left in range(2, len(body)) for gap in range(4)
                       if left + len(FIRST) + len(SECOND) + gap <= len(body)]
    controls = model_controls(windows, tags, faces, lengths, native)
    calibrated = []
    for law in LAWS:
        positive = sum(row["call"] for row in controls if row["law"] == law.name and row["control"] == "positive")
        negative = sum(row["call"] for row in controls if row["law"] == law.name and row["control"] == "crossed")
        calibrated.append({"law": law.name, "positive": positive, "crossed": negative,
                           "calibrated": positive >= 11 and negative <= 1})
    reports, feasible, hits = evaluate(LAWS, PARTITIONS, windows, eye, csv_eye, tags, faces,
                                                        csv_rows, csv_faces, native, first_two)
    observed = max(row["score"] for row in reports)
    groupings = shape_name_groups(SECOND)
    rng = random.Random("W402:native-charts-null:v1")
    null = [null_scan(rename_tail(groupings, rng), LAWS, feasible) for _ in range(399)]
    payload = {"start_utc": start_utc, "runtime_seconds": perf_counter() - started,
               "geometry": {"all": len(windows), "native": len(native), "registered": len(first_two)},
               "predictive_menu": len(windows) * len(LAWS), "structural_menu": len(windows) * len(PARTITIONS),
               "calibration": calibrated, "plant_records": controls, "eye_tables": reports,
               "eye_fits": hits, "eye_score": observed, "null_scores": null,
               "null_histogram": dict(Counter(null)), "inclusive_p": [1 + sum(value >= observed for value in null), 400]}
    (OUT / "native_charts.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: payload[key] for key in ("runtime_seconds", "geometry", "calibration", "eye_tables",
                                                 "null_histogram", "inclusive_p")}, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
