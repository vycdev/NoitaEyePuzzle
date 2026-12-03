"""W017 synthetic quote-conditioned affine prediction and exhaustive audit."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import random
import re
import signal
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
BOOK_SHA256 = "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017"
RESULTS = ROOT / "results/work/W017"
FIELD = 83
ANCHORS = 32


@dataclass
class Closure:
    coordinates: dict
    labels: dict
    moves: dict
    conflict: dict = None
    assignments: Counter = field(default_factory=Counter)


def training_edges(letters, path):
    return [
        (letter, path[index], path[index + 1])
        for index, letter in enumerate(letters)
        if index % 3
    ]


def anchor_order(training):
    return list(dict.fromkeys(glyph for _, source, target in training for glyph in (source, target)))


def close_training(p, training, anchors):
    result = Closure(dict(anchors), {coord: label for label, coord in anchors.items()}, {})
    by_letter = defaultdict(list)
    for letter, source, target in sorted(set(training)):
        by_letter[letter].append((source, target))

    coordinates, labels, moves = result.coordinates, result.labels, result.moves
    while True:
        before = len(coordinates), len(moves)
        for letter, edges in by_letter.items():
            if letter not in moves:
                ready = [(u, v) for u, v in edges if u in coordinates and v in coordinates]
                if not ready:
                    continue
                u, v = ready[0]
                second = next((pair for pair in ready[1:] if pair[0] != u), None)
                if second is None:
                    continue
                w, z = second
                slope = (coordinates[z] - coordinates[v]) * pow(
                    (coordinates[w] - coordinates[u]) % p, -1, p
                ) % p
                if slope == 0:
                    result.conflict = {"kind": "zero_slope", "letter": letter, "pairs": [(u, v), second]}
                    return result
                moves[letter] = slope, (coordinates[v] - slope * coordinates[u]) % p

            slope, offset = moves[letter]
            inverse = pow(slope, -1, p)
            for u, v in edges:
                if u in coordinates:
                    glyph, value = v, (slope * coordinates[u] + offset) % p
                    direction = "forward"
                elif v in coordinates:
                    glyph, value = u, (coordinates[v] - offset) * inverse % p
                    direction = "backward"
                else:
                    continue
                if glyph in coordinates and coordinates[glyph] != value:
                    result.conflict = {
                        "kind": "coordinate_mismatch", "edge": (letter, u, v),
                        "glyph": glyph, "existing": coordinates[glyph], "forced": value,
                    }
                    return result
                if value in labels and labels[value] != glyph:
                    result.conflict = {
                        "kind": "injectivity_collision", "edge": (letter, u, v),
                        "coordinate": value, "labels": (labels[value], glyph),
                    }
                    return result
                if glyph not in coordinates:
                    result.assignments[direction] += 1
                    coordinates[glyph], labels[value] = value, glyph

        if before == (len(coordinates), len(moves)):
            return result


def predict(p, closure, letter, source):
    if closure.conflict:
        return None, None, "training_conflict"
    if letter not in closure.moves:
        return None, None, "unknown_move"
    if source not in closure.coordinates:
        return None, None, "unknown_source_coordinate"
    slope, offset = closure.moves[letter]
    coordinate = (slope * closure.coordinates[source] + offset) % p
    if coordinate not in closure.labels:
        return None, coordinate, "unknown_destination_label"
    return closure.labels[coordinate], coordinate, None


def canonical_paths(p, path=(), used=0):
    """Enumerate all seven-position equality patterns up to a label permutation."""
    if len(path) == 7:
        yield path
        return
    for glyph in range(min(p, used + 1)):
        yield from canonical_paths(p, path + (glyph,), max(used, glyph + 1))


def normalized_anchors(p, ordered_labels):
    yield {}
    yield {ordered_labels[0]: 0}
    for size in range(2, len(ordered_labels) + 1):
        for tail in permutations(range(2, p), size - 2):
            yield dict(zip(ordered_labels, (0, 1) + tail))


def exhaustive_audit(p, letters):
    """Enumerate legal keys independently using full charts and affine lookup tables."""
    counts = Counter()
    charts = tuple(permutations(range(p)))
    maps = {
        (a, b): tuple((a * x + b) % p for x in range(p))
        for a in range(1, p)
        for b in range(p)
    }
    alphabet = sorted(set(letters))
    for path in canonical_paths(p):
        counts["label_patterns"] += 1
        training = training_edges(letters, path)
        ordered_labels = anchor_order(training)
        train_by_letter = {
            letter: [(path[i], path[i + 1]) for i in (1, 2, 4, 5) if letters[i] == letter]
            for letter in alphabet
        }
        queries = [(letters[0], path[0]), (letters[3], path[3])]
        for anchors in normalized_anchors(p, ordered_labels):
            counts["packets"] += 1
            closure = close_training(p, training, anchors)
            predictions = [predict(p, closure, *query) for query in queries]
            legal_keys = 0
            possible_targets = [set() for _ in queries]
            for chart in charts:
                if any(chart[glyph] != value for glyph, value in anchors.items()):
                    continue
                compatible = {
                    letter: {
                        key: table for key, table in maps.items()
                        if all(table[chart[u]] == chart[v] for u, v in pairs)
                    }
                    for letter, pairs in train_by_letter.items()
                }
                if not all(compatible.values()):
                    continue
                legal_keys += len(compatible["A"]) * len(compatible["B"])
                assert not closure.conflict, (p, path, anchors, closure.conflict)
                assert all(chart[glyph] == coord for glyph, coord in closure.coordinates.items())
                assert all(set(compatible[letter]) == {move} for letter, move in closure.moves.items())
                for index, ((letter, source), (glyph, coordinate, _)) in enumerate(zip(queries, predictions)):
                    outputs = {table[chart[source]] for table in compatible[letter].values()}
                    possible_targets[index].update(chart.index(value) for value in outputs)
                    if coordinate is not None:
                        assert outputs == {coordinate}
                    if glyph is not None:
                        assert outputs == {chart[glyph]}

            if legal_keys:
                counts["satisfiable_packets"] += 1
                counts["legal_keys_across_packets"] += legal_keys
                counts["inferred_coordinate_cells"] += len(closure.coordinates) - len(anchors)
                counts["inferred_move_cells"] += len(closure.moves)
                counts["forward_assignments"] += closure.assignments["forward"]
                counts["backward_assignments"] += closure.assignments["backward"]
                for prediction, possible in zip(predictions, possible_targets):
                    if prediction[0] is not None:
                        assert possible == {prediction[0]}
                        counts["forced_edges"] += 1
                    else:
                        counts["feasible_uncovered_edges"] += 1
                        counts["uncovered_but_oracle_forced"] += len(possible) == 1
            elif closure.conflict:
                counts["proved_conflicts"] += 1
            else:
                counts["infeasible_without_propagated_conflict"] += 1

    assert counts["forced_edges"] and counts["proved_conflicts"]
    return dict(counts)


def extract_quotes():
    raw = BOOK.read_bytes()
    assert sha256(raw).hexdigest() == BOOK_SHA256
    lines = raw.decode("utf-8").splitlines()
    heading = lines.index("RUNE I.")
    end = lines.index("RUNE II.", heading + 1)
    subtitle = next(i for i in range(heading + 1, end) if lines[i].strip())
    assert lines[subtitle] == "BIRTH OF WAINAMOINEN."
    verses = [(i + 1, re.sub("[^A-Z]", "", lines[i].upper())) for i in range(subtitle + 1, end)]
    verses = [(line, letters) for line, letters in verses if letters]
    quotes = []
    for index in range(8):
        line, _ = verses[index]
        quote = "".join(letters for _, letters in verses[index:])[:98]
        assert len(quote) == 98
        quotes.append((line, quote))
    return quotes


def generate_pair(index, quote):
    glyphs = list(range(FIELD))
    chart_rng = random.Random(17017100 + index)
    chart_rng.shuffle(glyphs)
    start = chart_rng.randrange(FIELD)
    alphabet = sorted(set(quote))

    affine_rng = random.Random(17017200 + index)
    slopes = affine_rng.sample(range(1, FIELD), len(alphabet))
    assert any(a not in (1, FIELD - 1) for a in slopes)
    key = {letter: (a, affine_rng.randrange(FIELD)) for letter, a in zip(alphabet, slopes)}
    affine_tables = {
        letter: [(a * x + b) % FIELD for x in range(FIELD)]
        for letter, (a, b) in key.items()
    }

    null_rng = random.Random(17017300 + index)
    null_tables = {}
    for letter in alphabet:
        table = list(range(FIELD))
        null_rng.shuffle(table)
        null_tables[letter] = table

    def trace(tables):
        assert all(sorted(table) == list(range(FIELD)) for table in tables.values())
        state = start
        path = [glyphs[state]]
        for letter in quote:
            state = tables[letter][state]
            path.append(glyphs[state])
        return path

    return glyphs, key, trace(affine_tables), trace(null_tables)


def select_predictions(quote, path, glyphs):
    training = training_edges(quote, path)
    ordered_labels = anchor_order(training)
    assert len(training) == 65
    anchors = {glyph: glyphs.index(glyph) for glyph in ordered_labels[:ANCHORS]}
    closure = close_training(FIELD, training, anchors)
    if len(anchors) < ANCHORS:
        closure.conflict = {"kind": "anchor_shortfall", "available": len(anchors)}

    training_inputs = {(letter, source) for letter, source, _ in training}
    holdout = []
    for index in range(0, len(quote), 3):
        letter, source = quote[index], path[index]
        glyph, coordinate, uncovered = predict(FIELD, closure, letter, source)
        move = closure.moves.get(letter)
        holdout.append({
            "index": index, "letter": letter, "source": source, "predicted_label": glyph,
            "predicted_coordinate": coordinate, "uncovered_reason": uncovered,
            "novel_input": (letter, source) not in training_inputs,
            "slope": move[0] if move else None,
        })
    assert len(holdout) == 33
    return {
        "training_edge_count": len(training),
        "distinct_training_edge_count": len(set(training)),
        "training_label_count": len(ordered_labels),
        "anchors": anchors,
        "closure_coordinates": closure.coordinates,
        "closure_assignments": dict(closure.assignments),
        "closure_moves": closure.moves,
        "conflict": closure.conflict,
        "holdout": holdout,
    }


def grade(selected, path):
    forced = []
    for edge in selected["holdout"]:
        edge["destination"] = path[edge["index"] + 1]
        if edge["predicted_label"] is not None:
            forced.append(edge)
    errors = sum(edge["predicted_label"] != edge["destination"] for edge in forced)
    wide = [edge for edge in forced if edge["slope"] not in (1, FIELD - 1)]
    selected.update(
        forced_edges=len(forced),
        forced_errors=errors,
        uncovered_edges=len(selected["holdout"]) - len(forced),
        forced_novel_inputs=sum(edge["novel_input"] for edge in forced),
        forced_wide_slope=len(wide),
        forced_novel_wide_slope=sum(edge["novel_input"] for edge in wide),
        uncovered_reasons=dict(Counter(
            edge["uncovered_reason"] for edge in selected["holdout"] if edge["uncovered_reason"]
        )),
        passes=selected["conflict"] is None and len(forced) >= 12 and errors == 0,
    )
    return selected


def run_main():
    pairs = []
    for index, (line, quote) in enumerate(extract_quotes()):
        glyphs, key, planted_path, null_path = generate_pair(index, quote)
        positive = select_predictions(quote, planted_path, glyphs)
        control = select_predictions(quote, null_path, glyphs)
        # Replay every positive transition using the two visible labels and the
        # chart, independently of the trajectory's iterative state update.
        for letter, u, v in zip(quote, planted_path, planted_path[1:]):
            a, b = key[letter]
            assert (glyphs.index(v) - a * glyphs.index(u) - b) % FIELD == 0
        pairs.append({
            "quote_index": index, "start_line": line, "quote": quote,
            "positive": grade(positive, planted_path), "control": grade(control, null_path),
        })
    positives = sum(pair["positive"]["passes"] for pair in pairs)
    controls = sum(pair["control"]["passes"] for pair in pairs)
    return {
        "book_sha256": BOOK_SHA256,
        "field": FIELD,
        "menu_size": 1,
        "positive_passes": positives,
        "control_passes": controls,
        "qualifies": positives >= 6 and controls <= 1,
        "positive_replayed_transitions": 98 * len(pairs),
        "pairs": pairs,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("exhaustive", "main"))
    args = parser.parse_args()
    signal.alarm(300)
    start = perf_counter()
    if args.phase == "exhaustive":
        result = {
            str(p): {letters: exhaustive_audit(p, letters) for letters in ("AAABBB", "AAABAA")}
            for p in (3, 5)
        }
        assert result["5"]["AAABAA"]["forward_assignments"]
        assert result["5"]["AAABAA"]["backward_assignments"]
    else:
        audit = json.loads((RESULTS / "exhaustive.json").read_text())
        assert all(str(p) in audit["data"] for p in (3, 5))
        assert audit["script_sha256"] == sha256(Path(__file__).read_bytes()).hexdigest()
        result = run_main()
    receipt = {
        "phase": args.phase,
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "python": sys.version.split()[0],
        "seconds": perf_counter() - start,
        "data": result,
    }
    output = RESULTS / (args.phase + ".json")
    output.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(f"{output.relative_to(ROOT)} ({output.stat().st_size} bytes, {receipt['seconds']:.3f} s)")


if __name__ == "__main__":
    main()
