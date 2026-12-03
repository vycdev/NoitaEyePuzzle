"""Compare affine quote predictions with uniform training-matched permutations."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from math import prod
from pathlib import Path
import random
import re
import signal
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
BOOK_HASH = "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017"
W017 = ROOT / "scripts/work/W017/affine_quote_moves.py"
W017_HASH = "1b5fae747dcc6a90534ef93903bb4b5ac5e012e03041522aad77c1ac53016be5"
OUTPUT = ROOT / "results/work/W032/affine_counterkeys.json"
FIELD = 83
ANCHORS = 32
QUEUE_SEED = 20261203032


def extract_quotes():
    raw = BOOK.read_bytes()
    assert sha256(raw).hexdigest() == BOOK_HASH
    lines = raw.decode("utf-8").splitlines()
    heading = lines.index("RUNE II.")
    end = lines.index("RUNE III.", heading + 1)
    subtitle = next(i for i in range(heading + 1, end) if lines[i].strip())
    assert lines[subtitle] == "WAINAMOINEN’S SOWING."
    verses = [(i + 1, re.sub("[^A-Z]", "", lines[i].upper())) for i in range(subtitle + 1, end)]
    verses = [(line, letters) for line, letters in verses if letters]

    quotes = []
    for index, (line, _) in enumerate(verses):
        quote = "".join(letters for _, letters in verses[index:])[:98]
        if len(quote) < 98:
            break
        quotes.append((line, quote))
        if len(quotes) == 8:
            break
    assert len(quotes) == 8
    return quotes


def plant(quote, alphabet, chart_seed, affine_seed):
    chart_rng = random.Random(chart_seed)
    glyphs = list(range(FIELD))
    chart_rng.shuffle(glyphs)
    start = chart_rng.randrange(FIELD)

    affine_rng = random.Random(affine_seed)
    slopes = affine_rng.sample(range(1, FIELD), len(alphabet))
    assert any(slope not in (1, FIELD - 1) for slope in slopes)
    key = {letter: (a, affine_rng.randrange(FIELD)) for letter, a in zip(alphabet, slopes)}

    coordinate = start
    path = [glyphs[coordinate]]
    for letter in quote:
        a, b = key[letter]
        coordinate = (a * coordinate + b) % FIELD
        path.append(glyphs[coordinate])
    return glyphs, start, key, path


def replay_plant(quote, glyphs, start, key, path):
    """Rebuild the labelled moves from inverse lookups before tracing the path."""
    tables = {}
    for letter, (a, b) in key.items():
        inv = pow(a, -1, FIELD)
        tables[letter] = {
            glyphs[(destination - b) * inv % FIELD]: label
            for destination, label in enumerate(glyphs)
        }

    glyph = glyphs[start]
    assert glyph == path[0]
    for index, letter in enumerate(quote):
        glyph = tables[letter][glyph]
        assert glyph == path[index + 1]
    return tables


def complete_counterkey(alphabet, training, coordinates, seed):
    fixed = {letter: {} for letter in alphabet}
    for letter, u, v in training:
        source, target = coordinates[u], coordinates[v]
        assert fixed[letter].setdefault(source, target) == target

    rng = random.Random(seed)
    tables = {}
    accidental_affine = {}
    for letter, constraints in fixed.items():
        assert len(set(constraints.values())) == len(constraints)
        sources = [x for x in range(FIELD) if x not in constraints]
        destinations = sorted(set(range(FIELD)).difference(constraints.values()))
        rng.shuffle(destinations)
        completed = constraints | dict(zip(sources, destinations))
        table = [completed[x] for x in range(FIELD)]
        assert sorted(table) == list(range(FIELD))
        tables[letter] = table

        b = table[0]
        a = (table[1] - b) % FIELD
        if all(y == (a * x + b) % FIELD for x, y in enumerate(table)):
            accidental_affine[letter] = (a, b)

    for letter, u, v in training:
        assert tables[letter][coordinates[u]] == coordinates[v]
    return tables, fixed, accidental_affine


def all_match_chance(queries, fixed):
    pairs = {(row["letter"], row["source"]) for row in queries}
    by_letter = Counter(letter for letter, _ in pairs)
    denominator = 1
    for letter, checked in by_letter.items():
        available = FIELD - len(fixed[letter])
        assert checked <= available
        denominator *= prod(range(available - checked + 1, available + 1))
    return len(pairs), Fraction(1, denominator)


def score_case(quote, start_line, seeds, affine):
    alphabet = sorted(set(quote))
    glyphs, start, key, path = plant(quote, alphabet, seeds["chart"], seeds["affine"])
    true_tables = replay_plant(quote, glyphs, start, key, path)
    coordinates = {glyph: coordinate for coordinate, glyph in enumerate(glyphs)}
    training = affine.training_edges(quote, path)
    assert len(training) == 65
    anchors = {glyph: coordinates[glyph] for glyph in affine.anchor_order(training)[:ANCHORS]}
    closure = None
    if len(anchors) == ANCHORS:
        closure = affine.close_training(FIELD, sorted(set(training)), anchors)

    counterkey, fixed, accidental_affine = complete_counterkey(
        alphabet, training, coordinates, seeds["counterkey"]
    )
    training_pairs = {(letter, source) for letter, source, _ in training}
    holdout = []
    for index in range(0, len(quote), 3):
        letter, source = quote[index], path[index]
        if closure is None:
            predicted, coordinate, reason = None, None, "anchor_shortfall"
        else:
            predicted, coordinate, reason = affine.predict(FIELD, closure, letter, source)
        holdout.append({
            "index": index,
            "letter": letter,
            "source": source,
            "novel": (letter, source) not in training_pairs,
            "predicted_label": predicted,
            "predicted_coordinate": coordinate,
            "uncovered_reason": reason,
            "true_target": true_tables[letter][source],
            "counterkey_target": glyphs[counterkey[letter][coordinates[source]]],
        })
    assert len(holdout) == 33

    forced = [row for row in holdout if row["predicted_label"] is not None]
    novel = [row for row in forced if row["novel"]]
    unique_queries, chance = all_match_chance(novel, fixed)
    return {
        "quote": quote,
        "start_line": start_line,
        "seeds": seeds,
        "chart_by_coordinate": glyphs,
        "start_coordinate": start,
        "planted_key": key,
        "trajectory": path,
        "training_edges": len(training),
        "distinct_training_edges": len(set(training)),
        "counterkey_training_matches": len(training),
        "anchors": anchors,
        "closure_conflict": closure.conflict if closure is not None else "anchor_shortfall",
        "closure_coordinates": closure.coordinates if closure is not None else {},
        "closure_moves": closure.moves if closure is not None else {},
        "counterkey_tables": counterkey,
        "accidental_affine_tables": accidental_affine,
        "holdout": holdout,
        "forced": len(forced),
        "forced_novel": len(novel),
        "unique_forced_novel_pairs": unique_queries,
        "affine_correct": sum(row["predicted_label"] == row["true_target"] for row in forced),
        "counterkey_correct_novel": sum(row["counterkey_target"] == row["true_target"] for row in novel),
        "all_match_chance_exact": str(chance),
    }


def main():
    signal.alarm(300)
    start = perf_counter()
    assert sha256(W017.read_bytes()).hexdigest() == W017_HASH
    sys.path.insert(0, str(W017.parent))
    import affine_quote_moves as affine

    queue_rng = random.Random(QUEUE_SEED)
    cases = []
    for line, quote in extract_quotes():
        seeds = {name: queue_rng.getrandbits(64) for name in ("chart", "affine", "counterkey")}
        cases.append(score_case(quote, line, seeds, affine))

    coverage = sum(case["forced_novel"] >= 8 for case in cases)
    affine_errors = sum(case["forced"] - case["affine_correct"] for case in cases)
    counterkey_passes = sum(case["counterkey_correct_novel"] == case["forced_novel"] for case in cases)
    invalid_closures = sum(isinstance(case["closure_conflict"], dict) for case in cases)
    if invalid_closures or coverage < 6:
        verdict = "UNCLEAR"
    elif affine_errors == 0 and counterkey_passes <= 1:
        verdict = "SIGNAL"
    else:
        verdict = "NOTHING"

    receipt = {
        "python": sys.version.split()[0],
        "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "w017_script_sha256": W017_HASH,
        "book_sha256": BOOK_HASH,
        "field": FIELD,
        "anchor_budget": ANCHORS,
        "queue_seed": QUEUE_SEED,
        "menu_size": 1,
        "coverage_cases": coverage,
        "affine_errors": affine_errors,
        "counterkey_all_matching_cases": counterkey_passes,
        "invalid_affine_closures": invalid_closures,
        "verdict": verdict,
        "cases": cases,
        "seconds": perf_counter() - start,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(f"{OUTPUT.relative_to(ROOT)} ({OUTPUT.stat().st_size} bytes)")
    print(f"{verdict}: coverage {coverage}/8, affine errors {affine_errors}, counterkey passes {counterkey_passes}/8")


if __name__ == "__main__":
    main()
