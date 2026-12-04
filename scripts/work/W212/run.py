"""Generate matched controls, seal selections, and run the fixed W212 comparison."""

import argparse
from collections import Counter
import csv
import hashlib
import json
import random
import subprocess
import time

from linked import (
    LABELS, LENGTHS, MODES, ORDER, PAIRS, ROOT, TRAIN, TRANSFER,
    panel_slice, select, summarize_rows, transfer,
)


GEN = ROOT / "generated/work_W212"
RESULTS = ROOT / "results/work/W212"
DATA = ROOT / "data/derived"
ARMS = ("linked", "detached")
PATTERNS = {"P01": (25, 22), "P02": (25, 20), "P09": (34, 27), "P18": (33, 27)}


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, sort_keys=True, separators=(",", ":"))
        handle.write("\n")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rng_for(*parts):
    key = "/".join(map(str, ("W212", *parts))).encode("utf-8")
    return random.Random(int.from_bytes(hashlib.sha256(key).digest(), "big"))


def no_double(seq):
    return all(a != b for a, b in zip(seq, seq[1:]))


def source_tokens(rng, width, distinct):
    alphabet = [0, 1, *rng.sample(range(2, 80), distinct - 2)]
    source = rng.sample(alphabet, len(alphabet))
    for _ in range(width - distinct):
        source.append(rng.choice([letter for letter in alphabet if letter != source[-1]]))
    return source


def put(seq, start, values):
    assert 0 <= start <= len(seq) - len(values)
    assert all(value is None for value in seq[start:start + len(values)])
    seq[start:start + len(values)] = values


def make_plant(case):
    rng = rng_for("qualification", case)
    pool = sorted(rng.sample(LABELS, 3))
    ordinary = [value for value in LABELS if value not in pool]
    charts = {body: rng.sample(ordinary, len(ordinary)) for body in ORDER}
    fixed = {body: [None] * length for body, length in zip(ORDER, LENGTHS)}
    for name, geometry in PATTERNS.items():
        while True:
            source = source_tokens(rng, *geometry)
            # With a following retained cell, a left halo always ends in token 1.
            if source[0] != 1 or name in ("P01", "P18"):
                break
        for leg in PAIRS[name]:
            put(fixed[leg.body], leg.core[0], [charts[leg.body][token] for token in source])
    keys = sorted({(leg.body, leg.halo) for legs in PAIRS.values() for leg in legs})
    train_keys = {(leg.body, leg.halo) for name in TRAIN for leg in PAIRS[name]}
    while True:
        markers = {key: rng.choice(pool) for key in keys}
        if {markers[key] for key in train_keys} == set(pool):
            break
    active = {body for body, _ in keys}
    for body in ORDER:
        if body not in active:
            continue
        marker_run = [rng.choice(pool)]
        for _ in range(2):
            marker_run.append(rng.choice([value for value in pool if value != marker_run[-1]]))
        fill = rng.sample(ordinary, 3)
        put(fixed[body], 8, marker_run + fill)
    linked = {body: cells.copy() for body, cells in fixed.items()}
    detached = {body: cells.copy() for body, cells in fixed.items()}
    retained = {}
    for body, (lo, hi) in keys:
        clean = charts[body][:2]
        options = [(start, filler) for start in range(2) for filler in ordinary if filler not in clean]
        rng.shuffle(options)
        for start, filler in options:
            block = [markers[(body, (lo, hi))], filler]
            observed = clean[:start] + block + clean[start:]
            control = observed.copy()
            control[start + 1], control[start + 2] = control[start + 2], control[start + 1]
            before = linked[body][lo - 1]
            after = linked[body][hi]
            if not all(no_double([before, *row, after]) for row in (observed, control)):
                continue
            put(linked[body], lo, observed)
            put(detached[body], lo, control)
            retained[(body, (lo, hi))] = [i for i in range(lo, hi) if i not in (lo + start, lo + start + 1)]
            break
        else:
            raise RuntimeError(f"No valid matched placement in case {case}, {body}, {lo}")
    for body in ORDER:
        for pos, value in enumerate(linked[body]):
            if value is not None:
                continue
            banned = set()
            for panel in (linked, detached):
                if pos > 0:
                    banned.add(panel[body][pos - 1])
                if pos + 1 < len(panel[body]):
                    banned.add(panel[body][pos + 1])
            value = rng.choice([glyph for glyph in ordinary if glyph not in banned])
            linked[body][pos] = detached[body][pos] = value
        assert no_double(linked[body]) and no_double(detached[body])
        assert Counter(linked[body]) == Counter(detached[body])
    truth = {"pool": pool, "retained": {
        name: [retained[(leg.body, leg.halo)] for leg in PAIRS[name]] for name in PAIRS
    }}
    return {"linked": linked, "detached": detached}, truth


