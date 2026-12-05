"""Run the four supplied W377 masks and paired shared-order controls."""

import hashlib
import json
import math
import random
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from functools import lru_cache
from pathlib import Path
from time import perf_counter, process_time

from corpus import NAMES, triangles

from . import replay


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W060"))
from gate import EDITIONS, halves
from solver import ALPHABET, HEAD, LENGTHS, MODULUS, likelihood_table
sys.path.pop(0)

RESULTS = ROOT / "results/work/W377"
BULK = ROOT / "generated/work_W377"
SOURCE = ROOT / "notes/gather/GATHER_2213.md"
MESSAGES = ROOT / "data/derived/messages.json"
TRIGRAMS = ROOT / "data/derived/trigrams.csv"
TITLES = (
    "The Salt", "Our Matter", "Hermes Bird", "White Eagle", "The Green Lion",
    "Red Lion", "Celestial Ruby", "Magnesia", "The Vessel of the Philosophers",
)
CANONICAL = tuple(range(9))
MASKS = (("forward+", False, 1), ("forward-", False, -1),
         ("reverse+", True, 1), ("reverse-", True, -1))
PALETTE = HEAD + ".,!?;:'\"-"
PALETTE_RUN = re.compile("[" + re.escape(PALETTE) + "]+")
PLANT_CHART = tuple(c for c in range(125) if c % 3 != 1)
PLANT_WIDTHS = (13, 18, 19, 23, 24, 25, 17)
PLANT_FRAME_PREFIX = (0, 1, 25, 26, 82, 83, 84, 124, 66)
PLANT_SEED = 377060
FRAME_SEED = 377061
SHUFFLE_SEED = 20261205377
N_SHUFFLES = 99


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def pin(path):
    content = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(content),
            "sha256": hashlib.sha256(content).hexdigest()}


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def wheel_bank():
    wheels = []
    for title in TITLES:
        letters = re.sub("[^A-Z]", "", unicodedata.normalize("NFC", title).upper())
        wheel = "".join(dict.fromkeys(letters + ALPHABET))
        assert len(wheel) == MODULUS and set(wheel) == set(ALPHABET)
        wheels.append(wheel)
    assert len(set(wheels)) == 9
    return tuple(wheels)


@lru_cache(maxsize=None)
def inverse(wheel, displacement):
    return tuple((wheel.index(char) - displacement) % MODULUS for char in ALPHABET)


def decode(values, columns, chart_ranks, order, sign, wheels):
    assert len(values) == len(columns)
    displacement = sign * values[0] % MODULUS
    inverse_rows = [inverse(wheels[i], displacement) for i in order]
    return tuple(inverse_rows[col % 9][chart_ranks[value]]
                 for value, col in zip(values[1:], columns[1:]))


