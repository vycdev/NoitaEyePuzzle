"""Run the frozen W275 menu and its matched histogram controls."""

import csv
import hashlib
import io
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

import orbit
import qualify
import torus


ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "scripts/work/W156")]
from corpus import NAMES, triangles
from replay import read_physical, restore, synthetic_rows

CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
BULK = ROOT / "generated/work_W275"
RESULTS = ROOT / "results/work/W275"
MASTER_SEED = 20261203275
NULL_COUNT = 39
PREFIX = 24


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def save_json(path, data):
    raw = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    path.write_bytes(raw)
    return {"file": str(path.relative_to(ROOT)), "bytes": len(raw), "sha256": digest(raw)}


def no_double(values):
    return all(a != b for a, b in zip(values, values[1:]))


def read_inputs():
    csv_raw = CSV.read_bytes()
    json_raw = JSON.read_bytes()
    sequences = {name: [] for name in NAMES}
    for row in csv.DictReader(io.StringIO(csv_raw.decode("utf-8"))):
        seq = sequences[row["message"]]
        assert int(row["index"]) == len(seq)
        seq.append(int(row["value"]))
    physical = read_physical(csv_raw, json_raw)
    assert tuple(len(values) - 1 for values in sequences.values()) == qualify.LENGTHS
    for name in NAMES:
        assert sequences[name] == physical[name][2]
        assert sequences[name][1] == 66 and no_double(sequences[name][1:])
    chart = sorted({glyph for values in sequences.values() for glyph in values[1:]})
    assert len(chart) == len(torus.ALPHABET)
    pins = {str(path.relative_to(ROOT)): digest(raw) for path, raw in ((CSV, csv_raw), (JSON, json_raw))}
    return sequences, chart, physical, pins


def histogram_packet(sequences, seed):
    rng = random.Random(seed)
    packet = {}
    attempts = []
    for name in NAMES:
        values = sequences[name]
        prefix, suffix = values[:1 + PREFIX], values[1 + PREFIX:]
        for attempt in range(1, 10_001):
            shuffled = list(suffix)
            rng.shuffle(shuffled)
            if no_double([prefix[-1]] + shuffled):
                break
        else:
            raise RuntimeError(f"shuffle capped for {name} with seed {seed}")
        packet[name] = prefix + shuffled
        attempts.append(attempt)
        assert packet[name][:1 + PREFIX] == prefix
        assert Counter(packet[name][1:]) == Counter(values[1:])
        assert no_double(packet[name][1:])
    return packet, attempts


def matched_physical(packet, geometry):
    output = {}
    for name, sequence in packet.items():
        template, slots, _ = geometry[name]
        rows = restore(sequence, template, slots)
        reread = triangles(rows)
        assert [slot["value"] for slot in reread] == sequence
        output[name] = rows, reread, sequence
    return output


def run_menu(sequences, chart, physical, settings=torus.MENU):
    chart_index = {value: index for index, value in enumerate(chart)}
    bodies = {name: [chart_index[glyph] for glyph in values[1:]] for name, values in sequences.items()}
    summaries, outputs = {}, {}
    for setting in settings:
        label = setting.label
        palette_by_body, hits_by_body, max_skip_by_body = [], [], []
        texts = {}
        for name, values in sequences.items():
            text, skips = torus.decode(bodies[name], name, setting)
            reencoded = [values[0]] + orbit.encode(text, name.startswith("west"), setting.layout,
                                                    setting.swap_west, setting.sign, setting.axis, chart)
            rows, slots, expected = physical[name]
            assert reencoded == expected and restore(reencoded, rows, slots) == rows, (label, name)
            assert len(text) + 1 == len(values)
            palette_by_body.append(sum(letter in torus.PALETTE for letter in text))
            hits_by_body.append(sum(depth > 0 for depth in skips))
            max_skip_by_body.append(max(skips))
            texts[name] = text
        summaries[label] = {"palette": sum(palette_by_body), "palette_by_body": palette_by_body,
                            "hole_crossings_by_body": hits_by_body, "max_skips_by_body": max_skip_by_body}
        outputs[label] = texts
    return summaries, outputs


def readout(out_path, eye_outputs, selected):
    lines = []
    for setting in torus.MENU:
        label = setting.label
        for source, texts in (("Eye", eye_outputs[label]), selected[label]):
            lines.append(f"{label} | {source}")
            lines.extend(f"{name} {json.dumps(texts[name], ensure_ascii=False)}" for name in NAMES)
            lines.append("")
    raw = "\n".join(lines).encode("utf-8")
    out_path.write_bytes(raw)
    return {"file": str(out_path.relative_to(ROOT)), "bytes": len(raw), "sha256": digest(raw)}


def main():
    start = time.monotonic()
    maps = qualify.exhaustive()
    known = qualify.plants(NAMES, synthetic_rows, restore, triangles)
    assert len(known["packets"]) == 16
    print(f"Qualification passed in {time.monotonic() - start:.3f}s", flush=True)

    sequences, chart, geometry, pins = read_inputs()
    eye, eye_outputs = run_menu(sequences, chart, geometry)
    master = random.Random(MASTER_SEED)
    nulls, null_outputs = [], []
    for draw in range(1, NULL_COUNT + 1):
        seed = master.getrandbits(64)
        packet, attempts = histogram_packet(sequences, seed)
        summary, outputs = run_menu(packet, chart, matched_physical(packet, geometry))
        nulls.append({"draw": draw, "seed": seed, "attempts": attempts, "summaries": summary})
        null_outputs.append(outputs)
    selected, selected_records = {}, {}
    for setting in torus.MENU:
        label = setting.label
        best = max(nulls, key=lambda row: row["summaries"][label]["palette"])
        draw = best["draw"]
        selected[label] = (f"histogram null {draw}", null_outputs[draw - 1][label])
        selected_records[label] = {"draw": draw, "palette": best["summaries"][label]["palette"]}

    BULK.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    files = [save_json(BULK / "outputs.json", {"eye": eye_outputs, "histogram_nulls": null_outputs}),
             readout(BULK / "readout.txt", eye_outputs, selected)]
    receipt = {"input_sha256": pins, "body_lengths": dict(zip(NAMES, qualify.LENGTHS)),
               "raw_frames": [values[0] for values in sequences.values()], "chart": chart,
               "alphabet": torus.ALPHABET, "exhaustive": maps, "qualification": known,
               "primary_settings": [s.label for s in torus.PRIMARY],
               "one_axis_controls": [s.label for s in torus.CONTROLS], "eye": eye,
               "master_seed": MASTER_SEED, "histogram_nulls": nulls,
               "selected_nulls": selected_records, "generated": files,
               "verified_eye_bodies": len(eye) * len(NAMES),
               "verified_null_bodies": len(torus.MENU) * NULL_COUNT * len(NAMES)}
    save_json(RESULTS / "trial.json", receipt)
    print(f"Total runtime {time.monotonic() - start:.3f}s")


if __name__ == "__main__":
    main()
