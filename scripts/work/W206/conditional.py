"""Per-packet conditioning for the original twelve raw W206 features."""
from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from itertools import combinations
import json
from math import lcm
import random
from statistics import median
from time import perf_counter

import clock_control as clock
from literal import pack, unpack
import replay
import screen

SIZE = 32
TRAIN = 64
REFERENCE = 199
TOTAL = TRAIN + 1 + REFERENCE
TESTS = ("absolute", "repeat_excess")


def stream(language, role):
    return random.Random(f"W206:conditional:{language}:{role}")


def fit(vectors):
    columns = list(zip(*vectors))
    centers = [median(column) for column in columns]
    scales = [max(1, median(abs(x - m) for x in column)) for column, m in zip(columns, centers)]
    return centers, scales


def oriented(vector, centers, scales):
    terms = [Fraction(x - m) / Fraction(d) for x, m, d in zip(vector, centers, scales)]
    return (sum(map(abs, terms)), sum(terms[-5:]))


def test(plant, draws):
    centers, scales = fit(draws[:TRAIN])
    parent = oriented(plant, centers, scales)
    pseudo = oriented(draws[TRAIN], centers, scales)
    bank = [oriented(vector, centers, scales) for vector in draws[TRAIN + 1:]]
    table = {}
    for index, name in enumerate(TESTS):
        values = [v[index] for v in bank]
        authentic = 1 + sum(v >= parent[index] for v in values)
        pseudo_tail = 1 + sum(v >= pseudo[index] for v in values)
        table[name] = {
            "authentic_tail": authentic, "pseudo_parent_tail": pseudo_tail, "denominator": REFERENCE + 1,
            "authentic_hit": authentic <= 5, "pseudo_parent_hit": pseudo_tail <= 5,
            "authentic_score": float(parent[index]), "pseudo_parent_score": float(pseudo[index]),
        }
    return {"centers": centers, "scales": scales, "tails": table}


def one_packet(language, index, spec, runes, layout):
    row = clock.parent_record(language, index + 100, spec, runes, layout, seed_fn=stream)
    if row["status"] != "ok":
        return row
    parent = tuple(bytes(body) for body in row.pop("edited"))
    samples, features = [], []
    rng = stream(language, f"packet:{index}:shuffle")
    rounds = 0
    for _ in range(TOTAL):
        candidate, attempts, _ = screen.uniform_control(parent, layout, rng)
        rounds += attempts
        if candidate is None:
            row["status"] = "shuffle_cap"
            break
        samples.append(pack(candidate))
        features.append(screen.feature_vector(candidate, layout))
    parent_vector = screen.feature_vector(parent, layout)
    row.update(parent=pack(parent), parent_vector=parent_vector, samples=samples,
               sample_vectors=features, rounds=rounds, saved_draws=len(samples))
    if row["status"] == "ok":
        row["test"] = test(parent_vector, features)
    return row


def run():
    start = screen.utc()
    tick = perf_counter()
    layout = screen.make_layout(screen.read_canonical())
    compact = {"started_utc": start, "editions": {}}
    bulk = {}
    for language in screen.ALPHABETS:
        runes, source = screen.read_runes(language)
        specifications = clock.fresh_windows(language, runes, "hold", range(25, 50),
                                              skip=1008, count=SIZE, seed_fn=stream)
        rows = [one_packet(language, index, spec, runes, layout)
                for index, spec in enumerate(specifications)]
        valid = [row for row in rows if row["status"] == "ok"]
        results = {}
        for name in TESTS:
            authentic = sum(row["test"]["tails"][name]["authentic_hit"] for row in valid)
            pseudo = sum(row["test"]["tails"][name]["pseudo_parent_hit"] for row in valid)
            results[name] = {"authentic": authentic, "pseudo_parent": pseudo, "total": len(valid),
                             "pass": len(valid) == SIZE and authentic >= 24 and pseudo <= 2}
        bulk[language] = rows
        compact["editions"][language] = {"source": source, "scores": results, "rows": [
            {key: value for key, value in row.items()
             if key not in ("parent", "samples", "sample_vectors", "rank_images", "edits")} for row in rows
        ]}
    compact["bulk"] = screen.seal_packets("conditional", bulk)
    compact["runtime_seconds"] = perf_counter() - tick
    compact["ended_utc"] = screen.utc()
    screen.save_json(screen.RESULT / "conditional.json", compact)
    print(json.dumps({lang: row["scores"] for lang, row in compact["editions"].items()}, indent=2))


def direct_geometry(masks):
    """Enumerate lag endpoints and complete windows from separate CSV framing."""
    geometry = []
    for mask in masks:
        free = [i for i, blocked in enumerate(mask) if not blocked]
        pairs = [[] for _ in range(7)]
        for a, b in combinations(free, 2):
            distance = b - a
            if 2 <= distance <= 8:
                pairs[distance - 2].append((a, b))
        addresses = [[i for i in range(len(mask) - width + 1) if not any(mask[i:i + width])]
                     for width in range(6, 11)]
        geometry.append((pairs, addresses))
    return geometry


