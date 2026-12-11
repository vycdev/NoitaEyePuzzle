"""Frozen W448 literal-crib screen. Writes only the compact W448 receipt."""

import csv
import json
import random
import sys
import time
from collections import Counter
from itertools import permutations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W430"))
from layout import NAMES, Visit, chartless_row_render, physical_visits, short_name
from layout import read_eyes as read_validated_eyes

ADDRESS_TEXT = "DEVOTED SEEKER AFTER TRUE WISDOM"
WARNING_TEXT = "KNOW THIS WE ARE WATCHING YOU"
SETTINGS = tuple(product(("head", "late"), ("contiguous", "row-pair")))
SEED = 20261211448
RANK_COUNT = 83


def tag(text):
    letters = text.replace(" ", "")
    return tuple((letter, i > 0 and letter == letters[i - 1]) for i, letter in enumerate(letters))


ADDRESS, WARNING = tag(ADDRESS_TEXT), tag(WARNING_TEXT)
ADDRESS_TYPES = tuple(sorted(set(ADDRESS)))


def csv_panels():
    panels = {name: [] for name in NAMES}
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for record in csv.DictReader(handle):
            panels[record["message"]].append(
                Visit(int(record["index"]), int(record["row_pair"]), record["type"],
                      tuple(map(int, record["digits_base5"])), int(record["value"]))
            )
    return {name: tuple(panel) for name, panel in panels.items()}


