"""Independent W258 replay using physical rows, offset arithmetic and pair comparisons."""

import argparse
import csv
import itertools
import json
from collections import Counter
from pathlib import Path
from random import Random
import time


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W258"
BASE_SHORT = "FUR MICH VND ALLE MIN ERBEN"
BASE_LONG = "FUR MICH VND FUR ALLE MIN ERBEN"
READERS = ("occurrence", "event", "stationary")


def physical():
    messages = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    table = {}
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        csv_rows = csv.reader(handle)
        assert next(csv_rows) == ["message", "index", "row_pair", "type", "digits_base5", "value"]
        for name, position, row, kind, digits, number in csv_rows:
            key = name, int(position)
            assert key not in table
            table[key] = int(row), kind, digits, int(number)
    observed = {}
    for name, block in messages.items():
        assert block["rendered_stream"].endswith("5")
        rows = block["rendered_stream"][:-1].split("5")
        assert [[int(d) for d in row] for row in rows] == block["rows"]
        assert len(rows) % 2 == 0
        labels = []
        for row_index, (upper, lower) in enumerate(zip(rows[::2], rows[1::2])):
            assert (len(upper) + len(lower)) % 3 == 0
            for upper_chunk, lower_chunk in zip(itertools.zip_longest(*[iter(upper)] * 3),
                                                itertools.zip_longest(*[iter(lower)] * 3)):
                upward = "".join((upper_chunk[0], upper_chunk[1], lower_chunk[0]))
                entries = [("up", upward)]
                if upper_chunk[2] is not None:
                    downward = "".join((lower_chunk[2], lower_chunk[1], upper_chunk[2]))
                    entries.append(("down", downward))
                else:
                    assert lower_chunk[1:] == (None, None)
                for kind, digits in entries:
                    number = int(digits, 5)
                    assert (row_index, kind, digits, number) == table.pop((name, len(labels)))
                    labels.append(number)
        assert labels == block["values"]
        short_name = name.replace("east", "E").replace("west", "W")
        observed[short_name] = labels[1:]
    assert not table
    return observed


def atlas_placements(offsets=range(-2, 3), independent=False):
    path = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
    for line in path.read_text().split("## Passage table", 1)[1].split("## Context termination table", 1)[0].splitlines():
        fields = line.strip("|").split("|")
        id_ = fields[0].strip()
        if len(id_) != 3 or not id_.startswith("P") or not id_[1:].isdigit():
            continue
        endpoints = []
        for leg in fields[1].split("/"):
            body, interval = leg.split()
            start, end = map(int, interval.strip("[)").split(","))
            endpoints.append((body, start, end))
        assert endpoints[1][1] - endpoints[0][1] == int(fields[2])
        assert all(end - start == int(fields[3]) for _, start, end in endpoints)
        left, right = endpoints
        for displacement in offsets:
            for other in (offsets if independent else (displacement,)):
                legs = [[left[0], left[1] + displacement], [right[0], right[1] + other]]
                for short_first in (True, False):
                    key = [id_, displacement, other, short_first] if independent else [id_, displacement, short_first]
                    yield key, legs if short_first else legs[::-1]


def source_rows(texts, mode):
    rows = []
    for leg, text in enumerate(texts):
        for index, letter in enumerate(text):
            if mode == "occurrence":
                phase = text[:index].count(letter) & 1
            elif mode == "event":
                phase = index & 1
            else:
                phase = 0
            cutoff = 14 + 3 * leg
            phase_name = "slot" if leg == 1 and 10 <= index < 13 else (
                "training" if index < cutoff else "suffix"
            )
            rows.append((leg, index, letter + str(phase), phase_name))
    return rows


def clashes(labelled, indices, tags):
    for right_order, right in enumerate(indices):
        previous = indices[:right_order]
        splits = [left for left in previous if tags[left] == tags[right] and labelled[left] != labelled[right]]
        if splits:
            return ["split", splits[0], right]
        collisions = [left for left in previous if tags[left] != tags[right] and labelled[left] == labelled[right]]
        if collisions:
            return ["collision", collisions[0], right]
    return None


def trial(bodies, legs, rows):
    for text_length, (body, start) in zip((22, 25), legs):
        if start < 0 or start + text_length > len(bodies[body]):
            return {"stage": "boundary", "score": 0}
    tags = [row[2] for row in rows]
    observed = [bodies[legs[leg][0]][legs[leg][1] + index] for leg, index, _, _ in rows]
    training, suffix, slot = [[i for i, row in enumerate(rows) if row[3] == part]
                               for part in ("training", "suffix", "slot")]
    conflict = clashes(observed, training, tags)
    if conflict:
        return {"stage": "training", "conflict": conflict, "score": 0}
    suffix_references = [(train, hold) for hold in suffix
                         for train in [next((i for i in training if tags[i] == tags[hold]), None)]
                         if train is not None]
    forecast_mismatches = [[train, hold] for train, hold in suffix_references if observed[train] != observed[hold]]
    if forecast_mismatches:
        return {"stage": "forecast", "mismatches": forecast_mismatches, "score": 0}
    conflict = clashes(observed, training + suffix + slot, tags)
    if conflict:
        return {"stage": "residual", "conflict": conflict, "score": 0}
    count = len(suffix_references)
    distinct = len({tags[hold] for _, hold in suffix_references})
    return {"stage": "full", "forecast_cells": count, "forecast_tags": distinct,
            "score": count if count >= 4 and distinct >= 2 else 0}


