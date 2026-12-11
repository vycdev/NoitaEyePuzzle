"""Score the frozen W453 menu and paired quote permutations."""

import argparse
import csv
import hashlib
import itertools
import json
import random
import sys
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W001"))
from replay_hermetic_cribs import CRIBS, compare_pairs, corpus, exact_round_trip, signature


NOTE = ROOT / "notes/work/WORK_W453.md"
JSON_INPUT = ROOT / "data/derived/messages.json"
CSV_INPUT = ROOT / "data/derived/trigrams.csv"
ORDER = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
RESERVED = tuple(wall for wall in ORDER if wall not in {"east1", "east2"})
QUOTE = CRIBS[1][2] + "."
FORMATS = {"spaced": QUOTE, "compact": QUOTE.replace(" ", "")}
SEED = 45320261211
REPLICATES = 999


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def longest_repeat(text):
    longest = 0
    best = []
    for left, right in itertools.combinations(range(len(text)), 2):
        length = 0
        while right + length < len(text) and text[left + length] == text[right + length]:
            length += 1
        if length > longest:
            longest = length
            best.clear()
        if length == longest:
            best.append((left, right, length))
    assert len(best) == 1
    return best[0]


def source_constraints():
    assert f"> {QUOTE}" in NOTE.read_text(encoding="utf-8")
    expected = {"spaced": (6, 41, 20, 21), "compact": (6, 34, 15, 18)}
    constraints = {}
    for name, text in FORMATS.items():
        left, right, length = longest_repeat(text)
        occupied = set(range(left, left + length)) | set(range(right, right + length))
        first = {}
        outside = []
        for i, char in enumerate(text):
            if i in occupied:
                continue
            if char in first:
                outside.append((first[char], i))
            first.setdefault(char, i)
        assert (left, right, length, len(outside)) == expected[name]
        start = 2 if name == "spaced" else 1
        end = length - 1 if name == "spaced" else length
        constraints[name] = {
            "quote": text,
            "fragment": text[left:left + length],
            "separation": right - left,
            "defining_pairs": [(left + i, right + i) for i in range(length)],
            "phrase_pairs": [(left + i, right + i) for i in range(start, end)],
            "outside_pairs": outside,
        }
        if name == "compact":
            constraints[name]["left_cut_pairs"] = constraints[name]["defining_pairs"][:-1]
    return constraints


def hits(values, pairs):
    return [int(values[left] == values[right]) for left, right in pairs]


def score(spec, labels):
    quote = spec["quote"]
    comparison = compare_pairs(quote, labels)
    compatible = comparison["disagreements"] == 0
    assert compatible == (signature(quote) == signature(labels))
    assert compatible == exact_round_trip(quote, labels)
    return {
        "glyphs": labels,
        "distinct_glyphs": len(set(labels)),
        "pairs": comparison,
        "compatible": compatible,
        "supplied_quote_replayed": quote if compatible else None,
        "defining": hits(labels, spec["defining_pairs"]),
        "phrase": hits(labels, spec["phrase_pairs"]),
        "left_cut": hits(labels, spec.get("left_cut_pairs", [])),
        "outside": hits(labels, spec["outside_pairs"]),
    }


def controls(constraints):
    records = {}
    for name, spec in constraints.items():
        quote = spec["quote"]
        key = {ch: 2 * i + (name == "spaced") for i, ch in enumerate(sorted(set(quote)))}
        clean = [key[ch] for ch in quote]
        split_at = next(right for _, right in spec["defining_pairs"] if quote[right].isalpha())
        split = clean.copy()
        split[split_at] = 82
        merge = clean.copy()
        merge[-1] = key["S"]
        pos, neg, collision = (score(spec, labels) for labels in (clean, split, merge))
        assert pos["compatible"] and all(pos["defining"]) and all(pos["outside"])
        assert not neg["compatible"] and sum(neg["defining"]) == len(pos["defining"]) - 1
        assert neg["pairs"]["repeated_char_distinct_glyph"] == quote.count(quote[split_at]) - 1
        assert neg["pairs"]["distinct_char_repeated_glyph"] == 0
        assert not collision["compatible"] and collision["defining"] == pos["defining"]
        assert collision["outside"] == pos["outside"]
        assert collision["pairs"]["repeated_char_distinct_glyph"] == 0
        assert collision["pairs"]["distinct_char_repeated_glyph"] == 1
        records[name] = {"literal": pos, "split": neg, "split_at": split_at, "merge": collision}
    return records


def physical_corpus():
    messages = corpus.load()
    with CSV_INPUT.open(newline="", encoding="utf-8") as handle:
        csv_rows = {wall: [] for wall in ORDER}
        for row in csv.DictReader(handle):
            csv_rows[row["message"]].append(row)
    physical = {}
    for wall in ORDER:
        message = messages[wall]
        triangles = corpus.triangles(message["rows"])
        assert triangles == message["trigrams"]
        assert [triangle["value"] for triangle in triangles] == message["values"]
        assert len(triangles) == len(csv_rows[wall])
        for triangle, row in zip(triangles, csv_rows[wall]):
            assert triangle["index"] == int(row["index"])
            assert triangle["row_pair"] == int(row["row_pair"])
            assert triangle["type"] == row["type"]
            assert triangle["digits"] == list(map(int, row["digits_base5"]))
            assert triangle["value"] == int(row["value"])
        physical[wall] = triangles
    return physical