def grade_positive(selection, prediction, truth):
    nominee = selection["modes"]["linked"]["nominee"]
    if nominee is None or list(nominee) != truth["pool"]:
        return False
    for name, row in prediction["trials"]["linked"].items():
        if row["reason"] != "pass":
            return False
        if [leg["kept"] for leg in row["legs"]] != truth["retained"][name]:
            return False
    return True


def qualify():
    start = time.perf_counter()
    cpu = time.process_time()
    panels, truth = zip(*(make_plant(case) for case in range(1, 25)))
    dump(GEN / "qualification_panels.json", panels)
    dump(GEN / "qualification_truth.json", truth)
    trained = [{arm: select(panel_slice(pair[arm], TRAIN)) for arm in ARMS} for pair in panels]
    dump(GEN / "qualification_training.json", trained)
    predicted = [{arm: transfer(panel_slice(pair[arm], TRANSFER), training[arm]) for arm in ARMS}
                 for pair, training in zip(panels, trained)]
    dump(GEN / "qualification_transfer.json", predicted)
    rows = []
    for case, (pair, selection, prediction, answers) in enumerate(zip(panels, trained, predicted, truth), 1):
        planted = {"modes": {mode: {"nominee": answers["pool"]} for mode in MODES}}
        detached_oracle = transfer(panel_slice(pair["detached"], TRANSFER), planted)
        rows.append({
            "case": case,
            "exact": grade_positive(selection["linked"], prediction["linked"], answers),
            "decoy_call": prediction["detached"]["passes"]["linked"] == 2,
            "decoy_oracle": detached_oracle["passes"]["linked"],
            "selections": {arm: {mode: selection[arm]["modes"][mode]["nominee"]
                                 for mode in MODES} for arm in ARMS},
            "transfer": {arm: prediction[arm]["passes"] for arm in ARMS},
        })
    exact = sum(row["exact"] for row in rows)
    detached = sum(row["decoy_call"] for row in rows)
    receipt = {
        "utc": utc(),
        "exact": exact,
        "detached": detached,
        "qualified": exact >= 18 and detached <= 2,
        "detached_oracle_two": sum(row["decoy_oracle"] == 2 for row in rows),
        "rows": rows,
        "seals": {stage: sha(GEN / f"qualification_{stage}.json")
                  for stage in ("panels", "truth", "training", "transfer")},
        "seconds": time.perf_counter() - start,
        "cpu_seconds": time.process_time() - cpu,
    }
    dump(RESULTS / "qualification.json", receipt)
    print({key: value for key, value in receipt.items() if key not in ("rows", "seals")}, flush=True)


def message_name(body):
    side = "east" if body[0] == "E" else "west"
    return side + body[1:]


