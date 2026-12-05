"""Verify W420's physical frame and every modular forecast by cross products."""

import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W420"
PANELS = ("east1", "east4", "west4", "east5")
STARTS = (1, 2, 5, 9)
P = 83

sys.path.insert(0, str(ROOT / "scripts"))
from corpus import triangles


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def physical_bodies():
    messages = load("data/derived/messages.json")["messages"]
    rows_by_message = defaultdict(list)
    with (ROOT / "data/derived/trigrams.csv").open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            rows_by_message[row["message"]].append((int(row["index"]), int(row["row_pair"]), row["type"],
                                                    tuple(map(int, row["digits_base5"])), int(row["value"])))
    physical = {}
    charts = {}
    frame_glyphs = {}
    count = 0
    for name, message in messages.items():
        rebuilt = triangles(message["rows"])
        from_rows = [(t["index"], t["row_pair"], t["type"], tuple(t["digits"]), t["value"]) for t in rebuilt]
        assert rebuilt == message["trigrams"]
        assert from_rows == rows_by_message[name]
        values = [t["value"] for t in rebuilt]
        assert values == message["values"]
        frame_glyphs[name] = values[0]
        physical[name] = values[1:]
        assert physical[name][0] == 66
        count += len(rebuilt)
    values = sorted({v for body in physical.values() for v in body})
    assert values == list(range(P))
    for panel, body in physical.items():
        assert all(a != b for a, b in zip(body, body[1:]))
        charts[panel] = [values.index(v) for v in body]
    return charts, {"physical_rows_checked": count, "body_values": sum(map(len, charts.values())),
                    "frame_glyphs": frame_glyphs, "all_body_anchor_66": True, "body_doubles": 0}


def rebuilt_menu():
    registry = load("results/plaintext_alphabets_20261011/ALPHABETS.json")["alphabets"]
    source_packet = load("results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json")
    codepoints = {a["id"]: [int(ch[2:], 16) for ch in a["codepoints"]] for a in registry}
    source_order_pins = {a["id"]: a["characters"] for a in source_packet["alphabet_assumptions"]}
    for a in registry:
        assert "".join(map(chr, codepoints[a["id"]])) == a["characters"] == source_order_pins[a["id"]]
    records = {}
    classes = defaultdict(list)
    for source in source_packet["cribs"]:
        points = list(map(ord, source["text"]))
        eligible = {aid for aid, alphabet in codepoints.items() if not set(points) - set(alphabet)}
        assert eligible == set(source["eligible_alphabet_ids"])
        for aid in sorted(eligible):
            p = tuple(codepoints[aid].index(ch) for ch in points)
            # If five ranks contain any distinct pair, the lexicographically first pair starts at zero.
            j = next((k for k in range(1, 5) if p[k] != p[0]), None)
            assert j is not None
            width = (p[j] - p[0]) % P
            normalized = tuple((v - p[0]) * pow(width, P - 2, P) % P for v in p)
            identifier = source["id"], aid
            records[identifier] = p, j
            classes[normalized].append(identifier)
    return records, classes


def details(p, j, threshold, bodies, start, seal):
    den = p[j] - p[0]
    train = bodies["east1"]
    e1_gap = train[start] - train[start - 1]
    span = train[start + j] - train[start + j - 1] - e1_gap
    i, seal_j, di, dj, a, b = seal
    assert (i, seal_j, di, dj) == (0, j, e1_gap % P, (e1_gap + span) % P)
    assert (a * den - span) % P == (a * p[0] + b - e1_gap) % P == 0
    assert bool(a) == bool(span % P)
    if not a:
        return ["zero_slope"], 0, 0

    zeros = [k for k, v in enumerate(p) if (span * (v - p[0]) + den * e1_gap) % P == 0]
    blocked_rank = -b * pow(a, P - 2, P) % P
    assert zeros == [k for k, v in enumerate(p) if v == blocked_rank]
    counts = []
    cumulative = []
    first_bad = len(p)
    for panel in PANELS:
        wire = bodies[panel]
        local_hits = []
        prefix_hits = []
        running_plain = 0
        for k, v in enumerate(p):
            pos = start + k
            residual = wire[pos] - wire[pos - 1] - e1_gap
            local_hits.append((den * residual - span * (v - p[0])) % P == 0)
            running_plain += v - p[0]
            from_boundary = wire[pos] - wire[start - 1]
            prefix_hits.append((den * (from_boundary - (k + 1) * e1_gap) - span * running_plain) % P == 0)
        assert not any(local_hits[k] for k in zeros)
        if panel == "east1" and False in local_hits:
            first_bad = local_hits.index(False)
        counts.append(sum(local_hits))
        cumulative.append(sum(prefix_hits))
    full = first_bad == len(p)
    second = sorted(counts[1:])[1]
    call = full and second >= threshold
    return ["call" if call else "tested", [int(call), int(full), first_bad, second], counts, cumulative, zeros], len(p), len(zeros)