def read_eyes():
    checked = read_validated_eyes()
    records = json.loads((ROOT / "data/derived/messages.json").read_text(encoding="utf-8"))["messages"]
    result = {}
    for name in NAMES:
        rows, saved = records[name]["rows"], records[name]["trigrams"]
        result[name] = physical_visits(rows)
        assert result[name] == checked[name]
        pair_clock = Counter()
        for visit, record in zip(result[name], saved):
            position = pair_clock[visit.pair]
            stagger = range(3 * position, 3 * position + 3)
            pupils = [(2 * visit.pair + i % 2, i // 2) for i in stagger]
            left, middle, right = pupils
            order = (left, right, middle) if visit.rail == "up" else (right, left, middle)
            assert order == tuple(map(tuple, record["coordinates"]))
            assert tuple(rows[row][col] for row, col in order) == visit.digits
            pair_clock[visit.pair] += 1
    return result


def placement(panel, setting):
    starts = [visit.raw for pos, visit in enumerate(panel)
              if pos == 0 or panel[pos - 1].pair != visit.pair]
    address_start = 2 if setting[0] == "head" else next((i for i in starts if i >= 25), None)
    if address_start is None:
        return None
    address_end = address_start + len(ADDRESS)
    warning_start = address_end
    if setting[1] == "row-pair":
        warning_start = next((i for i in starts if i >= address_end), None)
    if warning_start is None or warning_start + len(WARNING) > len(panel):
        return None
    return (panel[address_start:address_end], panel[warning_start:warning_start + len(WARNING)])


def independent_placement(panel, setting):
    native = {}
    for visit in panel:
        native.setdefault(visit.pair, visit.body)
    address_body = 1 if setting[0] == "head" else min(
        (v for v in native.values() if v >= 24), default=len(panel)
    )
    address_end = address_body + len(ADDRESS_TEXT.replace(" ", ""))
    warning_body = address_end if setting[1] == "contiguous" else min(
        (v for v in native.values() if v >= address_end), default=len(panel)
    )
    spans = tuple(
        tuple(visit for visit in panel if body <= visit.body < body + length)
        for body, length in ((address_body, len(ADDRESS)), (warning_body, len(WARNING)))
    )
    return spans if tuple(map(len, spans)) == (len(ADDRESS), len(WARNING)) else None


def pair_chart(observations, forward, reverse):
    for token, value, panel_index, visit in observations:
        if token in forward and forward[token][0] != value:
            bound, bound_panel, bound_visit = forward[token]
            return ("type", (bound_panel, bound_visit.body, bound), (panel_index, visit.body, value))
        if value in reverse and reverse[value][0] != token:
            bound, bound_panel, bound_visit = reverse[value]
            return ("rank", (bound_panel, bound_visit.body, bound), (panel_index, visit.body, token))
        forward.setdefault(token, (value, panel_index, visit))
        reverse.setdefault(value, (token, panel_index, visit))
    return None


def observations(tokens, visits, panel_index, offset=0):
    return ((token, visit.glyph - offset, panel_index, visit) for token, visit in zip(tokens, visits))


def decision(train, target, warning):
    if train is None or target is None:
        return "incomplete", None, (), None
    chart, reverse = {}, {}
    conflict = pair_chart(observations(ADDRESS, train[0], 0), chart, reverse)
    if conflict:
        return "train-address", None, (), conflict
    offset = target[0][0].glyph - train[0][0].glyph
    forecasts = tuple(
        (visit.body, token, chart[token][0] + offset, visit.glyph)
        for token, visit in zip(warning, target[1]) if token in chart
    )
    for token, visit in zip(ADDRESS, target[0]):
        expected = chart[token][0] + offset
        if expected != visit.glyph:
            return "target-address", offset, forecasts, (visit.body, expected, visit.glyph)
    if len(forecasts) < 8 or len({row[1] for row in forecasts}) < 4:
        return "forecast-opportunity", offset, forecasts, None
    for forecast in forecasts:
        if forecast[-2] != forecast[-1]:
            return "forecast-miss", offset, forecasts, forecast
    for span, panel_index, shift in ((train[1], 0, 0), (target[1], 1, offset)):
        conflict = pair_chart(observations(warning, span, panel_index, shift), chart, reverse)
        if conflict:
            return "warning-extension", offset, forecasts, conflict
    for spans, shift in ((train, 0), (target, offset)):
        for span, tokens in zip(spans, (ADDRESS, warning)):
            assert all(chart[token][0] + shift == visit.glyph for token, visit in zip(tokens, span))
    return "exact", offset, forecasts, None


def partition(values):
    firsts = {}
    return tuple(firsts.setdefault(value, index) for index, value in enumerate(values))


def independent_decision(train, target, warning):
    if train is None or target is None:
        return "incomplete", None, ()
    a, b = tuple(visit.glyph for visit in train[0]), tuple(visit.glyph for visit in target[0])
    if partition(a) != partition(ADDRESS):
        return "train-address", None, ()
    delta = b[0] - a[0]
    forecasts = tuple(
        (visit.body, token, a[ADDRESS.index(token)] + delta, visit.glyph)
        for token, visit in zip(warning, target[1]) if token in ADDRESS
    )
    if any(right - left != delta for left, right in zip(a, b)):
        return "target-address", delta, forecasts
    if len(forecasts) < 8 or len({row[1] for row in forecasts}) < 4:
        return "forecast-opportunity", delta, forecasts
    if any(expected != observed for _, _, expected, observed in forecasts):
        return "forecast-miss", delta, forecasts
    train_warning = tuple(visit.glyph for visit in train[1])
    target_warning = tuple(visit.glyph - delta for visit in target[1])
    if partition(a + train_warning + target_warning) != partition(ADDRESS + warning + warning):
        return "warning-extension", delta, forecasts
    return "exact", delta, forecasts


def placements(panels, independent):
    left = {(setting, name): placement(panel, setting)
            for setting in SETTINGS for name, panel in panels.items()}
    right = {(setting, name): independent_placement(panel, setting)
             for setting in SETTINGS for name, panel in independent.items()}
    assert left == right
    return left, right


def menu(prepared, warning, save=False):
    left, right = prepared
    names = tuple(dict.fromkeys(name for _, name in left))
    exact = set()
    stage_counts, directed, by_setting = Counter(), [], {}
    for setting in SETTINGS:
        counts = Counter()
        for a, b in permutations(names, 2):
            first, second = (setting, a), (setting, b)
            result = decision(left[first], left[second], warning)
            stage, delta, forecasts, detail = result
            assert result[:3] == independent_decision(right[first], right[second], warning), (first, second)
            stage_counts[stage] += 1
            counts[stage] += 1
            if stage == "exact":
                exact.add((setting, tuple(sorted((a, b)))))
            if save:
                directed.append((setting, short_name(a), short_name(b), stage, delta, forecasts, detail))
        by_setting["/".join(setting)] = counts
    return {"exact": len(exact), "stages": stage_counts, "by_setting": by_setting, "directed": directed}


def shape(widths):
    return tuple(Visit(raw, pair, "up" if pos % 2 == 0 else "down", (0, 0, 0), 0)
                 for raw, (pair, pos) in enumerate(
                     (pair, pos) for pair, width in enumerate(widths) for pos in range(width)
                 ))


def write_clause(reserved, start, tokens, chart):
    assert not reserved.keys() & set(range(start, start + len(tokens)))
    reserved.update((start + i, chart[token]) for i, token in enumerate(tokens))


def fill(length, reserved, seed, rank_count=RANK_COUNT):
    rng = random.Random(seed)
    values = []
    for pos in range(length):
        if pos in reserved:
            value = reserved[pos]
        else:
            exclude = {values[-1] if values else None, reserved.get(pos + 1)}
            value = rng.choice([rank for rank in range(rank_count) if rank not in exclude])
        assert not values or value != values[-1]
        values.append(value)
    return values


def plant(seed, setting):
    rng = random.Random(seed)
    widths = {name: [rng.randint(12, 20) for _ in range(10)] for name in ("east1", "west1")}
    delta = rng.choice(tuple(range(-24, 0)) + tuple(range(1, 25)))
    tokens = sorted(set(ADDRESS + WARNING))
    legal = [rank for rank in range(RANK_COUNT)
             if 0 <= rank + delta < RANK_COUNT and 66 not in (rank, rank + delta)]
    c1 = dict(zip(tokens, rng.sample(legal, len(tokens))))
    c2 = {token: rank + delta for token, rank in c1.items()}
    forbidden = {c2[token] for token in ADDRESS} | {66}
    crossed = dict(zip(sorted(set(WARNING)), rng.sample(
        sorted(set(range(RANK_COUNT)) - forbidden), len(set(WARNING))
    )))
    packets = ({}, {})
    good_positions = {}
    for name in widths:
        nominal = placement(shape(widths[name]), setting)
        assert nominal
        start, late = (span[0].raw for span in nominal)
        filler_seed = rng.getrandbits(64)
        chart = c1 if name == "east1" else c2
        for wrong, packet in enumerate(packets):
            address_start, warning_chart = start, chart
            if wrong and name == "west1":
                if setting[0] == "late":
                    address_start -= 1
                else:
                    warning_chart = crossed
            reserved = {1: 66}
            write_clause(reserved, address_start, ADDRESS, chart)
            write_clause(reserved, late, WARNING, warning_chart)
            flat = fill(sum(widths[name]), reserved, filler_seed)
            rows = chartless_row_render(widths[name], flat)
            actual = physical_visits(rows)
            assert tuple(visit.glyph for visit in actual) == tuple(flat)
            assert [(visit.pair, visit.rail) for visit in actual] == [
                (visit.pair, visit.rail) for visit in shape(widths[name])
            ]
            assert tuple(v.glyph for v in actual[address_start:address_start + len(ADDRESS)]) == tuple(
                chart[token] for token in ADDRESS
            )
            assert tuple(v.glyph for v in actual[late:late + len(WARNING)]) == tuple(
                warning_chart[token] for token in WARNING
            )
            packet[name] = actual
            good_positions[name] = (start - 1, late - 1)
    return packets, delta, good_positions


def null_warning(seed):
    rng = random.Random(seed)
    substitute = {}
    for repeat in (False, True):
        group = [token for token in ADDRESS_TYPES if token[1] == repeat]
        shuffled = rng.sample(group, len(group))
        substitute.update(zip(group, shuffled))
    result = tuple(substitute.get(token, token) for token in WARNING)
    assert partition(result) == partition(WARNING)
    assert tuple(token in ADDRESS for token in result) == tuple(token in ADDRESS for token in WARNING)
    assert tuple(token[1] for token in result) == tuple(token[1] for token in WARNING)
    return result


def control_receipts(seeds):
    controls = []
    for setting, group in zip(SETTINGS, (seeds[i:i + 6] for i in range(0, len(seeds), 6))):
        for seed in group:
            (good, wrong), delta, coords = plant(seed, setting)
            p, q = (placements(packet, packet) for packet in (good, wrong))
            lookup_a, lookup_b = (setting, "east1"), (setting, "west1")
            observed = decision(p[0][lookup_a], p[0][lookup_b], WARNING)
            adverse = decision(q[0][lookup_a], q[0][lookup_b], WARNING)
            good_menu, wrong_menu = menu(p, WARNING), menu(q, WARNING)
            assert observed[1] == delta
            controls.append({"setting": setting, "seed": seed, "delta": delta, "body_starts": coords,
                             "positive": observed[0], "positive_menu": good_menu["exact"],
                             "forecasts": observed[2], "wrong": adverse[0], "wrong_menu": wrong_menu["exact"]})
    return controls


def main():
    started = time.monotonic()
    rng = random.Random(SEED)
    controls = control_receipts([rng.getrandbits(64) for _ in range(24)])
    primary, physical = csv_panels(), read_eyes()
    assert primary == physical
    prepared = placements(primary, physical)
    eye = menu(prepared, WARNING, save=True)
    null_scores, null_sources = [], set()
    for _ in range(399):
        warning = null_warning(rng.getrandbits(64))
        null_sources.add(warning)
        null_scores.append(menu(prepared, warning)["exact"])
    first, _ = prepared
    span_receipts = {}
    for (setting, name), spans in first.items():
        key = "/".join((*setting, short_name(name)))
        if spans is None:
            span_receipts[key] = None
            continue
        span_receipts[key] = {
            "body_intervals": [(span[0].body, span[-1].body + 1) for span in spans],
            "row_pairs": [(span[0].pair, span[-1].pair) for span in spans],
            "address_conflict": pair_chart(observations(ADDRESS, spans[0], 0), {}, {}),
        }
    opportunity = tuple(token for token in WARNING if token in ADDRESS)
    result = {
        "seed": SEED, "lengths": (len(ADDRESS), len(WARNING)),
        "type_counts": [len(set(tokens)) for tokens in (ADDRESS, WARNING)],
        "forecast_opportunity": (len(opportunity), len(set(opportunity))),
        "physical_visits": sum(map(len, primary.values())),
        "physical_pupils": 3 * sum(map(len, primary.values())),
        "controls": controls, "positive_calls": sum(row["positive"] == "exact" for row in controls),
        "crossed_calls": sum(row["wrong_menu"] > 0 for row in controls),
        "eye": eye, "eye_spans": span_receipts,
        "distinct_changed_nulls": sum(null != WARNING for null in null_sources),
        "null_scores": null_scores,
        "inclusive_tail": (1 + sum(score >= eye["exact"] for score in null_scores)) / 400,
        "seconds": time.monotonic() - started,
    }
    out = ROOT / "results/work/W448/PRIMARY.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print({key: result[key] for key in ("lengths", "type_counts", "forecast_opportunity", "physical_visits",
                                        "positive_calls", "crossed_calls", "distinct_changed_nulls",
                                        "inclusive_tail", "seconds")})
    print("Eye stages:", eye["stages"])


if __name__ == "__main__":
    main()
