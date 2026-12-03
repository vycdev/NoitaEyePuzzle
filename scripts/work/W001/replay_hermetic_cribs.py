"""Replay the two fixed W001 cribs and their controls."""

import csv
import hashlib
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import corpus


CRIBS = (
    ("east4", "opening", "There is no good that can"),
    ("east1", "suffix",
     "Sublime that which is the lowest, and make that which is the highest, the lowest"),
)
SEED = 20261203001
REPLICATES = 999


def compare_pairs(plain, glyphs):
    """Scan pairs by the point at which the relation first becomes testable."""
    assert len(plain) == len(glyphs)
    repeat_splits = glyph_merges = 0
    first = None
    for right in range(len(plain)):
        for left in range(right):
            same_char = plain[left] == plain[right]
            same_glyph = glyphs[left] == glyphs[right]
            if same_char != same_glyph:
                repeat_splits += same_char
                glyph_merges += same_glyph
                if first is None:
                    first = [left, right]
    return {
        "first_conflict": first,
        "repeated_char_distinct_glyph": repeat_splits,
        "distinct_char_repeated_glyph": glyph_merges,
        "disagreements": repeat_splits + glyph_merges,
        "pairs": len(plain) * (len(plain) - 1) // 2,
    }


def signature(sequence):
    return [sequence.index(symbol) for symbol in sequence]


def exact_round_trip(plain, glyphs):
    forward = dict(zip(plain, glyphs))
    inverse = dict(zip(glyphs, plain))
    return (
        [forward[char] for char in plain] == glyphs
        and "".join(inverse[glyph] for glyph in glyphs) == plain
    )


def run_plants(plain):
    key = {char: i for i, char in enumerate(sorted(set(plain)), start=1)}
    positive = [key[char] for char in plain]
    clean = compare_pairs(plain, positive)
    assert clean["disagreements"] == 0
    assert signature(plain) == signature(positive)
    assert exact_round_trip(plain, positive)

    counts = Counter(plain)
    right = next(i for i, char in enumerate(plain)
                 if counts[char] == 2 and plain.index(char) < i)
    left = plain.index(plain[right])
    negative = positive.copy()
    negative[right] = 0
    corrupted = compare_pairs(plain, negative)
    assert corrupted["disagreements"] == 1
    assert corrupted["first_conflict"] == [left, right]
    assert signature(plain) != signature(negative)
    assert not exact_round_trip(plain, negative)
    return {"positive": clean, "one_conflict": corrupted, "one_conflict_character": plain[right]}


def held_out(plain, glyphs):
    split = len(plain) // 2
    key = dict(zip(plain[:split], glyphs[:split]))
    eligible = [i for i in range(split, len(plain)) if plain[i] in key]
    if not exact_round_trip(plain[:split], glyphs[:split]):
        return {"split": split, "eligible": eligible, "training_bijection": False, "correct": None}
    correct = [i for i in eligible if key[plain[i]] == glyphs[i]]
    return {"split": split, "eligible": eligible, "training_bijection": True, "correct": correct}


def compare_window(message, alignment, quote, plain, csv_glyphs):
    body = message["values"][1:]
    start = 0 if alignment == "opening" else len(body) - len(plain)
    end = start + len(plain)
    assert 0 <= start < end <= len(body)
    glyphs = body[start:end]
    raw_start, raw_end = start + 1, end + 1
    csv_window = [csv_glyphs[i] for i in range(raw_start, raw_end)]
    assert glyphs == csv_window
    physical = corpus.triangles(message["rows"])[raw_start:raw_end]
    assert physical == message["trigrams"][raw_start:raw_end]
    assert glyphs == [triangle["value"] for triangle in physical]

    comparison = compare_pairs(plain, glyphs)
    compatible = comparison["disagreements"] == 0
    assert (signature(plain) == signature(csv_window)) == compatible
    assert exact_round_trip(plain, csv_window) == compatible
    witness = [
        {"quote_index": i, "character": plain[i], "body_index": start + i,
         "raw_index": physical[i]["index"], "glyph": glyphs[i],
         "physical_coordinates": physical[i]["coordinates"]}
        for i in comparison["first_conflict"] or []
    ]
    return {
        "alignment": alignment,
        "quote": quote,
        "normalized_quote": plain,
        "body_window": [start, end],
        "raw_window": [raw_start, raw_end],
        "glyphs": glyphs,
        "distinct_characters": len(set(plain)),
        "distinct_glyphs": len(set(glyphs)),
        "comparison": comparison,
        "witness": witness,
        "compatible": compatible,
        "held_out": held_out(plain, glyphs),
    }


def run_null(windows):
    rng = random.Random(SEED)
    null_scores = {name: [] for name in windows}
    histograms = {name: Counter(result["normalized_quote"]) for name, result in windows.items()}
    replicates_any_exact = 0
    for _ in range(REPLICATES):
        hits = []
        for name, result in windows.items():
            shuffled = list(result["normalized_quote"])
            rng.shuffle(shuffled)
            assert Counter(shuffled) == histograms[name]
            score = compare_pairs(shuffled, result["glyphs"])["disagreements"]
            null_scores[name].append(score)
            hits.append(score == 0)
        replicates_any_exact += any(hits)

    for name, result in windows.items():
        scores = null_scores[name]
        observed = result["comparison"]["disagreements"]
        at_least_as_close = sum(score <= observed for score in scores)
        p = (1 + at_least_as_close) / (1 + REPLICATES)
        result["null"] = {
            "exact_hits": scores.count(0),
            "at_least_as_close": at_least_as_close,
            "p_diagnostic": p,
            "p_diagnostic_bonferroni": min(1.0, p * len(windows)),
            "score_histogram": dict(sorted(Counter(scores).items())),
        }
    return replicates_any_exact


def main(started_utc):
    start = time.perf_counter()
    note = (ROOT / "notes/work/WORK_W001.md").read_text(encoding="utf-8")
    protocol = note.split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0]
    plants = {}
    for name, _, quote in CRIBS:
        assert f"`{quote}`" in protocol
        plants[name] = run_plants(quote.replace(" ", ""))

    messages = corpus.load()
    csv_glyphs = {name: {} for name, _, _ in CRIBS}
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["message"] in csv_glyphs:
                csv_glyphs[row["message"]][int(row["index"])] = int(row["value"])
    windows = {
        name: compare_window(messages[name], alignment, quote, quote.replace(" ", ""), csv_glyphs[name])
        for name, alignment, quote in CRIBS
    }
    replicates_any_exact = run_null(windows)
    family_p = (1 + replicates_any_exact) / (1 + REPLICATES)
    prediction_pass = any(
        result["compatible"] and len(result["held_out"]["eligible"]) >= 5
        and result["held_out"]["correct"] == result["held_out"]["eligible"]
        for result in windows.values()
    )
    verdict = "NOTHING"
    if any(result["compatible"] for result in windows.values()):
        verdict = "SIGNAL" if prediction_pass and family_p <= .05 else "UNCLEAR"

    print(json.dumps({
        "started_utc": started_utc,
        "elapsed_seconds": time.perf_counter() - start,
        "python": sys.version.split()[0],
        "protocol_sha256": hashlib.sha256(protocol.encode("utf-8")).hexdigest(),
        "seed": SEED,
        "null_replicates": REPLICATES,
        "menu_size": len(windows),
        "plants": plants,
        "windows": windows,
        "replicates_any_exact": replicates_any_exact,
        "family_p_if_observed_exact": family_p,
        "verdict": verdict,
    }, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