def read_eye():
    records = load(DATA / "messages.json")["messages"]
    csv_values = {message_name(body): [] for body in ORDER}
    with (DATA / "trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            sequence = csv_values[row["message"]]
            assert int(row["index"]) == len(sequence)
            sequence.append(int(row["value"]))
    bodies = {}
    for body, length in zip(ORDER, LENGTHS):
        name = message_name(body)
        raw = records[name]["values"]
        assert raw == csv_values[name] and len(raw) == length + 1
        bodies[body] = raw[1:]
        assert no_double(bodies[body])
    assert set().union(*map(set, bodies.values())) == set(LABELS)
    return bodies


def core_mask():
    fixed = {body: set() for body in ORDER}
    for legs in PAIRS.values():
        for leg in legs:
            fixed[leg.body].update(range(*leg.core))
    return fixed


def null_body(body, glyphs, fixed, draw):
    rng = rng_for("eye-null", draw, body)
    movable = [i for i in range(len(glyphs)) if i not in fixed]
    bag = [glyphs[i] for i in movable]
    answer = glyphs.copy()
    for attempt in range(1, 100_001):
        rng.shuffle(bag)
        for i, glyph in zip(movable, bag):
            answer[i] = glyph
        if no_double(answer):
            return answer, attempt
    raise RuntimeError(f"No acceptance for null {draw}, body {body}")


def evaluate_eye():
    start = time.perf_counter()
    cpu = time.process_time()
    assert load(RESULTS / "qualification.json")["qualified"]
    observed = read_eye()
    fixed = core_mask()
    panels, attempts = [observed], []
    for draw in range(1, 400):
        panel, row = {}, {}
        for body in ORDER:
            panel[body], row[body] = null_body(body, observed[body], fixed[body], draw)
        panels.append(panel)
        attempts.append(row)
    dump(GEN / "eye_and_null_panels.json", panels)
    dump(GEN / "eye_null_attempts.json", attempts)
    training = [select(panel_slice(panel, TRAIN)) for panel in panels]
    dump(GEN / "eye_and_null_training.json", training)
    predictions = [transfer(panel_slice(panel, TRANSFER), row) for panel, row in zip(panels, training)]
    dump(GEN / "eye_and_null_transfer.json", predictions)
    observed_score = predictions[0]["passes"]["linked"]
    extreme = sum(pred["passes"]["linked"] >= observed_score for pred in predictions[1:])
    constant = predictions[0]["passes"]
    receipt = {
        "utc": utc(),
        "observation": {"training": training[0], "transfer": predictions[0]},
        "null_draws": len(attempts),
        "null_attempts": sum(sum(row.values()) for row in attempts),
        "largest_body_attempt": max(max(row.values()) for row in attempts),
        "fixed_cells": {body: len(fixed[body]) for body in ORDER},
        "null_score_histograms": summarize_rows([{"transfer": pred} for pred in predictions[1:]]),
        "null_training_unique": {mode: sum(row["modes"][mode]["nominee"] is not None
                                          for row in training[1:]) for mode in MODES},
        "null_map_opportunities": {
            name: dict(sorted(Counter(row["map_opportunities"][name] for row in rows[1:]).items()))
            for rows, names in ((training, TRAIN), (predictions, TRANSFER)) for name in names
        },
        "extreme": extreme,
        "inclusive_tail": (1 + extreme) / 400,
        "lead": observed_score == 2
        and observed_score > max(constant["constant"], constant["constant_linked_pool"])
        and 1 + extreme <= 20,
        "inputs": {name: sha(DATA / name) for name in ("messages.json", "trigrams.csv")},
        "seals": {stage: sha(GEN / f"eye_and_null_{stage}.json")
                  for stage in ("panels", "training", "transfer")},
        "seconds": time.perf_counter() - start,
        "cpu_seconds": time.process_time() - cpu,
    }
    dump(RESULTS / "eye.json", receipt)
    print({key: value for key, value in receipt.items() if key not in ("seals", "inputs")}, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "eye"))
    args = parser.parse_args()
    {"qualify": qualify, "eye": evaluate_eye}[args.stage]()