def compare_menu(bodies, positions, specs, target, detailed=False):
    summary = {}
    for mode, rows in specs.items():
        trials = [{"layout": key, "legs_short_long": legs, **trial(bodies, legs, rows)}
                  for key, legs in positions]
        expected = target[mode]
        full = [example for example in trials if example["stage"] == "full"]
        assert Counter(example["stage"] for example in trials) == expected["stage_counts"]
        assert max(example["score"] for example in trials) == expected["score"]
        assert (trials if detailed else full) == expected["rows"]
        summary[mode] = {"candidates": len(trials), "full": len(full), "score": expected["score"]}
    return summary


def plant_audit(positions, specs):
    path = ROOT / "generated/work_W258/plants.json"
    records = json.loads(path.read_text())
    receipts = json.loads((RESULTS / "plants.json").read_text())["rows"]
    draws = list(positions)
    Random(258001).shuffle(draws)
    audited = Counter()
    for plant, receipt, (layout, legs) in zip(records, receipts, draws[:16]):
        assert len(set(plant["chart"].values())) == len(plant["chart"]) == 52
        assert layout == receipt["layout"] == plant["layout"] and legs == plant["legs_short_long"]
        bodies, chart = plant["bodies"], plant["chart"]
        for leg, index, tag, _ in specs["occurrence"]:
            body, start = legs[leg]
            assert bodies[body][start + index] == chart[tag]
            audited["reencoded_positions"] += 1
        control_bodies = plant["control_bodies"]
        edits = []
        for body, glyphs in bodies.items():
            comparison = control_bodies[body]
            assert len(glyphs) == len(comparison)
            for data in (glyphs, comparison):
                assert all(a != b for a, b in zip(data, data[1:]))
            edits.extend([body, i, a, b] for i, (a, b) in enumerate(zip(glyphs, comparison)) if a != b)
        assert edits == [plant["mutation"]]
        assert trial(control_bodies, legs, specs["occurrence"]) == receipt["intentional_break"]
        for arm, packet in [("positive", bodies), ("chart_break", control_bodies)]:
            target = {mode: result[arm] for mode, result in receipt["models"].items()}
            compare_menu(packet, positions, specs, target)
            audited["placements"] += len(positions) * len(specs)
        audited["plant_pairs"] += 1
    assert audited["plant_pairs"] == len(records) == len(receipts) == 16
    return dict(audited)


def eye_audit(positions, specs):
    bodies = physical()
    eye = json.loads((RESULTS / "eye.json").read_text())
    actual = compare_menu(bodies, positions, specs, eye["observed"], detailed=True)
    for mode, rows in specs.items():
        train_tags = {tag for _, _, tag, kind in rows if kind == "training"}
        forecast_positions = [i for i, (_, _, tag, kind) in enumerate(rows)
                              if kind == "suffix" and tag in train_tags]
        assert eye["model_forecasts"][mode] == {
            "indices_short_then_long": forecast_positions,
            "distinct_tags": len({rows[i][2] for i in forecast_positions}),
        }
    tails = dict.fromkeys(READERS, 1)
    for draw, receipt in enumerate(eye["nulls"]):
        seed = 258300 + draw
        assert receipt["seed"] == seed
        rng = Random(seed)
        table = {word: "".join(rng.sample(list(word), len(word))) for word in BASE_SHORT.split()}
        clauses = ["".join(table[word] for word in line.split()) for line in (BASE_SHORT, BASE_LONG)]
        assert receipt["clauses"] == clauses
        cases = {mode: source_rows(clauses, mode) for mode in READERS}
        review = compare_menu(bodies, positions, cases, receipt["models"])
        for mode, stats in review.items():
            tails[mode] += stats["score"] >= actual[mode]["score"]
    assert len(eye["nulls"]) == 199
    assert tails == eye["tail_numerator"] and eye["tail_denominator"] == 200
    return {"physical_values_including_frame": sum(map(len, bodies.values())) + len(bodies),
            "main": actual, "text_nulls": len(eye["nulls"]),
            "null_placements": len(eye["nulls"]) * len(positions) * len(specs), "tail_numerator": tails}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plants", "eye"))
    args = parser.parse_args()
    started = time.monotonic()
    positions = list(atlas_placements())
    assert len(positions) == 180
    texts = [line.replace(" ", "") for line in (BASE_SHORT, BASE_LONG)]
    specs = {mode: source_rows(texts, mode) for mode in READERS}
    outcome = plant_audit(positions, specs) if args.stage == "plants" else eye_audit(positions, specs)
    outcome["seconds"] = time.monotonic() - started
    (RESULTS / f"replay_{args.stage}.json").write_text(json.dumps(outcome, indent=2) + "\n")


if __name__ == "__main__":
    main()