def longest_glyph_runs(labels, lag):
    equal_at = [i for i in range(len(labels) - lag) if labels[i] == labels[i + lag]]
    runs = []
    for _, run in itertools.groupby(enumerate(equal_at), key=lambda x: x[1] - x[0]):
        group = [i for _, i in run]
        runs.append((group[0], len(group)))
    longest = max((length for _, length in runs), default=0)
    return [[start, start + lag, length] for start, length in runs if length == longest]


def score_window(physical, constraints, wall, name, inset):
    spec = constraints[name]
    end = len(physical[wall]) - inset
    start = end - len(spec["quote"])
    assert start >= 1
    triangles = physical[wall][start:end]
    result = score(spec, [triangle["value"] for triangle in triangles])
    first = result["pairs"]["first_conflict"]
    return {
        "wall": wall,
        "format": name,
        "inset": inset,
        "raw_window": [start, end],
        "body_window": [start - 1, end - 1],
        **result,
        "longest_runs_at_registered_lag": longest_glyph_runs(result["glyphs"], spec["separation"]),
        "first_conflict_triangles": [triangles[i] for i in first or []],
    }


def null_packets(constraints, windows):
    rng = random.Random(SEED)
    histograms = {name: Counter(quote) for name, quote in FORMATS.items()}
    glyph_partitions = [signature(window["glyphs"]) for window in windows]
    observed = max(Fraction(sum(w["defining"]), len(w["defining"])) for w in windows)
    fragment_maxima = Counter()
    exact_packets = exact_windows = fragment_exceedances = 0
    for _ in range(REPLICATES):
        spaced = list(QUOTE)
        rng.shuffle(spaced)
        quotes = {"spaced": spaced, "compact": [ch for ch in spaced if ch != " "]}
        assert {name: Counter(quote) for name, quote in quotes.items()} == histograms
        quote_partitions = {name: signature(quote) for name, quote in quotes.items()}
        quote_flags = {name: hits(quote, constraints[name]["defining_pairs"]) for name, quote in quotes.items()}
        exact = sum(quote_partitions[w["format"]] == part for w, part in zip(windows, glyph_partitions))
        maximum = max(Fraction(sum(a and b for a, b in zip(w["defining"], quote_flags[w["format"]])),
                               len(w["defining"])) for w in windows)
        exact_windows += exact
        exact_packets += bool(exact)
        fragment_exceedances += maximum >= observed
        fragment_maxima[maximum] += 1
    return {
        "seed": SEED,
        "packets": REPLICATES,
        "exact_packets": exact_packets,
        "exact_windows": exact_windows,
        "inclusive_tail_if_exact": (1 + exact_packets) / (1 + REPLICATES),
        "observed_max_fraction": str(observed),
        "fragment_exceedances": fragment_exceedances,
        "diagnostic_fragment_tail": (1 + fragment_exceedances) / (1 + REPLICATES),
        "fragment_maximum_histogram": {str(frac): fragment_maxima[frac] for frac in sorted(fragment_maxima)},
    }


def main(args):
    start = time.perf_counter()
    constraints = source_constraints()
    plants = controls(constraints)
    if args.source_only:
        print(json.dumps({"constraints": constraints, "controls": plants}, indent=2))
        return

    physical = physical_corpus()
    windows = [score_window(physical, constraints, wall, name, inset)
               for wall, name, inset in itertools.product(RESERVED, FORMATS, (0, 1))]
    context = [score_window(physical, constraints, "east1", "compact", 0),
               score_window(physical, constraints, "east2", "spaced", 0)]
    assert [w["raw_window"] for w in context] == [[32, 99], [37, 118]]
    null = null_packets(constraints, windows)
    exact = [w for w in windows if w["compatible"]]
    qualified = {w["wall"] for w in exact if w["inset"] == 0 and len(w["outside"]) >= 5 and all(w["outside"])}
    verdict = "NOTHING"
    if exact:
        verdict = "SIGNAL" if len(qualified) == 1 and null["inclusive_tail_if_exact"] <= .05 else "UNCLEAR"

    note = NOTE.read_text(encoding="utf-8")
    protocol = note.split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0]
    print(json.dumps({
        "started_utc": args.started_utc,
        "elapsed_seconds": time.perf_counter() - start,
        "python": sys.version.split()[0],
        "protocol_sha256": hashlib.sha256(protocol.encode("utf-8")).hexdigest(),
        "input_hashes": {path.name: sha256(path) for path in (JSON_INPUT, CSV_INPUT)},
        "menu_size": len(windows),
        "physical_trigrams_verified": sum(map(len, physical.values())),
        "constraints": constraints,
        "plants": plants,
        "windows": windows,
        "published_context": context,
        "null": null,
        "exact_trials": len(exact),
        "qualified_walls": sorted(qualified),
        "verdict": verdict,
    }, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("started_utc", help="UTC timestamp from date -u")
    parser.add_argument("--source-only", action="store_true", help="derive constraints and check controls only")
    main(parser.parse_args())
