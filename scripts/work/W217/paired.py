"""Compare serial state updates with a shared pre-block register snapshot."""

import json
from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass
from itertools import groupby, product
from pathlib import Path
from time import perf_counter

import replay
from trial import (
    ALPHABET, BULK, ENGLISH, FINNISH, MENU, PREFIX, RANK, RESULTS, Panel, Setting, decode,
    describe, dump, glyph_rows, identity, load_inputs, longest_run, protocol_hash, toy_geometry,
)


@dataclass(frozen=True)
class Schedule:
    mode: str
    indicator: bool
    rings: tuple
    clock: str

    @property
    def label(self):
        frame = "indicator" if self.indicator else "canonical"
        return f"{self.mode}-{frame}-up-{self.rings[0]}-{self.clock}"

    @property
    def drop_raw(self):
        return 2 if self.indicator else 1


RINGS = (MENU[0].rings, MENU[-1].rings)
ALL = tuple(Schedule(*row) for row in product(("serial", "paired"), (False, True),
                                             RINGS, ("row", "body")))
NEW = tuple(setting for setting in ALL if setting.mode != "serial" or setting.indicator)


def serial_blocks(sites):
    """Derive block numbers from ordinals in the canonical CSV traversal."""
    for pair, row in groupby(sites, key=lambda x: x[0]):
        initial_ordinal = int(pair == 0)
        for ordinal, (_, lane) in enumerate(row, initial_ordinal):
            yield (pair, ordinal // 2), lane


def coordinate_plan(physical, schedule):
    """Locate feed ranks with sorted coordinate histories before encrypting."""
    by_lane = defaultdict(list)
    entries = []
    for position, tri in enumerate(physical[schedule.drop_raw:]):
        block = (tri.row_pair, min(column for _, column in tri.coordinates) // 3)
        entries.append((block, tri.lane))
        token = (block, position) if schedule.mode == "serial" else (block,)
        by_lane[tri.lane].append(token)
    position_by_site = {entry: i for i, entry in enumerate(entries)}
    assert len(position_by_site) == len(entries)
    plan = []
    for position, (block, lane) in enumerate(entries):
        own, other = by_lane[lane], by_lane[1 - lane]
        token = (block, position) if schedule.mode == "serial" else (block,)
        tick = bisect_left(own, token)
        assert own[tick] == token
        if schedule.clock == "row":
            tick -= bisect_left(own, ((block[0], 0),))
        prior = bisect_left(other, token) - 1
        predecessor = None
        if prior >= 0:
            if schedule.mode == "serial":
                predecessor = other[prior][1]
            else:
                prev_block = other[prior][0]
                predecessor = position_by_site[prev_block, 1 - lane]
        plan.append((lane, tick, 1 - lane, predecessor))
    return tuple(entries), tuple(plan)


def decode_blocks(raw, groups, chart_rank, schedule):
    rings = tuple(tuple(RANK[letter] for letter in word) for word in schedule.rings)
    positions = [None, None]
    latest = [0, 0]
    counters = [0, 0]
    previous_row = None
    clear, trace = [], []
    cells = zip(groups, map(chart_rank.__getitem__, raw[schedule.drop_raw:]))
    for block, items in groupby(cells, key=lambda item: item[0][0]):
        row = block[0]
        if schedule.clock == "row" and row != previous_row:
            counters[:] = [0, 0]
        previous_row = row
        pending = []
        for (_, lane), rank in items:
            tick = counters[lane]
            word, other = rings[lane], rings[1 - lane]
            base, feed = word[tick % len(word)], other[latest[1 - lane] % len(other)]
            position = len(clear)
            clear.append(ALPHABET[(rank - base - feed) % 83])
            trace.append((lane, tick, positions[1 - lane], base, feed))
            counters[lane] += 1
            if schedule.mode == "serial":
                latest[lane], positions[lane] = rank, position
            else:
                pending.append((lane, rank, position))
        for lane, rank, position in pending:
            latest[lane], positions[lane] = rank, position
    assert len(clear) == len(raw) - schedule.drop_raw
    return "".join(clear), tuple(trace)


def schemas(panel, schedule):
    groups = tuple(serial_blocks(panel.sites))[schedule.drop_raw - 1:]
    coordinate_groups, plan = coordinate_plan(panel.physical, schedule)
    assert groups == coordinate_groups
    return groups, plan


def replay_decode(raw, chart, chart_rank, schedule, groups, plan):
    text, trace = decode_blocks(raw, groups, chart_rank, schedule)
    simulated, direct_trace = replay.forward(text, raw[0], groups, chart, schedule.rings,
                                             schedule.clock, "cross", plan)
    assert trace == direct_trace
    assert (*raw[:schedule.drop_raw], *simulated[1:]) == raw
    return text, trace


def plants():
    rows, coordinates = toy_geometry((3, 5))
    physical = replay.rebuild(rows, coordinates)
    expected = {"row": (24, 25, 26, 27, 18, 11, 24), "body": (24, 25, 20, 15, 20, 23, 18)}
    for clock, vector in expected.items():
        setting = Schedule("paired", False, RINGS[0], clock)
        groups, plan = coordinate_plan(physical, setting)
        raw, _ = replay.forward("ABCDEFG", 117, groups, tuple(range(83)),
                                setting.rings, clock, "cross", plan)
        assert raw == (117, *vector)
    facts = []
    for i, setting in enumerate(NEW):
        widths = (1, 25, 26, 7, 26, 26) if i % 2 == 0 else (3, 26, 25, 6, 25, 25)
        rows, coordinates = toy_geometry(widths)
        physical = replay.rebuild(rows, coordinates)
        sites = tuple(tri.site for tri in physical[1:])
        groups, plan = schemas(Panel("plant", (), sites, physical), setting)
        source = ENGLISH if i % 2 == 0 else FINNISH
        text = source[:len(groups) - 6] + " ÅÄÖ0o"
        chart = tuple(range(17 + i, 100 + i))
        chart_rank = {value: rank for rank, value in enumerate(chart)}
        raw, trace = replay.forward(text, 117, groups, chart, setting.rings, setting.clock, "cross", plan)
        if setting.indicator:
            raw = (117, 66, *raw[1:])
        filled = replay.rebuild(glyph_rows(rows, coordinates, raw), coordinates)
        assert tuple(tri.value for tri in filled) == raw
        panel = Panel("plant", raw, sites, filled)
        assert replay_decode(raw, chart, chart_rank, setting, *schemas(panel, setting)) == (text, trace)
        alternate = Schedule("paired" if setting.mode == "serial" else "serial", setting.indicator,
                             setting.rings, setting.clock)
        assert replay_decode(raw, chart, chart_rank, alternate, *schemas(panel, alternate))[0] != text
        facts.append({"setting": setting.label, "length": len(text), "row_widths": widths,
                      "first_lane": groups[0][1]})
    return {"plants": facts, "hand_vectors": expected}


def main():
    start = perf_counter()
    control = plants()
    panels, chart = load_inputs()
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    schema = {(panel.name, s): schemas(panel, s) for panel in panels for s in ALL}
    null_path = BULK / "typed_nulls.jsonl"
    nulls = [json.loads(line) for line in null_path.read_text(encoding="utf-8").splitlines()]
    coverage, eye_rows, null_rows = {}, [], []
    for setting in NEW:
        paired = setting.mode == "paired"
        reference = Schedule("serial", setting.indicator, setting.rings, setting.clock)
        best, strings, differences = None, [], []
        for panel in panels:
            text, trace = replay_decode(panel.raw, chart, chart_rank, setting,
                                        *schema[panel.name, setting])
            strings.append(text)
            eye_rows.append(f"{setting.label} {panel.name} |{text}|")
            if paired:
                serial = replay_decode(panel.raw, chart, chart_rank, reference,
                                       *schema[panel.name, reference])
                if not setting.indicator:
                    prior = Setting(setting.rings, setting.clock, "cross")
                    assert serial == decode(panel.raw, panel.sites, chart_rank, prior)
                _, serial_trace = serial
                differences.append({"body": panel.name,
                                    "predecessor": sum(a[2] != b[2] for a, b in zip(trace, serial_trace)),
                                    "feedback": sum(a[4] != b[4] for a, b in zip(trace, serial_trace))})
        for draw in nulls:
            for panel, raw in zip(panels, draw["raw"]):
                text, _ = replay_decode(tuple(raw), chart, chart_rank, setting,
                                        *schema[panel.name, setting])
                run = longest_run(text[PREFIX - int(setting.indicator):])
                if best is None or run > best["suffix_run"]:
                    best = {"replicate": draw["replicate"], "body": panel.name, "suffix_run": run,
                            "text": text}
        null_rows.append(f"{setting.label} null{best['replicate']} {best['body']} |{best['text']}|")
        coverage[setting.label] = {"eye": describe(strings), "differences": differences,
                                   "null_sample": {k: v for k, v in best.items() if k != "text"}}
    eye_path = BULK / "paired_eye.txt"
    selected_path = BULK / "paired_null_readout.txt"
    eye_path.write_text("\n".join(eye_rows) + "\n", encoding="utf-8")
    selected_path.write_text("\n".join(null_rows) + "\n", encoding="utf-8")
    receipt = {"protocol_sha256": protocol_hash(
                   "### Follow-up 2 — Latch feedback across a physical column pair"),
               "files": [identity(p) for p in (Path(__file__), null_path, eye_path, selected_path)],
               "eye_menu": coverage, "control": control, "declared": len(ALL), "new": len(NEW),
               "null_replay_count": len(nulls) * len(panels) * len(NEW)}
    dump(RESULTS / "paired.json", receipt)
    print(json.dumps({"wall_seconds": perf_counter() - start, "new_eye": len(eye_rows),
                      "new_null": receipt["null_replay_count"]}))


if __name__ == "__main__":
    main()
