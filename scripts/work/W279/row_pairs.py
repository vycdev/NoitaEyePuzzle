"""W279 follow-up with fixed physical row-pair resets and aligned-block nulls."""

import csv
import hashlib
import io
import json
import random
import time
from collections import Counter
from itertools import accumulate, cycle, groupby

import replay
import trial

MENU = tuple(setting for setting in trial.MENU if setting[2] == "subtract")
SEED = 20261203280
OUTPUT = trial.OUTPUT.with_name("row_pair_outputs.json")
RECEIPT = trial.RECEIPT.with_name("row_pairs.json")


def ranges(lengths):
    ends = list(accumulate(lengths, initial=0))
    return list(zip(ends[:-1], ends[1:]))


def physical_ranges(rows):
    pupils = [len(top) + len(bottom) for top, bottom in zip(rows[::2], rows[1::2])]
    assert all(count % 3 == 0 for count in pupils)
    lengths = [count // 3 for count in pupils]
    lengths[0] -= 1
    return ranges(length for length in lengths if length)


def csv_ranges(csv_bytes):
    bodies = {name: [] for name in trial.NAMES}
    for cell in csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))):
        if int(cell["index"]) != 0:
            bodies[cell["message"]].append(int(cell["row_pair"]))
    return {name: ranges(len(list(group)) for _, group in groupby(pairs))
            for name, pairs in bodies.items()}


def decode_and_verify(panel, spans, setting, chart):
    text = "".join(trial.decode(panel.raw[start + 1:end + 1], setting, chart) for start, end in spans)
    width, endian, _ = setting
    from_physics = physical_ranges(panel.rows)
    assert spans == from_physics and len(text) == len(panel.raw) - 1
    reencoded = [panel.raw[0]]
    for start, end in from_physics:
        reencoded.extend(replay.encode(text[start:end], width, endian, -111, True, chart))
    assert reencoded == panel.raw
    assert replay.render_pupils(reencoded, list(map(len, panel.rows)), panel.sites) == panel.rows
    return text


def plant_geometry(length):
    chunks = []
    remaining = length
    for size in cycle((7, 9, 11)):
        chunks.append(min(size, remaining))
        remaining -= chunks[-1]
        if remaining == 0:
            return chunks


def qualify():
    chart = list(range(82)) + [124]
    coverage = {width: set() for width, _, _ in MENU}
    wrong_resets = Counter()
    counts = Counter()
    for case in range(12):
        texts = (trial.PLANT_EN[:120 + case], trial.PLANT_FI[:120 + (case + 6) % 12])
        for width, endian, mode in MENU:
            setting = width, endian, mode
            for plain in texts:
                sizes = plant_geometry(len(plain) + 1)
                spans = ranges([sizes[0] - 1] + sizes[1:])
                raw = [123]
                for start, end in spans:
                    raw.extend(replay.encode(plain[start:end], width, endian, -111, True, chart))
                    coverage[width].add((end - start) % width)
                rows = []
                for start, end in ranges(sizes):
                    rows.extend(trial.synthetic_rows(raw[start:end]))
                sites = replay.pupil_sites(rows)
                assert replay.read_pupils(rows, sites) == raw
                assert decode_and_verify(trial.Panel(raw, rows, sites), spans, setting, chart) == plain
                wrong_resets[setting] += int(trial.decode(raw[1:], setting, chart) != plain)
                counts["planted_body_settings"] += 1
                counts["planted_pupils"] += len(raw) * 3
    assert len(wrong_resets) == len(MENU) and min(wrong_resets.values()) >= 1
    assert all(remainders == set(range(width)) for width, remainders in coverage.items())
    return {**counts, "wrong_body_reset_by_setting": [wrong_resets[s] for s in MENU],
            "tail_remainders": {width: sorted(values) for width, values in coverage.items()}}


def block_slices(spans, width):
    return [slice(block, min(block + width, end))
            for start, end in spans for block in range(start, end, width)]


def shuffled_blocks(panel, spans, width, rng):
    body = panel.raw[1:]
    slices = block_slices(spans, width)
    candidates = [s for s in slices if s.start >= trial.PREFIX and s.stop - s.start == width]
    blocks = [tuple(body[s]) for s in candidates]
    expected = Counter(blocks)
    seed = rng.getrandbits(64)
    local = random.Random(seed)
    for attempt in range(1, 10001):
        local.shuffle(blocks)
        shuffled = body.copy()
        for s, block in zip(candidates, blocks):
            shuffled[s] = block
        if any(a == b for a, b in zip(shuffled, shuffled[1:])):
            continue
        assert shuffled[:trial.PREFIX] == body[:trial.PREFIX]
        assert Counter(shuffled) == Counter(body)
        assert Counter(tuple(shuffled[s]) for s in candidates) == expected
        assert all(shuffled[s] == body[s] for s in slices if s not in candidates)
        raw = [panel.raw[0]] + shuffled
        rows = replay.render_pupils(raw, list(map(len, panel.rows)), panel.sites)
        assert replay.read_pupils(rows, panel.sites) == raw
        return trial.Panel(raw, rows, panel.sites), [seed, attempt], sum(
            a != b for a, b in zip(shuffled, body)
        )
    raise RuntimeError("could not find a no-double block permutation")


