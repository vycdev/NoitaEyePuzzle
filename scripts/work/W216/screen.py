"""Frozen W216 fixed-quote screen, seals, exact plants, and conditional nulls."""

from collections import Counter
import csv
from hashlib import sha256
from itertools import combinations, product
import json
from random import Random
import subprocess
from time import perf_counter

from replay import (
    HOLDOUT, LENGTHS, NAMES, RANKS, ROOT, TRAIN, core_positions,
    physical_raw, reference_layouts, reference_scan,
)


OUT = ROOT / "results/work/W216"
RAW_NAMES = dict(zip(("east1", "west1", "east2", "west2", "east3", "west3",
                      "east4", "west4", "east5"), NAMES))
ORDERS = {
    "documented": ("NULLIERGO", "SIQUIS", "DATUM"),
    "swapped": ("SIQUIS", "NULLIERGO", "DATUM"),
}
PAIRS = tuple(combinations(TRAIN, 2))
NULLS = 399


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def write_json(path, result):
    payload = (json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n").encode()
    path.write_bytes(payload)
    return sha256(payload).hexdigest()


def read_csv(training_only):
    raw = {}
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as file:
        for record in csv.DictReader(file):
            name = RAW_NAMES[record["message"]]
            if training_only and name in HOLDOUT:
                break
            values = raw.setdefault(name, [])
            assert int(record["index"]) == len(values)
            glyph = int(record["value"])
            assert glyph == int(record["digits_base5"], 5)
            values.append(glyph)
    assert tuple(raw) == (NAMES[:6] if training_only else NAMES)
    return {name: tuple(values) for name, values in raw.items()}


def without_frame(raw):
    bodies = {name: values[1:] for name, values in raw.items()}
    for name, body in bodies.items():
        assert len(body) == LENGTHS[NAMES.index(name)]
        assert body[0] == 66 and all(glyph in RANKS for glyph in body)
        assert has_no_double(body)
    return bodies


def has_no_double(body):
    return all(a != b for a, b in zip(body, body[1:]))


def assignment(clauses, gap1, gap2, trailing, width=40):
    first, second, third = clauses
    date = width - trailing - len(third)
    clause2 = date - gap2 - len(second)
    clause1 = clause2 - gap1 - len(first)
    if clause1 < 0:
        return ()
    return tuple(
        (start + index, letter)
        for start, clause in zip((clause1, clause2, date), clauses)
        for index, letter in enumerate(clause)
    )


def adjacent_repeat(points):
    return next(i for (i, a), (j, b) in zip(points, points[1:])
                if a == b == "L" and j == i + 1)


def make_menu():
    result = {}
    for order, clauses in ORDERS.items():
        legal = {}
        for gap1, gap2, trailing in product(range(13), range(13), (0, 4, 8)):
            points = assignment(clauses, gap1, gap2, trailing)
            if points:
                legal[gap1, gap2, trailing] = points
        assert legal == dict(reference_layouts(clauses))
        assert Counter(trailing for _, _, trailing in legal) == {0: 159, 4: 133, 8: 91}
        result[order] = [(step, *gaps, points, adjacent_repeat(points))
                         for step, (gaps, points) in product((0, 1), legal.items())]
    return result


MENU = make_menu()


def bind(tail, points, step):
    forward, inverse = {}, {}
    for offset, letter in points:
        rank = (tail[offset] - step * offset) % 83
        if forward.get(letter, rank) != rank or inverse.get(rank, letter) != letter:
            return None
        forward[letter] = rank
        inverse[rank] = letter
    return forward


def infer(training):
    """Use only the six named training bodies, even when called with a full synthetic packet."""
    tails = {name: training[name][-40:] for name in TRAIN}
    seal = {}
    for order, settings in MENU.items():
        local_counts = Counter()
        rows = {}
        for step, gap1, gap2, trailing, points, ll in settings:
            chart_by_name = {}
            for name, tail in tails.items():
                if (tail[ll + 1] - tail[ll]) % 83 != step:
                    continue
                chart = bind(tail, points, step)
                if chart is not None:
                    local_counts[name] += 1
                    chart_by_name[name] = chart
            for pair in combinations(chart_by_name, 2):
                first, second = pair
                if chart_by_name[first] == chart_by_name[second]:
                    rows[(step, gap1, gap2, trailing, *pair)] = chart_by_name[first]
        seal[order] = (dict(local_counts), rows)
    return seal


def predict(body, points, step, chart, core):
    outside = []
    for offset, letter in points:
        cell = len(body) - 40 + offset
        if letter not in chart or (chart[letter] + step * offset) % 83 != body[cell]:
            return None
        if cell not in core:
            outside.append(cell)
    return tuple(outside)


def score(seal, bodies, cores):
    result = {}
    for order, (local_counts, charts) in seal.items():
        matches = {}
        for row, chart in charts.items():
            step, gap1, gap2, trailing, _, _ = row
            points = assignment(ORDERS[order], gap1, gap2, trailing)
            credited = {}
            unique_tails = set()
            for name in HOLDOUT:
                body = bodies[name]
                outside = predict(body, points, step, chart, cores[name])
                if outside is not None and len(outside) >= 8:
                    credited[name] = outside
                    unique_tails.add(body[len(body) - 40 + points[0][0]:])
            matches[row] = (chart, credited, len(unique_tails))
        result[order] = (local_counts, matches)
    return result


def compare(bodies, cores, fit):
    independent = reference_scan(bodies, cores, ORDERS)
    for order, (counts, matches) in fit.items():
        replay_counts, replay_matches = independent[order]
        assert counts == {name: value for name, value in replay_counts.items() if name in TRAIN}
        assert matches == replay_matches
    return independent


def compact(fit, replayed):
    return {
        order: {
            "individual": {name: replayed[order][0].get(name, 0) for name in NAMES},
            "training_rows": len(matches),
            "holdout_rows": dict(Counter(row[2] for row in matches.values())),
            "max_credit": max((row[2] for row in matches.values()), default=0),
        }
        for order, (_, matches) in fit.items()
    }


def serialize_rows(rows):
    return {
        order: [{"setting_step_gap1_gap2_trailing_pair": key, "chart": charts[key]}
                for key in sorted(charts)]
        for order, (_, charts) in rows.items()
    }


def fill_body(rng, length, specified):
    body = []
    for index in range(length):
        if index in specified:
            body.append(specified[index])
            continue
        choices = [rank for rank in RANKS
                   if (not body or rank != body[-1]) and rank != specified.get(index + 1)]
        body.append(rng.choice(choices))
    return tuple(body)


def plant(rng, step, index):
    gap1 = (1, 3, 5, 7, 9, 11, 12, 2, 4, 0, 8, 2)[index]
    gap2 = (0, 1, 2, 3, 0, 1, 2, 3, 0, 2, 4, 6)[index]
    trailing = (0,) * 8 + (4, 8, 0, 0)
    setting = step, gap1, gap2, trailing[index], *PAIRS[(index + 3 * step) % len(PAIRS)]
    points = assignment(ORDERS["documented"], *setting[1:4])
    left = points[0][0]
    letters = sorted(set(letter for _, letter in points))
    for _ in range(10_000):
        chart = dict(zip(letters, rng.sample(RANKS, len(letters))))
        enc = {offset: (chart[letter] + step * offset) % 83 for offset, letter in points}
        if not step or all(enc.get(offset + 1) != glyph for offset, glyph in enc.items()):
            break
    else:
        raise RuntimeError("no progressive plant chart")
    marker = next(i for i in range(left, 40) if i not in enc)
    marker_ranks = iter(rng.sample([rank for rank in RANKS
                                   if rank not in (enc.get(marker - 1), enc.get(marker + 1))], 5))
    bodies = {}
    for name, length in zip(NAMES, LENGTHS):
        specified = {0: 66}
        if name in (*setting[-2:], *HOLDOUT):
            specified.update({length - 40 + offset: glyph for offset, glyph in enc.items()})
            specified[length - 40 + marker] = next(marker_ranks)
        bodies[name] = fill_body(rng, length, specified)
    assert not step or all(has_no_double(body) for body in bodies.values())
    return setting, chart, bodies


def fault_controls(bodies, cores, setting, chart):
    step, gap1, gap2, trailing, _, _ = setting
    points = assignment(ORDERS["documented"], gap1, gap2, trailing)
    donor = bodies["E4"][-40 + points[0][0]:]
    copied = dict(bodies)
    for name in HOLDOUT:
        copied[name] = bodies[name][:-len(donor)] + donor
    row = score(infer(bodies), copied, cores)["documented"][1][setting]
    assert len(row[1]) >= 2 and row[2] == 1

    body = bodies["E4"]
    origin = len(body) - 40
    positions = [origin + offset for offset, _ in points]
    for in_core in (False, True):
        damaged = next(cell for cell in positions if (cell in cores["E4"]) == in_core)
        mutated = list(body)
        mutated[damaged] = (mutated[damaged] + 1) % 83
        assert predict(mutated, points, step, chart, cores["E4"]) is None
        mutant_packet = dict(bodies, E4=tuple(mutated))
        fit = score(infer(bodies), mutant_packet, cores)
        assert "E4" not in fit["documented"][1][setting][1]
        compare(mutant_packet, cores, fit)

    inverse_collision = list(body)
    first, second = sorted(chart)[:2]
    for offset, letter in points:
        if letter == first:
            inverse_collision[origin + offset] = (chart[second] + step * offset) % 83
    assert bind(inverse_collision[-40:], points, step) is None
    mutant_packet = dict(bodies, E4=tuple(inverse_collision))
    fit = score(infer(bodies), mutant_packet, cores)
    assert "E4" not in fit["documented"][1][setting][1]
    compare(mutant_packet, cores, fit)
    compare(copied, cores, score(infer(bodies), copied, cores))


def test_plants(cores):
    rng = Random(2161204)
    receipt = []
    for step, index in product((0, 1), range(12)):
        setting, chart, bodies = plant(rng, step, index)
        fit = score(infer(bodies), bodies, cores)
        replayed = compare(bodies, cores, fit)
        observed, held, distinct = fit["documented"][1][setting]
        assert observed == chart
        assert (distinct >= 2) == (index < 8)
        points = assignment(ORDERS["documented"], *setting[1:4])
        checked = (*setting[-2:], *HOLDOUT)
        for name in checked:
            assert predict(bodies[name], points, step, chart, cores[name]) is not None
        if index == 0:
            fault_controls(bodies, cores, setting, chart)
        receipt.append({"setting": setting, "chart": chart, "exact_spans": checked,
                        "credited_by_body": {n: len(cells) for n, cells in held.items()},
                        "distinct_tails": distinct, "summary": compact(fit, replayed)})
    return receipt


def shuffle_bodies(bodies, rng, last40_only):
    maximum_attempts = 0
    packet = {}
    for name, body in bodies.items():
        cut = len(body) - 40 if last40_only else 24
        prefix, suffix = body[:cut], list(body[cut:])
        for attempt in range(1, 10_001):
            rng.shuffle(suffix)
            if prefix[-1] != suffix[0] and has_no_double(suffix):
                packet[name] = prefix + tuple(suffix)
                assert Counter(packet[name]) == Counter(body)
                maximum_attempts = max(maximum_attempts, attempt)
                break
        else:
            raise RuntimeError(f"unresolved null shuffle for {name}")
    return packet, maximum_attempts


def run_nulls(bodies, cores, last40_only, seed):
    rng = Random(seed)
    scores, order_hist, local_hist = Counter(), Counter(), Counter()
    attempt_max = 0
    local_rows = []
    for _ in range(NULLS):
        packet, attempts = shuffle_bodies(bodies, rng, last40_only)
        attempt_max = max(attempt_max, attempts)
        fit = score(infer(packet), packet, cores)
        replayed = compare(packet, cores, fit)
        counts = compact(fit, replayed)
        a, b = [counts[order]["max_credit"] for order in ORDERS]
        scores[max(a, b)] += 1
        order_hist[f"{a},{b}"] += 1
        local = [sum(counts[order]["individual"].values()) for order in ORDERS]
        local_hist[",".join(map(str, local))] += 1
        local_rows.append([a, b, *local])
    return {"seed": seed, "score_histogram": dict(scores), "by_order": dict(order_hist),
            "local_counts_histogram": dict(local_hist), "maximum_shuffle_attempts": attempt_max,
            "packet_rows": local_rows}


def main():
    start = perf_counter()
    cores = core_positions()
    plants = test_plants(cores)
    plant_seconds = perf_counter() - start
    training_raw = read_csv(training_only=True)
    training_seal = infer(without_frame(training_raw))
    seal_path = OUT / "training_seal.json"
    written = utc()
    seal_hash = write_json(seal_path, {"utc": written, "training": TRAIN, "rows": serialize_rows(training_seal),
                                      "counts": {order: counts for order, (counts, _) in training_seal.items()}})
    print(f"Sealed training at {written} with SHA-256 {seal_hash}", flush=True)

    heldout_read = utc()
    raw = read_csv(training_only=False)
    assert all(raw[name] == value for name, value in training_raw.items())
    assert raw == physical_raw()
    bodies = without_frame(raw)
    assert set().union(*bodies.values()) == set(RANKS)
    eye = score(training_seal, bodies, cores)
    eye_replay = compare(bodies, cores, eye)
    eye_counts = compact(eye, eye_replay)
    eye_max = eye_counts["documented"]["max_credit"]
    print(f"Eye results: {eye_counts}", flush=True)

    nulls = {}
    for mode, last40_only, seed in (("protected24", False, 2161205), ("last40", True, 2161206)):
        begin = perf_counter()
        null = run_nulls(bodies, cores, last40_only, seed)
        null["upper_tail_numerator"] = 1 + sum(n for k, n in null["score_histogram"].items() if k >= eye_max)
        null["upper_tail_denominator"] = NULLS + 1
        null["seconds"] = perf_counter() - begin
        nulls[mode] = null
        print(f"{mode}: {null['score_histogram']} ({null['seconds']:.2f} s)", flush=True)

    assert sha256(seal_path.read_bytes()).hexdigest() == seal_hash
    write_json(OUT / "primary.json", {
        "eye": eye_counts,
        "eye_charts": serialize_rows(eye),
        "eye_credit": {order: [[key, row[1], row[2]] for key, row in matches.items()]
                       for order, (_, matches) in eye.items()},
        "nulls": nulls, "plants": plants, "plant_seconds": plant_seconds,
        "fault_controls_per_law": 4,
        "training_seal_sha256": seal_hash, "heldout_read_utc": heldout_read,
        "physical_replay": {"raw_cells": sum(map(len, raw.values())), "body_cells": sum(map(len, bodies.values()))},
        "seconds": perf_counter() - start,
    })


if __name__ == "__main__":
    main()
