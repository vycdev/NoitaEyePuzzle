"""Verify the variant where one orientation is prose and the other is unrestricted."""

import argparse
import json
from itertools import product
from pathlib import Path
from time import perf_counter

import replay
from paired import ALL, Schedule, replay_decode, schemas
from trial import (
    BULK, ENGLISH, FINNISH, LANES, PREFIX, RESULTS, Panel, dump, glyph_rows,
    identity, load_inputs, longest_run, protocol_hash, toy_geometry,
)
from walks import (
    ARMS, SIGNS, accept_masks, direct_costs, expand, failure_planes, observations,
    physical_plan, stream_plan, walks,
)


TITLE = "### Follow-up 7 — Check whether just one orientation carries prose"


def unweave(text, panel, setting):
    sites = panel.sites[setting.drop_raw - 1:]
    strands = tuple("".join(c for c, (_, which) in zip(text, sites) if which == lane)
                    for lane in (0, 1))
    streams = tuple(iter(row) for row in strands)
    restored = "".join(next(streams[tri.lane]) for tri in panel.physical[setting.drop_raw:])
    assert restored == text
    for stream in streams:
        assert next(stream, None) is None
    return strands


def literal_controls():
    facts = []
    for index, (mode, clock, lane) in enumerate(product(("serial", "paired"), ("row", "body"), (0, 1))):
        setting = Schedule(mode, bool(index % 2), ALL[index].rings, clock)
        rows, vertices = toy_geometry((5, 27, 26, 25, 26, 23))
        physical = replay.rebuild(rows, vertices)
        sites = tuple(tri.site for tri in physical[1:])
        groups, plan = schemas(Panel("plant", (), sites, physical), setting)
        sizes = tuple(sum(group_lane == i for _, group_lane in groups) for i in (0, 1))
        prose = (ENGLISH if lane == 0 else FINNISH)[:sizes[lane]]
        filler = ("@#[]" * sizes[1 - lane])[:sizes[1 - lane]]
        expected = (prose, filler) if lane == 0 else (filler, prose)
        streams = tuple(iter(row) for row in expected)
        text = "".join(next(streams[which]) for _, which in groups)
        chart = tuple(range(16, 99))
        chart_rank = {rank: i for i, rank in enumerate(chart)}
        raw, _ = replay.forward(text, 117, groups, chart, setting.rings, clock, "cross", plan)
        if setting.indicator:
            raw = (117, 66, *raw[1:])
        filled = replay.rebuild(glyph_rows(rows, vertices, raw), vertices)
        assert tuple(tri.value for tri in filled) == raw
        panel = Panel("plant", raw, sites, filled)
        decoded, _ = replay_decode(raw, chart, chart_rank, setting, *schemas(panel, setting))
        assert unweave(decoded, panel, setting) == expected
        facts.append({"setting": setting.label, "prose_lane": LANES[lane], "lengths": sizes})
    return facts


def literal(panels, chart):
    control = literal_controls()
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    eye_path = BULK / "lane_eye.txt"
    null_path = BULK / "lane_null_readout.txt"
    null_source = BULK / "typed_nulls.jsonl"
    nulls = [json.loads(row) for row in null_source.read_text(encoding="utf-8").splitlines()]
    eye_rows, selected = [], []
    for setting in ALL:
        best = None
        schema = [schemas(panel, setting) for panel in panels]
        for panel, locations in zip(panels, schema):
            text, _ = replay_decode(panel.raw, chart, chart_rank, setting, *locations)
            up, down = unweave(text, panel, setting)
            eye_rows.append(f"{setting.label} {panel.name} |{up}| |{down}|")
        for draw in nulls:
            for panel, raw, locations in zip(panels, draw["raw"], schema):
                text, _ = replay_decode(tuple(raw), chart, chart_rank, setting, *locations)
                strands = unweave(text, panel, setting)
                for lane, strand in enumerate(strands):
                    skip = sum(which == lane for _, which in panel.sites[int(setting.indicator):PREFIX])
                    width = longest_run(strand[skip:])
                    if best is None or width > best["longest"]:
                        best = {"setting": setting.label, "replicate": draw["replicate"], "body": panel.name,
                                "lane": LANES[lane], "text": strand, "longest": width}
        selected.append(best)
    eye_path.write_text("\n".join(eye_rows) + "\n", encoding="utf-8")
    null_path.write_text("\n".join(
        f"{v['setting']} null{v['replicate']} {v['body']} {v['lane']} |{v['text']}|" for v in selected
    ) + "\n", encoding="utf-8")
    receipt = {"protocol_sha256": protocol_hash(TITLE), "stage": "literal", "controls": control,
               "files": [identity(p) for p in (Path(__file__), null_source, eye_path, null_path)],
               "eye_strands": 2 * len(eye_rows), "null_strands": 2 * len(ALL) * len(panels) * len(nulls),
               "selected_nulls": [{k: v for k, v in row.items() if k != "text"} for row in selected]}
    dump(RESULTS / "lane_literal.json", receipt)
    return {"eye_strands": receipt["eye_strands"], "null_strands": receipt["null_strands"]}


def envelope(panels, chart):
    chart_rank = {label: rank for rank, label in enumerate(chart)}
    scopes, replays = [], 0
    for arm in ARMS:
        drop = arm.schedule.drop_raw
        variants = tuple(walks(word) for word in arm.words)
        locations = []
        for panel in panels:
            geo = observations(panel.raw, physical_plan(panel, arm), arm.words, drop, chart_rank)
            csv = observations(panel.raw, stream_plan(panel, arm), arm.words, drop, chart_rank)
            assert geo == csv
            locations.append((geo, csv))
        for signs in SIGNS:
            size, allow = accept_masks(variants, signs)
            packet = [[0] * size for _ in range(3)]
            bodies = {}
            for panel, (geo, csv) in zip(panels, locations):
                counts = []
                for lane in (0, 1):
                    planes = failure_planes((allow(*cell)[1] for cell in geo if cell[0] == lane), size)
                    got = expand(planes, size)
                    reference = direct_costs([cell for cell in csv if cell[0] == lane], variants, signs, 0)[1]
                    assert got == reference
                    counts.append(got)
                    replays += size
                counts.append([min(a, b) for a, b in zip(*counts)])
                for total, row in zip(packet, counts):
                    for choice, count in enumerate(row):
                        total[choice] += count
                bodies[panel.name] = [{"min": min(row), "zeros": row.count(0)} for row in counts]
            scopes.append({"arm": arm.label, "signs": signs, "settings": size,
                           "packet": [{"min": min(row), "zeros": row.count(0)} for row in packet],
                           "bodies": bodies})
    receipt = {"protocol_sha256": protocol_hash(TITLE), "stage": "envelope", "files": [identity(Path(__file__))],
               "independently_matched_costs": replays, "menu": scopes}
    target = RESULTS / "lane_envelope.json"
    target.write_text(json.dumps(receipt, separators=(",", ":")) + "\n")
    return {"independently_matched_costs": replays,
            "packet_minima": [min(row["packet"][i]["min"] for row in scopes) for i in range(3)]}


def main():
    start = perf_counter()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("literal", "envelope"))
    stage = parser.parse_args().stage
    panels, chart = load_inputs()
    report = literal(panels, chart) if stage == "literal" else envelope(panels, chart)
    print(json.dumps({"wall_seconds": perf_counter() - start, **report}))


if __name__ == "__main__":
    main()
