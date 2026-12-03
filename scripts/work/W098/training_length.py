"""Measure fresh whole-run forecasts with nested amounts of preceding training."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
import json
from math import comb
from pathlib import Path
import random
import signal
from time import perf_counter

from experiment import BOOK, BOOK_HASH, FIELD, GENERATED, RESULTS, RUNES, digest, read, upstream, write
from replay import AFFINE_TABLES, normalize, trace

WINDOW = 416
TAIL = 32
ANCHORS = (16, 32, 48, 64, 83)
TRAINING_LENGTHS = (96, 192, 384)
MASTER_SEED = 20261203198


def source_windows(verse, excluded, lo, hi):
    """Enumerate eligible windows within a physical bin without bridging a removed line."""
    windows = []
    for first in range(lo, hi):
        if first in excluded or not verse[first]:
            continue
        parts = []
        size = 0
        for line in range(first, hi):
            if line in excluded:
                break
            parts.append(verse[line])
            size += len(verse[line])
            if size >= WINDOW:
                windows.append((first + 1, line + 1, "".join(parts)[:WINDOW]))
                break
    return windows


def generate():
    prior = upstream("W032/affine_counterkeys")
    original = read(RESULTS / "whole_suffix.json")
    excluded = {case["rune"]: set(range(case["start_line"] - 1, case["end_line"])) for case in original["cases"]}
    lines = BOOK.read_text().splitlines()
    assert digest(BOOK) == BOOK_HASH
    verse = [normalize(line) for line in lines]
    rng = random.Random(MASTER_SEED)
    packets, answers, shortfalls = [], [], []
    for rune, next_rune in zip(RUNES, RUNES[1:] + ("XI",)):
        heading = lines.index(f"RUNE {rune}.")
        end = lines.index(f"RUNE {next_rune}.")
        start = next(i for i in range(heading + 1, end) if lines[i].strip()) + 1
        cutoffs = [start + (end - start) * i // 8 for i in range(9)]
        for bin_id, (lo, hi) in enumerate(zip(cutoffs, cutoffs[1:]), 1):
            seeds = [rng.getrandbits(64) for _ in range(7)]
            choices = source_windows(verse, excluded[rune], lo, hi)
            case_id = f"{rune}/{bin_id}"
            if not choices:
                shortfalls.append(case_id)
                continue
            first, last, quote = random.Random(seeds[0]).choice(choices)
            anchor_coordinates = random.Random(seeds[3]).sample(range(FIELD), FIELD)
            chart, start_coordinate, key, path = prior.plant(quote, sorted(set(quote)), seeds[1], seeds[2])
            split = WINDOW - TAIL
            frames = {
                n: sorted(set(zip(quote[split - n:split], path[split - n:split], path[split - n + 1:split + 1])))
                for n in TRAINING_LENGTHS
            }
            packets.append({
                "id": case_id, "anchors": [(chart[x], x) for x in anchor_coordinates],
                "frames": frames, "connector": path[split], "suffix": quote[split:],
            })
            answers.append({
                "id": case_id, "first": first, "last": last, "eligible": len(choices),
                "seeds": seeds, "quote": quote, "start": start_coordinate, "chart": chart, "key": key, "path": path,
            })
    public_file = GENERATED / "fresh_packets.json"
    private_file = GENERATED / "fresh_evaluator.json"
    write(public_file, {"packets": packets, "shortfalls": shortfalls})
    write(private_file, answers)
    return {
        "packets": digest(public_file), "evaluator": digest(private_file),
        "n": len(answers), "shortfalls": shortfalls,
    }


def predict():
    w017 = upstream("W017/affine_quote_moves")
    public_file = GENERATED / "fresh_packets.json"
    selected = {}
    for packet in read(public_file)["packets"]:
        frames = {}
        for n, training in packet["frames"].items():
            edges = [tuple(edge) for edge in training]
            doses = {}
            for dose in ANCHORS:
                closure = w017.close_training(FIELD, edges, dict(packet["anchors"][:dose]))
                assert closure.conflict is None
                source = packet["connector"]
                prefix = []
                reason = None
                for letter in packet["suffix"]:
                    target, _, reason = w017.predict(FIELD, closure, letter, source)
                    if reason is not None:
                        break
                    prefix.append(target)
                    source = target
                doses[dose] = {"prefix": prefix, "reason": reason, "coordinates": len(closure.coordinates),
                               "moves": closure.moves}
            frames[n] = doses
        selected[packet["id"]] = frames
    path = GENERATED / "fresh_predictions.json"
    write(path, {"packets": digest(public_file), "runner": digest(Path(__file__)), "cases": selected})
    return {"predictions": digest(path)}


@lru_cache(maxsize=FIELD * FIELD)
def tables_through(source, target):
    return [(a, (target - a * source) % FIELD) for a in range(1, FIELD)]


def independent_forecast(packet, training, dose):
    """A fixed-point audit using enumerated field tables and simultaneous chart deductions."""
    coords = dict(packet["anchors"][:dose])
    groups = defaultdict(list)
    for letter, u, v in training:
        groups[letter].append((u, v))
    key = {}
    while True:
        before = len(coords), len(key)
        next_coords = dict(coords)
        for letter, edges in groups.items():
            if letter not in key:
                ready = [(coords[u], coords[v]) for u, v in edges if u in coords and v in coords]
                if len({x for x, _ in ready}) < 2:
                    continue
                choices = [move for move in tables_through(*ready[0])
                           if all(AFFINE_TABLES[move][x] == y for x, y in ready[1:])]
                assert len(choices) == 1
                key[letter] = choices[0]
            table = AFFINE_TABLES[key[letter]]
            for u, v in edges:
                if u in coords:
                    y = table[coords[u]]
                    assert next_coords.setdefault(v, y) == y
                if v in coords:
                    x = table.index(coords[v])
                    assert next_coords.setdefault(u, x) == x
        assert len(set(next_coords.values())) == len(next_coords)
        if before == (len(next_coords), len(key)):
            break
        coords = next_coords

    labels = {x: glyph for glyph, x in coords.items()}
    source = packet["connector"]
    prefix = []
    reason = None
    for letter in packet["suffix"]:
        if letter not in key:
            reason = "unknown_move"
        elif source not in coords:
            reason = "unknown_source_coordinate"
        else:
            y = AFFINE_TABLES[key[letter]][coords[source]]
            if y not in labels:
                reason = "unknown_destination_label"
        if reason is not None:
            break
        source = labels[y]
        prefix.append(source)
    return {"prefix": prefix, "reason": reason, "coordinates": len(coords), "moves": key}


def detect_swaps(quote_suffix, path, fixed):
    """Count first-touch events by complements, then verify every count by pair enumeration."""
    all_steps = {}
    for step, (letter, source) in enumerate(zip(quote_suffix, path), 1):
        all_steps.setdefault((letter, source), step)
    census = {}
    for letter, rows in fixed.items():
        unused = [glyph for glyph in range(FIELD) if glyph not in rows]
        first_touches = {u: all_steps.get((letter, u), TAIL + 1) for u in unused}
        first_pairs = {}
        histogram = Counter()
        for u, v in combinations(unused, 2):
            first = min(first_touches[u], first_touches[v])
            histogram[first] += 1
            first_pairs.setdefault(first, (letter, u, v))
        cumulative = []
        census_total = comb(len(unused), 2)
        for length in range(TAIL + 1):
            cumulative.append(census_total - comb(sum(step > length for step in first_touches.values()), 2))
            assert cumulative[-1] == sum(n for step, n in histogram.items() if step <= length)
        census[letter] = (census_total, cumulative, first_pairs)
    return census


def select_swap_witnesses(census, letters, length):
    representatives = {}
    for letter in sorted(letters):
        for step, witness in sorted(census[letter][2].items()):
            kind = "dormant" if step > TAIL else "detected" if step <= length else "missed_active"
            representatives.setdefault(kind, (step, witness))
            if len(representatives) == 3:
                return set(representatives.values())
    return set(representatives.values())


def text_audit(packets, answers):
    book = BOOK.read_text().splitlines()
    rng = random.Random(MASTER_SEED)
    indexed = {answer["id"]: answer for answer in answers}
    initial = {case["rune"]: (case["start_line"], case["end_line"])
               for case in read(RESULTS / "whole_suffix.json")["cases"]}
    shortfalls = []
    for rune, next_rune in zip(RUNES, RUNES[1:] + ("XI",)):
        title = book.index(f"RUNE {rune}.")
        end = book.index(f"RUNE {next_rune}.")
        start = next(i for i in range(title + 1, end) if book[i].strip()) + 1
        previous_end = start
        for bin_id in range(1, 9):
            seeds = [rng.getrandbits(64) for _ in range(7)]
            stop = start + (end - start) * bin_id // 8
            eligible = []
            remaining = []
            for index in reversed(range(previous_end, stop)):
                if initial[rune][0] <= index + 1 <= initial[rune][1]:
                    remaining.clear()
                    continue
                line = normalize(book[index])
                remaining = list(line) + remaining
                if line and len(remaining) >= WINDOW:
                    eligible.append(index + 1)
            eligible.reverse()
            case_id = f"{rune}/{bin_id}"
            previous_end = stop
            if not eligible:
                shortfalls.append(case_id)
                continue
            answer = indexed[case_id]
            first = eligible[random.Random(seeds[0]).randrange(len(eligible))]
            text = "".join(normalize(line) for line in book[first - 1:answer["last"]])
            assert seeds == answer["seeds"] and len(eligible) == answer["eligible"] and first == answer["first"]
            assert text[:WINDOW] == answer["quote"] and len(text) >= WINDOW
            assert len("".join(normalize(line) for line in book[first - 1:answer["last"] - 1])) < WINDOW
    assert shortfalls == packets["shortfalls"]


def grade(seal):
    prior = upstream("W032/affine_counterkeys")
    output = GENERATED / "fresh_predictions.json"
    assert digest(output) == seal
    public_file = GENERATED / "fresh_packets.json"
    answers_file = GENERATED / "fresh_evaluator.json"
    predictions = read(output)
    assert predictions["packets"] == digest(public_file)
    assert predictions["runner"] == digest(Path(__file__))
    packets = read(public_file)
    answers = read(answers_file)
    assert len(packets["packets"]) == len(answers) == len(predictions["cases"])
    text_audit(packets, answers)
    cases = {}
    swap_trials = 0
    witnesses_checked = 0
    plant_edges_checked = 0
    shuffle_edges_checked = 0
    shuffle_accidental_affine_maps = 0
    for packet, answer in zip(packets["packets"], answers):
        case_id = packet["id"]
        assert case_id == answer["id"]
        quote, path, chart = answer["quote"], answer["path"], answer["chart"]
        split = WINDOW - TAIL
        assert packet["connector"] == path[split] and packet["suffix"] == quote[split:]
        coordinates = {glyph: x for x, glyph in enumerate(chart)}
        visible = prior.replay_plant(quote, chart, answer["start"], answer["key"], path)
        plant_tables = {letter: [table[glyph] for glyph in range(FIELD)] for letter, table in visible.items()}
        plant_full = trace(quote, plant_tables, path[0])
        assert plant_full == path
        plant_edges_checked += len(quote)
        frames = {}
        for n, training in packet["frames"].items():
            start = split - int(n)
            frame_quote, frame_path = quote[start:], path[start:]
            training = [tuple(row) for row in training]
            assert training == sorted(set(zip(quote[start:split], path[start:split], path[start + 1:split + 1])))
            shuffled, _, accidental = prior.complete_counterkey(
                sorted(set(quote)), training, coordinates, answer["seeds"][4 + TRAINING_LENGTHS.index(int(n))]
            )
            shuffle_tables = {letter: [chart[table[coordinates[g]]] for g in range(FIELD)]
                              for letter, table in shuffled.items()}
            shuffled_path = trace(frame_quote, shuffle_tables, frame_path[0])
            assert shuffled_path[:int(n) + 1] == frame_path[:int(n) + 1]
            shuffle_edges_checked += len(frame_quote)
            shuffle_accidental_affine_maps += len(accidental)
            shuffle_first = next((i for i in range(1, TAIL + 1) if shuffled_path[-TAIL + i - 1]
                                  != path[split + i]), TAIL + 1)

            fixed = {letter: {} for letter in plant_tables}
            for letter, u, v in training:
                fixed[letter][u] = v
            census = detect_swaps(quote[split:], path[split:], fixed)
            swap_trials += sum(row[0] for row in census.values())
            forecasts = {}
            witnesses = set()
            prefix_truth = path[-TAIL:]
            for dose_key, selection in predictions["cases"][case_id][n].items():
                dose = int(dose_key)
                audit = independent_forecast(packet, training, dose)
                assert audit == {**selection, "moves": {letter: tuple(move) for letter, move in selection["moves"].items()}}
                prefix = selection["prefix"]
                length = len(prefix)
                assert prefix == prefix_truth[:length]
                cohorts = {"learned": selection["moves"], "all_letters": census}
                row = {"length": length, "reason": selection["reason"], "coordinates": selection["coordinates"],
                       "learned_letters": len(selection["moves"]), "shuffle_matches": shuffle_first > length}
                for key, letters in cohorts.items():
                    row[key] = [sum(census[letter][0] for letter in letters),
                                sum(census[letter][1][-1] for letter in letters),
                                sum(census[letter][1][length] for letter in letters)]
                    witnesses.update(select_swap_witnesses(census, letters, length))
                forecasts[dose] = row
            for expected, (letter, u, v) in sorted(witnesses):
                table = plant_tables[letter]
                assert u not in fixed[letter] and v not in fixed[letter]
                table[u], table[v] = table[v], table[u]
                alt = trace(frame_quote, plant_tables, frame_path[0])
                table[u], table[v] = table[v], table[u]
                assert alt[:-TAIL] == frame_path[:-TAIL]
                actual = next((i for i in range(1, TAIL + 1) if alt[-TAIL + i - 1] != path[split + i]), TAIL + 1)
                assert actual == expected
                witnesses_checked += 1
            frames[n] = {
                "forecast": forecasts, "shuffle_first_divergence": shuffle_first,
                "shuffle_accidental_affine_maps": len(accidental), "distinct_training": len(training),
            }
        cases[case_id] = {"lines": [answer["first"], answer["last"]], "window_menu": answer["eligible"],
                          "alphabet_size": len(plant_tables), "frames": frames}

    totals = {}
    for n in map(str, TRAINING_LENGTHS):
        totals[n] = {}
        for dose in ANCHORS:
            rows = [case["frames"][n]["forecast"][dose] for case in cases.values()]
            totals[n][dose] = {
                "prefix_histogram": dict(Counter(row["length"] for row in rows)),
                "stop_reasons": dict(Counter(row["reason"] or "complete" for row in rows)),
                "eight": sum(row["length"] >= 8 for row in rows),
                "full": sum(row["length"] == TAIL for row in rows),
                "empty": sum(row["length"] == 0 for row in rows),
                "shuffle_matches": sum(row["shuffle_matches"] for row in rows),
                "learned": [sum(row["learned"][i] for row in rows) for i in range(3)],
                "all_letters": [sum(row["all_letters"][i] for row in rows) for i in range(3)],
            }
    selected = totals["384"][32]
    _, active, detected = selected["learned"]
    qualifies = len(cases) == 64 and selected["eight"] >= 48 and active > 0 and 4 * detected >= 3 * active
    receipt = {
        "packets_sha256": digest(public_file), "evaluator_sha256": digest(answers_file),
        "predictions_sha256": seal, "script_sha256": digest(Path(__file__)),
        "train_lengths": TRAINING_LENGTHS, "anchor_doses": ANCHORS, "master_seed": MASTER_SEED,
        "swap_counts_order": ["all", "active", "detected"], "plant_errors": 0,
        "cases": cases, "shortfalls": packets["shortfalls"], "totals": totals, "predeclared_rung_qualifies": qualifies,
        "replay": {"plant_edges": plant_edges_checked, "shuffle_edges": shuffle_edges_checked,
                   "swap_pairs_enumerated": swap_trials, "swap_witness_trajectories": witnesses_checked,
                   "shuffle_accidental_affine_maps": shuffle_accidental_affine_maps},
    }
    write(RESULTS / "training_length.json", receipt)
    return {"n": len(cases), "qualifies": qualifies, "selected_384_at_32": selected, "replay": receipt["replay"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("generate", "predict", "grade"))
    parser.add_argument("--seal")
    args = parser.parse_args()
    if args.phase == "grade" and not args.seal:
        parser.error("grade needs the previously recorded predictions SHA-256")
    signal.alarm(300)
    start = perf_counter()
    if args.phase == "grade":
        summary = grade(args.seal)
    else:
        summary = {"generate": generate, "predict": predict}[args.phase]()
    print(json.dumps({**summary, "seconds": round(perf_counter() - start, 3)}))


if __name__ == "__main__":
    main()
