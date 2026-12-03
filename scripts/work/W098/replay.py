"""Independently replay sealed W098 forecasts and every enumerated counterkey."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
import signal
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
GENERATED = ROOT / "generated/work_W098"
RESULTS = ROOT / "results/work/W098"
P = 83
TRAIN = 96
TAIL = 32
AFFINE_TABLES = {
    (a, b): tuple((a * x + b) % P for x in range(P))
    for a in range(1, P) for b in range(P)
}


def read(path):
    return json.loads(path.read_text())


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def normalize(line):
    return "".join(char for char in line.upper() if "A" <= char <= "Z")


def replay_draws(packets, answers, graded, book_lines):
    """Check source ranges and independently reconstruct seed, chart and map draws."""
    rng = random.Random(20261203098)
    headings = [book_lines.index(f"RUNE {name}.") for name in ("III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")]
    ranges = []
    for index, (packet, answer, case) in enumerate(zip(packets, answers, graded)):
        seeds = [rng.getrandbits(64) for _ in range(5)]
        assert seeds == [answer["seeds"][name] for name in ("window", "chart", "affine", "anchors", "shuffle")]
        start, end = headings[index:index + 2]
        physical = iter(enumerate(book_lines[start + 1:end], start + 2))
        next(line for _, line in physical if line.strip())  # Skip the subtitle.
        owners, letters = [], []
        for line_num, line in physical:
            verse = normalize(line)
            owners.extend([line_num] * len(verse))
            letters.extend(verse)
        starts = [at for at in range(len(letters) - 127) if at == 0 or owners[at - 1] != owners[at]]
        first = random.Random(seeds[0]).choice(starts)
        last = first + 127
        quote = "".join(letters[first:last + 1])
        assert quote == answer["quote"]
        assert (owners[first], owners[last], len(starts)) == (
            case["start_line"], case["end_line"], case["eligible_starts"]
        )
        ranges.append((owners[first], owners[last]))

        chart_rng = random.Random(seeds[1])
        chart = list(range(P))
        chart_rng.shuffle(chart)
        assert chart == answer["chart"] and chart_rng.randrange(P) == answer["start"]
        letters = sorted(set(quote))
        move_rng = random.Random(seeds[2])
        slopes = move_rng.sample(range(1, P), len(letters))
        offsets = [move_rng.randrange(P) for _ in letters]
        assert dict(zip(letters, zip(slopes, offsets))) == {k: tuple(v) for k, v in answer["key"].items()}
        anchors = random.Random(seeds[3]).sample(range(P), 32)
        assert packet["anchors"] == [[chart[x], x] for x in anchors]
    assert len(ranges) == 8 and all(u[1] < v[0] for u, v in zip(ranges, ranges[1:]))
    return ranges


def independent_closure(training, anchors):
    """Use a table census and simultaneous chart deductions at each fixed-point round."""
    chart = dict(anchors)
    by_letter = {}
    for letter, u, v in training:
        by_letter.setdefault(letter, []).append((u, v))
    known = {}
    while True:
        old_size = len(chart), len(known)
        for letter, pairs in by_letter.items():
            ready = {chart[u]: chart[v] for u, v in pairs if u in chart and v in chart}
            if letter not in known and len(ready) >= 2:
                matching = [
                    coeffs for coeffs, table in AFFINE_TABLES.items()
                    if all(table[u] == v for u, v in ready.items())
                ]
                assert len(matching) == 1
                known[letter] = matching[0]
        deductions = dict(chart)
        for letter, move in known.items():
            table = AFFINE_TABLES[move]
            for u, v in by_letter[letter]:
                if u in chart:
                    assert deductions.setdefault(v, table[chart[u]]) == table[chart[u]]
                if v in chart:
                    assert deductions.setdefault(u, table.index(chart[v])) == table.index(chart[v])
        assert len(set(deductions.values())) == len(deductions)
        chart = deductions
        if (len(chart), len(known)) == old_size:
            return chart, known


def replay_predictions(packet, answer, case, sealed):
    assert case["predictions"] == sealed["predictions"]
    for dose in (16, 32):
        selected = sealed["predictions"][str(dose)]
        chart, moves = independent_closure(packet["training"], packet["anchors"][:dose])
        assert len(chart) == selected["coordinates_known"]
        assert chart == dict(selected["coordinates"])
        assert moves == {key: tuple(value) for key, value in selected["moves"].items()}
        assert selected["conflict"] is None
        glyphs = {coord: label for label, coord in chart.items()}
        source = packet["connector"]
        prefix = []
        stop = None
        for step, letter in enumerate(packet["suffix_letters"], 1):
            coordinate = None
            if letter not in moves:
                reason = "unknown_move"
            elif source not in chart:
                reason = "unknown_source_coordinate"
            else:
                coordinate = AFFINE_TABLES[moves[letter]][chart[source]]
                reason = None if coordinate in glyphs else "unknown_destination_label"
            if reason:
                stop = {"step": step, "source": source, "letter": letter, "coordinate": coordinate, "reason": reason}
                break
            source = glyphs[coordinate]
            prefix.append(source)
        assert prefix == selected["prefix"] and stop == selected["stop"]
        assert prefix == answer["path"][TRAIN + 1:TRAIN + 1 + len(prefix)]


def trace(quote, tables, start):
    path = [start]
    for letter in quote:
        path.append(tables[letter][path[-1]])
    return path


def replay_controls(packet, answer, case):
    quote, chart = answer["quote"], answer["chart"]
    start = chart[answer["start"]]
    coords = {label: x for x, label in enumerate(chart)}
    true_tables = {}
    for letter, coeffs in answer["key"].items():
        true_tables[letter] = [chart[AFFINE_TABLES[tuple(coeffs)][coords[label]]] for label in range(P)]
    true_path = trace(quote, true_tables, start)
    assert true_path == answer["path"]
    training = sorted(set(zip(quote[:TRAIN], true_path[:TRAIN], true_path[1:TRAIN + 1])))
    assert training == [tuple(edge) for edge in packet["training"]]
    assert len(training) == case["training_triples"]
    assert packet["connector"] == true_path[TRAIN] and packet["suffix_letters"] == quote[TRAIN:]
    assert case["true_suffix"] == true_path[TRAIN + 1:]
    trained = {letter: {} for letter in true_tables}
    for letter, u, v in training:
        trained[letter][u] = v

    control_rng = random.Random(answer["seeds"]["shuffle"])
    shuffled, affine = {}, {}
    affine_lookup = {table: list(key) for key, table in AFFINE_TABLES.items()}
    for letter, fixed in sorted(trained.items()):
        unused_source = [u for u in chart if u not in fixed]
        unused_target = [v for v in chart if v not in fixed.values()]
        control_rng.shuffle(unused_target)
        assignments = {**fixed, **dict(zip(unused_source, unused_target))}
        shuffled[letter] = [assignments[glyph] for glyph in range(P)]
        assert len(set(shuffled[letter])) == P
        as_coordinates = tuple(coords[assignments[glyph]] for glyph in chart)
        if as_coordinates in affine_lookup:
            affine[letter] = affine_lookup[as_coordinates]
    assert case["accidental_affine"] == affine
    control_path = trace(quote, shuffled, start)
    assert control_path[:TRAIN + 1] == true_path[:TRAIN + 1]
    assert control_path[TRAIN + 1:] == case["shuffled_suffix"]
    for dose, selected in case["predictions"].items():
        prefix = selected["prefix"]
        difference = next((i for i, glyph in enumerate(prefix, 1) if glyph != control_path[TRAIN + i]), None)
        assert difference == case["swaps"]["doses"][dose]["shuffle_first_mismatch"]

    per_dose = {dose: Counter() for dose in case["predictions"]}
    outcome_hash = sha256()
    for letter, row in sorted(case["swaps"]["letters"].items()):
        # Swap glyph outputs in a physical lookup table, then run from the reset glyph.
        table = true_tables[letter]
        available = [x for x in range(P) if chart[x] not in trained[letter]]
        assert row["untrained_coordinates"] == available
        uses = {}
        for step in range(1, TAIL + 1):
            event = TRAIN + step - 1
            if quote[event] == letter and true_path[event] not in trained[letter]:
                uses.setdefault(str(coords[true_path[event]]), step)
        assert row["suffix_first_uses"] == uses
        histogram = Counter()
        for x, y in combinations(available, 2):
            u, v = chart[x], chart[y]
            table[u], table[v] = table[v], table[u]
            alternate = trace(quote, true_tables, start)
            table[u], table[v] = table[v], table[u]
            assert alternate[:TRAIN + 1] == true_path[:TRAIN + 1]
            first = next((step for step in range(1, TAIL + 1) if alternate[TRAIN + step] != true_path[TRAIN + step]), TAIL + 1)
            assert first == min(uses.get(str(x), TAIL + 1), uses.get(str(y), TAIL + 1))
            histogram[str(first)] += 1
            outcome_hash.update(f"{letter},{x},{y},{first}\n".encode("ascii"))
            for dose, selected in case["predictions"].items():
                if letter in selected["moves"]:
                    prefix = selected["prefix"]
                    counts = per_dose[dose]
                    counts["swaps"] += 1
                    counts["detected"] += prefix != alternate[TRAIN + 1:TRAIN + 1 + len(prefix)]
                    counts["active"] += first <= TAIL
                    counts["dormant"] += first > TAIL
        assert histogram == row["first_divergence_histogram"]

    assert outcome_hash.hexdigest() == case["swaps"]["outcome_sha256"]
    for dose, counts in per_dose.items():
        scored = case["swaps"]["doses"][dose]
        assert all(scored[name] == counts[name] for name in ("swaps", "active", "detected", "dormant"))
    return sum(sum(row["first_divergence_histogram"].values()) for row in case["swaps"]["letters"].values())


def main():
    signal.alarm(300)
    start = perf_counter()
    packets_file = GENERATED / "packets.json"
    answers_file = GENERATED / "evaluator.json"
    sealed_file = GENERATED / "predictions.json"
    grade_file = RESULTS / "whole_suffix.json"
    book = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
    grade = read(grade_file)
    assert file_hash(packets_file) == grade["packets_sha256"]
    assert file_hash(answers_file) == grade["evaluator_sha256"]
    assert file_hash(sealed_file) == grade["sealed_predictions_sha256"]
    assert file_hash(book) == grade["book_sha256"]
    packets, answers = read(packets_file), read(answers_file)
    cases, sealed = grade["cases"], read(sealed_file)["cases"]
    assert len(packets) == len(answers) == len(cases) == len(sealed) == 8
    ranges = replay_draws(packets, answers, cases, book.read_text().splitlines())
    counts = 0
    for packet, answer, case, forecast in zip(packets, answers, cases, sealed):
        assert packet["rune"] == answer["rune"] == case["rune"] == forecast["rune"]
        replay_predictions(packet, answer, case, forecast)
        counts += replay_controls(packet, answer, case)
    summary = {
        "checked_forecasts": len(sealed) * 2,
        "distinct_quote_line_ranges": ranges,
        "plant_trajectories": len(cases),
        "shuffled_trajectories": len(cases),
        "single_swap_trajectories": counts,
        "replayed_transitions": 128 * (2 * len(cases) + counts),
        "distinct_counterkey_training_transitions": TRAIN * (len(cases) + counts),
        "graded_sha256": file_hash(grade_file),
        "script_sha256": file_hash(Path(__file__)),
    }
    with (RESULTS / "replay.json").open("x") as stream:
        json.dump(summary, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps({**summary, "seconds": round(perf_counter() - start, 3)}))


if __name__ == "__main__":
    main()