def compare_observed(summary, bodies, records, classes):
    sealed = load("results/work/W420/sealed_coefficients.json")
    assert sealed["E1_training_body_indices_0_to_13"] == bodies["east1"][:14]
    coefficients = {tuple(row[:3]): row[3:] for row in sealed["rows"]}
    groups = summary["eye"]["classes"]
    assert {frozenset(map(tuple, g)) for g in groups} == {frozenset(g) for g in classes.values()}
    primary_rows = {(c, s): values for c, s, *values in summary["eye"]["rows"]}
    actual_matches = 0
    zero_obstructions = 0
    class_zero_obstructions = Counter()
    raw_zero_obstructions = Counter()
    best = (0, 0, 0, 0)
    calls = []
    for class_id, group in enumerate(groups):
        for start in STARTS:
            expected = primary_rows[class_id, start]
            for crib, aid in group:
                ranks, j = records[crib, aid]
                result, count, zeros = details(ranks, j, 12, bodies, start, coefficients[crib, aid, start])
                assert result == expected, (crib, aid, start, result, expected)
                actual_matches += count * len(PANELS)
                zero_obstructions += zeros
                raw_zero_obstructions[start] += bool(zeros)
            if result[0] != "zero_slope":
                best = max(best, tuple(result[1]))
                class_zero_obstructions[start] += bool(zeros)
            if result[0] == "call":
                calls.append([class_id, start])
    assert list(best) == summary["eye"]["score"]
    assert calls == summary["eye"]["calls"]
    return {"alias_classes": len(groups), "raw_sealed_rows_replayed": len(coefficients),
            "adjacent_forecast_cells_replayed": actual_matches, "cumulative_forecast_cells_replayed": actual_matches,
            "raw_zero_step_cells": zero_obstructions, "raw_zero_step_settings_by_start": raw_zero_obstructions,
            "unique_zero_step_settings_by_start": class_zero_obstructions, "score": best, "calls": calls}


def null_score(bodies, catalog, suffix=None):
    maximum = (0, 0, 0, 0)
    for start in STARTS:
        windows = [[bodies[name][t] - bodies[name][t - 1] for t in range(start, start + 19)] for name in PANELS]
        e1 = windows[0]
        for p, j in catalog:
            span = (e1[j] - e1[0]) % P
            if span == 0:
                continue
            length = len(p)
            q = p if suffix is None else [p[i] for i in suffix[length]]
            expected = [(span * v + e1[0]) % P for v in q]
            first_bad = next((k for k, target in enumerate(expected) if (target - e1[k]) % P), length)
            full = first_bad == length
            if not full and (maximum[1] or first_bad < maximum[2]):
                continue
            counts = sorted(sum((target - observed) % P == 0 for target, observed in zip(expected, gap))
                            for gap in windows[1:])
            score = int(full and counts[1] >= 12), int(full), first_bad, counts[1]
            maximum = max(maximum, score)
    return list(maximum)


def compare_nulls(summary, bodies, classes, records):
    catalog = [(p, records[members[0]][1]) for p, members in classes.items()]
    lengths = sorted({len(p) for p, _ in catalog})
    source_rng = random.Random(4201202)
    label_rng = random.Random(4201203)
    assert null_score(bodies, catalog) == summary["eye"]["score"]
    source_tail = 1
    rank_tail = 1
    source_scores = summary["nulls"]["source_scores"]
    rank_scores = summary["nulls"]["rank_scores"]
    assert len(source_scores) == len(rank_scores) == 399
    for old_source, old_rank in zip(source_scores, rank_scores):
        permutation = {}
        for length in lengths:
            indices = list(range(5, length))
            source_rng.shuffle(indices)
            permutation[length] = [0, 1, 2, 3, 4] + indices
        new_source = null_score(bodies, catalog, suffix=permutation)
        domain = [*range(66), *range(67, P)]
        label_rng.shuffle(domain)
        domain.insert(66, 66)
        relabel = {name: [domain[v] for v in bodies[name]] for name in PANELS}
        new_rank = null_score(relabel, catalog)
        assert old_source == new_source and old_rank == new_rank
        source_tail += new_source >= summary["eye"]["score"]
        rank_tail += new_rank >= summary["eye"]["score"]
    pairs = len(source_scores)
    assert (source_tail / (pairs + 1), rank_tail / (pairs + 1)) == (
        summary["nulls"]["source_p"], summary["nulls"]["rank_p"])
    return {"replayed_per_family": pairs, "source_inclusive_count": source_tail, "rank_inclusive_count": rank_tail}


def main():
    begun = perf_counter()
    summary = load("results/work/W420/primary.json")
    bodies, physical = physical_bodies()
    records, classes = rebuilt_menu()
    exact = compare_observed(summary, bodies, records, classes)
    nulls = compare_nulls(summary, bodies, classes, records)
    receipt = {"physical": physical, "observed": exact, "nulls": nulls, "seconds": perf_counter() - begun}
    (OUT / "replay.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