def read_json_panel(panel):
    columns = []
    for index, item in enumerate(panel["trigrams"]):
        assert index == item["index"]
        coords = item["coordinates"]
        assert {row // 2 for row, _ in coords} == {item["row_pair"]}
        assert [panel["rows"][row][col] for row, col in coords] == item["digits"]
        columns.append(min(col for _, col in coords))
    values = panel["values"]
    assert values == [item["value"] for item in panel["trigrams"]]
    return columns, values


def supplied_eye():
    panels = json.loads(MESSAGES.read_text(encoding="utf-8"))["messages"]
    assert set(panels) == set(NAMES)
    with TRIGRAMS.open(encoding="utf-8", newline="") as stream:
        csv_panels = replay.csv_panels(stream, NAMES)
    decoded_geometry = {}
    labels = set()
    for name in NAMES:
        panel = panels[name]
        columns, values = read_json_panel(panel)
        rows, csv_columns, csv_values = replay.unpack(csv_panels[name])
        assert columns == csv_columns and values == csv_values
        assert rows == panel["rows"]
        assert "".join("".join(map(str, row)) + "5" for row in rows) == panel["rendered_stream"]
        for item, (pair, kind, _) in zip(panel["trigrams"], csv_panels[name]):
            assert (item["row_pair"], item["type"]) == (pair, kind)
        assert values[1] == 66
        labels.update(values[1:])
        decoded_geometry[name] = (columns, values, rows, csv_panels[name])
    assert len(labels) == MODULUS
    assert tuple(len(decoded_geometry[name][1]) - 1 for name in NAMES) == LENGTHS
    return decoded_geometry, tuple(sorted(labels))


def plot_widths(length, phase):
    widths = []
    while length:
        next_width = min(length, PLANT_WIDTHS[phase % len(PLANT_WIDTHS)])
        widths.append(next_width)
        length -= next_width
        phase += 1
    return widths


def plant_cases(heldout):
    rng = random.Random(PLANT_SEED)
    frame_rng = random.Random(FRAME_SEED)
    other_frames = [value for value in range(125) if value not in PLANT_FRAME_PREFIX]
    frames = iter(PLANT_FRAME_PREFIX + tuple(frame_rng.sample(other_frames, 63)))
    for language, source in heldout.items():
        used = []
        for replicate in range(4):
            case = replicate + (0 if language == "EN" else 4)
            for panel_index, length in enumerate(LENGTHS):
                for _ in range(1000):
                    start = rng.randrange(len(source) - length + 1)
                    end = start + length
                    if all(end <= lo or start >= hi for lo, hi in used):
                        break
                else:
                    raise ValueError("could not draw disjoint plant text")
                used.append((start, end))
                text = "".join(ALPHABET[rank] for rank in source[start:end])
                yield language, case, panel_index, start, text, next(frames)


def plant_audit(wheels, source_data, heldout):
    for wheel in wheels:
        for displacement in range(MODULUS):
            moved = replay.turned(wheel, displacement)
            ranks = inverse(wheel, displacement)
            assert [ranks[ALPHABET.index(c)] for c in moved] == list(range(MODULUS))

    chart_ranks = {glyph: rank for rank, glyph in enumerate(PLANT_CHART)}
    checked = []
    compared = Counter()
    for language, case, index, start, text, frame in plant_cases(heldout):
        widths = plot_widths(len(text) + 1, case + index)
        columns = [3 * (i // 2) + i % 2 for width in widths for i in range(width)]
        assert any(w % 2 for w in widths) and any(w >= 2 for w in widths)
        compared["ragged_row_pairs_before_mask"] += sum(w % 2 for w in widths)
        compared["full_row_pairs_before_mask"] += sum(w % 2 == 0 for w in widths)
        for mask, reverse, sign in MASKS:
            order = CANONICAL[::-1] if reverse else CANONICAL
            wire = replay.encode(text, columns[1:], frame, sign, order,
                                 source_data[2], source_data[1], PLANT_CHART)
            csv_panel = replay.pack(wire, widths)
            rows, reconstructed_columns, reconstructed_wire = replay.unpack(csv_panel)
            reconstructed = triangles(rows)
            json_columns, json_values = read_json_panel(
                {"trigrams": reconstructed, "rows": rows, "values": reconstructed_wire}
            )
            assert json_columns == reconstructed_columns == columns and json_values == wire
            plain = "".join(ALPHABET[rank] for rank in decode(
                json_values, json_columns, chart_ranks, order, sign, wheels
            ))
            assert plain == text
            assert replay.replay_rows(plain, reconstructed_columns, frame, sign, order,
                                      source_data, PLANT_CHART, csv_panel) == rows
            compared[f"{language}_{mask}_bodies"] += 1
            compared["canonical_characters"] += len(plain)
            compared["raw_trigrams"] += len(wire)
        checked.append({"language": language, "packet": case, "panel": NAMES[index],
                        "start": start, "length": len(text), "frame": frame, "widths": widths})
    return {"table_cells": 9 * MODULUS**2, **compared, "cases": checked}


def shuffle_orders():
    rng = random.Random(SHUFFLE_SEED)
    accepted = []
    seen = {CANONICAL}
    for attempt in range(1, 10001):
        pool = list(CANONICAL)
        rng.shuffle(pool)
        order = tuple(pool)
        key = min(order, order[::-1])
        if key in seen:
            continue
        accepted.append(order)
        seen.add(key)
        if len(accepted) == N_SHUFFLES:
            return accepted, attempt
    raise ValueError("could not draw the full disk order menu")


def describe(plain):
    return {
        "head_coverage": sum(c in HEAD for c in plain),
        "longest_palette_run": max((len(run[0]) for run in PALETTE_RUN.finditer(plain)), default=0),
    }


def score(ranks, tables):
    contexts = (a * MODULUS**2 + b * MODULUS + c
                for body in ranks for a, b, c in zip(body, body[1:], body[2:]))
    indices = tuple(contexts)
    return {language: math.fsum(table[i] for i in indices) for language, table in tables.items()}


def trial(geometry, chart, wheels, source_data, tables, base_order, draw, bulk):
    chart_ranks = {glyph: i for i, glyph in enumerate(chart)}
    outputs = []
    for mask, reverse, sign in MASKS:
        order = base_order[::-1] if reverse else base_order
        texts = {}
        decoded = []
        details = {}
        for name, (columns, values, rows, csv_panel) in geometry.items():
            ranks = decode(values, columns, chart_ranks, order, sign, wheels)
            plain = "".join(ALPHABET[rank] for rank in ranks)
            assert replay.replay_rows(plain, columns, values[0], sign, order, source_data,
                                      chart, csv_panel) == rows
            texts[name] = plain
            decoded.append(ranks)
            details[name] = describe(plain)
        scores = score(decoded, tables)
        report = {"draw": draw, "mask": mask, "order": order, "log_likelihoods": scores,
                  "best_score": max(scores.values()), "details": details}
        bulk.write(json.dumps({**report, "text": texts}, ensure_ascii=False) + "\n")
        outputs.append((report, texts))
    return outputs


def main():
    start_utc, start, cpu = utc(), perf_counter(), process_time()
    wheels = wheel_bank()
    source_data = replay.source(SOURCE)
    assert source_data == (TITLES, ALPHABET, wheels)
    editions = {language: halves(language) for language in ("EN", "FI")}
    tables = {language: likelihood_table(train) for language, (train, _) in editions.items()}
    plants = plant_audit(wheels, source_data, {k: v[1] for k, v in editions.items()})
    orders, attempts = shuffle_orders()
    geometry, chart = supplied_eye()
    out_path = BULK / "all_outputs.jsonl"

    def selected(entry):
        return {**entry[0], "text": entry[1]}

    with out_path.open("w", encoding="utf-8") as bulk:
        actual = trial(geometry, chart, wheels, source_data, tables, CANONICAL, 0, bulk)
        shuffles = [trial(geometry, chart, wheels, source_data, tables, order, i, bulk)
                    for i, order in enumerate(orders, 1)]
    best_actual = max(result[0]["best_score"] for result in actual)
    best_shuffle = [max(result[0]["best_score"] for result in entries) for entries in shuffles]
    names = {mask[0]: i for i, mask in enumerate(MASKS)}
    actual_packet_strings = {tuple(text.values()) for _, text in actual}
    assert len(actual_packet_strings) == 4
    files = [SOURCE, MESSAGES, TRIGRAMS, *EDITIONS.values(), Path(__file__).resolve(),
             Path(replay.__file__).resolve(), ROOT / "scripts/corpus.py",
             ROOT / "scripts/work/W060/gate.py", ROOT / "scripts/work/W060/solver.py",
             ROOT / "scripts/work/W304/replay.py"]
    report = {
        "start_utc": start_utc, "end_utc": utc(),
        "wall_seconds": perf_counter() - start, "cpu_seconds": process_time() - cpu,
        "python": sys.version.split()[0], "inputs_and_code": [pin(file) for file in files],
        "bulk": pin(out_path), "seed": SHUFFLE_SEED, "shuffle_attempts": attempts,
        "training_characters": {k: len(v[0]) for k, v in editions.items()},
        "plants": plants, "plant_seed": PLANT_SEED, "plant_frame_seed": FRAME_SEED,
        "geometry": {
            name: {"frame": values[0], "frame_column": columns[0], "length": len(values) - 1,
                   "row_widths": list(map(len, rows)), "slot_counts": [
                       sum(col % 9 == slot for col in columns[1:]) for slot in CANONICAL
                   ]}
            for name, (columns, values, rows, _) in geometry.items()
        },
        "wheel_bank": dict(zip(TITLES, wheels)), "chart": chart, "alphabet": ALPHABET,
        "actual": [selected(entry) for entry in actual],
        "selected_shuffles": {
            mask: selected(max((entries[index] for entries in shuffles),
                               key=lambda result: result[0]["best_score"]))
            for mask, index in names.items()
        },
        "actual_replay_bodies": len(actual) * len(geometry),
        "shuffle_replay_bodies": len(shuffles) * len(actual) * len(geometry),
        "raw_trigrams_replayed": (1 + len(shuffles)) * len(actual) * (sum(LENGTHS) + len(NAMES)),
        "paired_menu_tail": {"at_least_actual": sum(value >= best_actual for value in best_shuffle),
                             "draws": N_SHUFFLES, "includes_actual": True},
        "shuffle_reports": [[entry[0] for entry in entries] for entries in shuffles],
    }
    write_json(RESULTS / "trial.json", report)
    print(json.dumps({key: report[key] for key in ("start_utc", "end_utc", "wall_seconds",
                     "actual_replay_bodies", "shuffle_replay_bodies", "paired_menu_tail")}))


if __name__ == "__main__":
    main()