def alternative_vector(packet, geometry):
    lags, recurrences = [0] * 7, [0] * 5
    for row, (pairs, address_lists) in zip(packet, geometry):
        for k, endpoints in enumerate(pairs):
            lags[k] += sum(row[a] == row[b] for a, b in endpoints)
        for k, starts in enumerate(address_lists):
            width = k + 6
            by_equal_positions = defaultdict(list)
            for i in starts:
                word = row[i:i + width]
                if len(set(word)) < width:
                    by_equal_positions[replay.shape(word)].append((i, word))
            for peers in by_equal_positions.values():
                for (i, one), (j, two) in combinations(peers, 2):
                    recurrences[k] += j - i >= width and one != two
    return lags + recurrences


def rank_audit(parent, training, pseudo, references, saved):
    centers = [median(coordinate) for coordinate in zip(*training)]
    scales = [max(1, median(abs(x - c) for x in coordinate))
              for c, coordinate in zip(centers, zip(*training))]
    assert centers == saved["centers"] and scales == saved["scales"]
    doubles = [int(x * 2) for x in scales]
    denominator = lcm(*doubles)
    weights = [denominator // s for s in doubles]

    def project(vector):
        delta = [(2 * x - int(2 * m)) * weight
                 for x, m, weight in zip(vector, centers, weights)]
        return sum(abs(x) for x in delta), sum(delta[7:])

    bank = list(zip(*(project(v) for v in references)))
    hits = {name: {} for name in TESTS}
    for label, candidate in (("authentic", parent), ("pseudo_parent", pseudo)):
        for name, value, values in zip(TESTS, project(candidate), bank):
            values = sorted((*values, value))
            tail = len(values) - bisect_left(values, value)
            assert values[bisect_right(values, value) - 1] == value
            assert tail == saved["tails"][name][f"{label}_tail"]
            assert (tail / 200 <= .025) == saved["tails"][name][f"{label}_hit"]
            hits[name][label] = int(tail / 200 <= .025)
    return hits


def audit():
    start = screen.utc()
    tick = perf_counter()
    compact = json.loads((screen.RESULT / "conditional.json").read_text())
    spec = compact["bulk"]
    encoded = (screen.ROOT / spec["path"]).read_bytes()
    assert replay.checksum(encoded) == {key: spec[key] for key in ("bytes", "sha256")}
    pairs = json.loads(gzip.decompress(encoded))
    canonical, masks, _ = replay.load_frame()
    geometry = direct_geometry(masks)
    earlier = [json.loads((screen.RESULT / f"{name}.json").read_text())
               for name in ("calibration", "clock", "transitions", "literal")]
    summary = {"started_utc": start, "editions": {}}
    for language, data in pairs.items():
        seen = set()
        for prior, key in zip(earlier, ("records", "rows", "rows", "rows")):
            for row in prior["editions"][language][key]:
                seen.update((rune, start // 136) for rune, start, _ in row["specs"])
        counts = {name: Counter() for name in TESTS}
        runes = replay.book_runes(language, compact["editions"][language]["source"])
        comparisons = histograms = 0
        parents = 0
        for row, saved in zip(data, compact["editions"][language]["rows"]):
            assert row["status"] == saved["status"]
            for rune, address, _ in row["specs"]:
                tile = rune, address // 136
                assert rune >= 25 and tile not in seen
                seen.add(tile)
            if row["status"] != "ok":
                continue
            parent = unpack(row["parent"])
            expected_histograms = [Counter(panel) for panel in parent]
            replay.paired_audit({**row, "edited": parent, "template": parent}, canonical, masks,
                                language, runes)
            parents += 1
            base_vector = replay.direct_features(parent, masks)[0]
            assert base_vector == row["parent_vector"]
            validation = []
            for index, (encoded, expected) in enumerate(zip(row["samples"], row["sample_vectors"])):
                candidate = unpack(encoded)
                for body, flags, original, histogram in zip(candidate, masks, parent, expected_histograms):
                    assert Counter(body) == histogram
                    assert not any(a == b for a, b in zip(body, body[1:]))
                    assert all(a == b for a, b, fixed in zip(body, original, flags) if fixed)
                    histograms += 1
                vector = alternative_vector(candidate, geometry)
                assert vector == expected, (language, row["id"], index)
                if index in (0, TRAIN, TRAIN + REFERENCE):
                    assert vector == replay.direct_features(candidate, masks)[0]
                validation.append(vector)
                comparisons += 1
            assert len(validation) == TOTAL
            hits = rank_audit(base_vector, validation[:TRAIN], validation[TRAIN],
                              validation[TRAIN + 1:], saved["test"])
            for name in TESTS:
                counts[name].update(hits[name])
        for name in TESTS:
            for label, count in counts[name].items():
                assert compact["editions"][language]["scores"][name][label] == count
        summary["editions"][language] = {
            "parents": parents, "matched_body_histograms": histograms,
            "replayed_null_feature_vectors": comparisons, "hit_counts": counts,
        }
    summary["status"] = "pass"
    summary["runtime_seconds"] = perf_counter() - tick
    summary["ended_utc"] = screen.utc()
    screen.save_json(screen.RESULT / "conditional_replay.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("run", "replay"))
    options = parser.parse_args()
    if options.phase == "run":
        run()
    else:
        audit()