def carry_footprint(eyes, body_outputs, chart):
    footprint = []
    menu = [tuple(setting) for setting in body_outputs["menu"]]
    for width, endian, mode in MENU:
        packed = body_outputs["eyes"][menu.index((width, endian, mode))]
        separate = body_outputs["eyes"][menu.index((width, endian, "digitwise"))]
        cells = [0] * width
        altered = [0] * width
        spectrum = Counter()
        palette_delta = 0
        for name, panel in eyes.items():
            body = panel.raw[1:]
            for start in range(0, len(body), width):
                block = body[start:start + width]
                order = list(range(len(block)))
                if endian == "big":
                    order.reverse()
                changed = 0
                for place, column in enumerate(order):
                    lower = sum(chart.index(block[other]) * 83 ** j
                                for j, other in enumerate(order[:place]))
                    borrow = lower < 111 % (83 ** place)
                    signed_packed = packed[name][start + column]
                    digitwise = separate[name][start + column]
                    assert (trial.ALPHABET.index(digitwise) - trial.ALPHABET.index(signed_packed)) % 83 == borrow
                    cells[place] += 1
                    altered[place] += borrow
                    changed += borrow
                    palette_delta += (signed_packed in trial.HEAD) - (digitwise in trial.HEAD)
                spectrum[changed] += 1
        footprint.append({"setting": (width, endian, mode), "cells_by_place_low_first": cells,
                          "changes_by_place_low_first": altered, "blocks_by_changes": dict(spectrum),
                          "palette_delta": palette_delta})
    return footprint


def main():
    start = time.perf_counter()
    qualification = qualify()
    csv_bytes, physical_bytes = trial.CSV.read_bytes(), trial.PHYSICAL.read_bytes()
    baseline = json.loads(trial.RECEIPT.read_bytes())
    body_bytes = trial.OUTPUT.read_bytes()
    assert baseline["input_sha256"] == {str(path.relative_to(trial.ROOT)): hashlib.sha256(data).hexdigest()
                                        for path, data in ((trial.CSV, csv_bytes), (trial.PHYSICAL, physical_bytes))}
    assert hashlib.sha256(body_bytes).hexdigest() == baseline["outputs"]["sha256"]
    body_outputs = json.loads(body_bytes)
    eyes = trial.read_eye(csv_bytes, physical_bytes)
    spans = csv_ranges(csv_bytes)
    chart = baseline["chart"]
    footprint = carry_footprint(eyes, body_outputs, chart)
    rng = random.Random(SEED)
    records = []
    output = []
    for setting in MENU:
        texts = {name: decode_and_verify(panel, spans[name], setting, chart) for name, panel in eyes.items()}
        draws, nulls, changes = [], [], []
        counts = {name: sum(char in trial.HEAD for char in text) for name, text in texts.items()}
        for _ in range(trial.NULL_COUNT):
            packet, trace, changed = {}, {}, {}
            for name, panel in eyes.items():
                control, trace[name], changed[name] = shuffled_blocks(panel, spans[name], setting[0], rng)
                packet[name] = decode_and_verify(control, spans[name], setting, chart)
                assert sum(char in trial.HEAD for char in packet[name]) == counts[name]
            draws.append(trace)
            nulls.append(packet)
            changes.append(sum(changed.values()))
        baseline_texts = body_outputs["eyes"][body_outputs["menu"].index(list(setting))]
        records.append({"setting": setting, "palette_by_body": counts, "eye_palette": sum(counts.values()),
                        "null_palette_all_draws": sum(counts.values()), "read_draw_one_based": 1,
                        "diff_vs_body_reset": sum(a != b for name, text in texts.items()
                                                  for a, b in zip(text, baseline_texts[name])),
                        "null_changed_body_cells": changes, "null_draw_trace": draws})
        output.append({"setting": setting, "eyes": texts, "nulls": nulls})
    digest = trial.write_json(OUTPUT, output)
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 1 — Reset at physical row-pair seams", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n## Limits", 1)[0].strip()
    receipt = {"protocol_sha256": hashlib.sha256(protocol.encode("utf-8")).hexdigest(),
               "input_sha256": baseline["input_sha256"], "qualification": qualification,
               "eye_row_pair_spans": spans, "master_seed": SEED, "baseline_carry_footprint": footprint,
               "settings": records, "exact_eye_replays": len(MENU) * len(eyes),
               "exact_null_replays": len(MENU) * len(eyes) * trial.NULL_COUNT,
               "output": {"path": str(OUTPUT.relative_to(trial.ROOT)), **digest},
               "runtime_seconds": time.perf_counter() - start}
    trial.write_json(RECEIPT, receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "settings"}, indent=2))
    for record in records:
        print(record["setting"], record["eye_palette"], record["diff_vs_body_reset"],
              min(record["null_changed_body_cells"]), max(record["null_changed_body_cells"]))


if __name__ == "__main__":
    main()
