"""Check band-8 geometry, holdout transfer, chart ties and alignment nulls."""

import hashlib
import json
import random
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb
from time import perf_counter

from overlap import EAST, INPUT, NAMES, PLANTS, RESULT, SCALE, build_bins, extract, global_bins, scaled_jaccard


OUT = RESULT.parent / "followup.json"
BAND, WIDTH = 8, 15
SIZE = SCALE * WIDTH
ARMS = ("side_specific", "pooled")
POS_SEEDS = {"permutation": 18704, "rotation": 18705}
DOSES = (0, 0.25, 0.5, 0.75, 1)


def active(rows):
    return tuple(i for i, sequence in enumerate(rows) if sequence)


def eligible_masks(rows, possible_east_sizes=(4,)):
    donors = active(rows)
    missing = len(rows) - len(donors)
    for k in possible_east_sizes:
        weight = comb(missing, 5 - k)
        for side in combinations(donors, k):
            yield side, weight


def partition(rows, side):
    e = [rows[i] for i in active(rows) if i in side]
    w = [rows[i] for i in active(rows) if i not in side]
    return e, w


def mask_scores(rows, side, pooled):
    """Integer sums using the closed form for side-column bin occupancy."""
    e, w = partition(rows, side)
    e_map, w_map = global_bins(e, 8), global_bins(w, 8)
    raw = pooled_global = pooled_column = side_global = side_column = 0
    for e_cell, w_cell in zip(zip(*e), zip(*w)):
        local = build_bins(e_cell + w_cell, 2)
        n_e, n_w = [(len(set(values)) + 1) // 2 for values in (e_cell, w_cell)]
        raw += scaled_jaccard(e_cell, w_cell)
        pooled_global += scaled_jaccard([pooled[v] for v in e_cell], [pooled[v] for v in w_cell])
        pooled_column += scaled_jaccard([local[v] for v in e_cell], [local[v] for v in w_cell])
        side_global += scaled_jaccard([e_map[v] for v in e_cell], [w_map[v] for v in w_cell])
        side_column += SCALE // max(n_e, n_w) * min(n_e, n_w)
    return {"raw": raw, "pooled_global": pooled_global, "pooled_column": pooled_column,
            "side_global": side_global, "side_column": side_column}


def gains(scores, matched=False):
    return (scores["side_global"] - scores["pooled_global"],
            scores["side_column"] - scores["pooled_column" if matched else "pooled_global"])


def score_matrix(rows, all_sizes=False):
    assert len(active(rows)) == 6 and min(len(row) for row in rows if row) == WIDTH
    sizes = (2, 3, 4, 5) if all_sizes else (4,)
    pooled = global_bins(rows, 8)
    return {side: (mask_scores(rows, side, pooled), weight) for side, weight in eligible_masks(rows, sizes)}


def summarize_rank(rows, matrix, matched=False):
    physical = tuple(i for i in active(rows) if i in EAST)
    target_scores = matrix[physical][0]
    target_gains = gains(target_scores, matched)
    cutoff = max(target_gains)
    strata = {}
    for side, (score, weight) in matrix.items():
        group = strata.setdefault(len(side), {"unique": 0, "labels": 0, "at_least_physical": 0, "ties": 0})
        result = max(gains(score, matched))
        group["unique"] += 1
        group["labels"] += weight
        group["at_least_physical"] += weight * (result >= cutoff)
        group["ties"] += weight * (result == cutoff)
    return {"physical_gains": [str(Fraction(gain, SIZE)) for gain in target_gains],
            "rank": sum(group["at_least_physical"] for group in strata.values()),
            "denominator": sum(group["labels"] for group in strata.values()), "strata": strata}


def verify_local_identity(original, rows):
    checked = 0
    for entry in original["splits"]:
        if not entry["columns"]:
            continue
        e, w = partition(rows, entry["east"])
        predicted = sum((1 if len({panel[col] for panel in e}) <= 2 else Fraction(1, 2))
                        for col in entry["columns"]) / Fraction(len(entry["columns"]))
        assert predicted == Fraction(entry["averages"]["side_column"])
        for col in entry["columns"]:
            pools = [[panel[col] for panel in panels] for panels in (e, w)]
            observed = [set(build_bins(values, 2).values()) for values in pools]
            formula = [{2} if len(set(values)) <= 2 else {1, 2} for values in pools]
            assert observed == formula
            checked += 1
    return checked


def tie_audit(rows, chart_count=512):
    rng = random.Random(18703)
    original = score_matrix(rows)
    physical = tuple(i for i in active(rows) if i in EAST)
    records = []
    for _ in range(chart_count):
        chart = rng.sample(range(25), 25)
        renamed = [[chart[v] for v in row] for row in rows]
        matrix = score_matrix(renamed)
        for side, (score, _) in matrix.items():
            assert all(score[field] == original[side][0][field] for field in ("raw", "side_column"))
        report = summarize_rank(renamed, matrix)
        records.append([report["rank"], *report["physical_gains"], str(Fraction(matrix[physical][0]["pooled_global"], SIZE))])
    return records


def transfer(rows, side):
    east, west = partition(rows, side)
    cells = 0
    scores = Counter({name: 0 for name in ("pooled_global", "pooled_column", "side_global", "side_column", "both_unseen")})
    for east_id, held_e in enumerate(east):
        train_e = east[:east_id] + east[east_id + 1:]
        for west_id, held_w in enumerate(west):
            train_w = west[:west_id] + west[west_id + 1:]
            train_all = train_e + train_w
            pooled = global_bins(train_all, 8)
            east_bins, west_bins = global_bins(train_e, 8), global_bins(train_w, 8)
            for col in range(WIDTH):
                e, w = held_e[col], held_w[col]
                ec, wc = [build_bins((row[col] for row in train), 2) for train in (train_e, train_w)]
                pc = build_bins((row[col] for row in train_all), 2)
                scores["pooled_global"] += pooled[e] == pooled[w]
                scores["pooled_column"] += pc.get(e, 0) == pc.get(w, 0)
                scores["side_global"] += east_bins[e] == west_bins[w]
                scores["side_column"] += ec.get(e, 0) == wc.get(w, 0)
                scores["both_unseen"] += e not in ec and w not in wc
                cells += 1
    return dict(scores), cells


def transfer_report(rows):
    physical = tuple(i for i in active(rows) if i in EAST)
    entries = []
    for side, weight in eligible_masks(rows):
        score, cells = transfer(rows, side)
        dg, dc = gains(score, matched=True)
        entries.append({"east_donors": side, "weight": weight, "counts": score, "cells": cells,
                        "maximum_gain": str(Fraction(max(dg, dc), cells))})
    target = next(row for row in entries if row["east_donors"] == physical)
    rank = sum(row["weight"] for row in entries if Fraction(row["maximum_gain"]) >= Fraction(target["maximum_gain"]))
    return {"rank": rank, "physical": target, "unique_splits": entries}


def altered_rows(rows, mechanism, rng):
    output = []
    for row in rows:
        if not row:
            output.append([])
            continue
        prefix = row[:WIDTH]
        if mechanism == "permutation":
            rng.shuffle(prefix)
        else:
            k = rng.randrange(WIDTH)
            prefix = prefix[k:] + prefix[:k]
        assert sorted(prefix) == sorted(row[:WIDTH])
        output.append(prefix + row[WIDTH:])
    return output


def position_report(rows):
    physical = tuple(i for i in active(rows) if i in EAST)
    pooled = global_bins(rows, 8)
    actual = mask_scores(rows, physical, pooled)
    threshold = max(gains(actual))
    results = {}
    for mechanism, seed in POS_SEEDS.items():
        rng = random.Random(seed)
        digest = hashlib.sha256()
        ranges = {"maximum": Counter(), "pooled_minus_raw": Counter()}
        checked = {}
        for i in range(2047):
            draw = altered_rows(rows, mechanism, rng)
            digest.update(bytes(v for row in draw for v in row))
            score = mask_scores(draw, physical, pooled)
            ranges["maximum"][max(gains(score))] += 1
            ranges["pooled_minus_raw"][score["pooled_global"] - score["raw"]] += 1
            if i < 16 or i >= 2031:
                checked[i] = score
        results[mechanism] = {"seed": seed, "upper_tail_hits": sum(n for x, n in ranges["maximum"].items() if x >= threshold),
                              "digest_sha256": digest.hexdigest(), "histograms": ranges, "sample_scores": checked}
    return {"physical": actual, "arms": results}


def packet_pair(lengths, dose, rng):
    chart = rng.sample(range(25), 25)
    latent = [rng.randrange(12) for _ in range(max(lengths))]
    shared, separate = [], []
    for panel, length in enumerate(lengths):
        foreground = [rng.random() < dose for _ in range(length)]
        background = rng.choices(chart, weights=range(25, 0, -1), k=length)
        offset = 0 if panel in EAST else 12
        shared.append([chart[latent[col]] if used else background[col] for col, used in enumerate(foreground)])
        separate.append([chart[offset + latent[col]] if used else background[col] for col, used in enumerate(foreground)])
    return shared, separate


def power_report(rows):
    rng = random.Random(18706)
    lengths = list(map(len, rows))
    out = {}
    for dose in DOSES:
        reports = {"common": [], "separate": []}
        for _ in range(256):
            shared, separate = packet_pair(lengths, dose, rng)
            if dose == 0:
                assert shared == separate
            for name, packet in (("common", shared), ("separate", separate)):
                report = summarize_rank(packet, score_matrix(packet))
                reports[name].append([report["rank"], *report["physical_gains"]])
        out[str(dose)] = reports
    return out


def main():
    started = perf_counter()
    _, data, _ = extract(json.loads(INPUT.read_text())["messages"], (BAND,))
    rows = data[BAND]
    primary = json.loads(RESULT.read_text())
    layout = primary["columns"][str(BAND)]
    original = primary["eye"][str(BAND)]
    plants = json.loads(PLANTS.read_text())
    controls = {}
    for name in ARMS:
        replacement = plants[name]["rows"]
        controls[name] = [[5 * replacement[n][BAND][c] + replacement[n][BAND + 1][c] for c in layout[i]]
                          for i, n in enumerate(NAMES)]
    strict = score_matrix(rows)
    assert summarize_rank(rows, strict)["rank"] == original["inclusive_rank"]
    result = {"side_column_formula_checked_columns": verify_local_identity(original, rows),
              "matched_baseline": summarize_rank(rows, strict, matched=True),
              "full_split_coverage": summarize_rank(rows, score_matrix(rows, all_sizes=True)),
              "tie_order": tie_audit(rows),
              "transfer": {name: transfer_report(band) for name, band in {"eye": rows, **controls}.items()},
              "position_controls": position_report(rows), "power": power_report(rows)}
    result["runtime_seconds"] = perf_counter() - started
    OUT.write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print("Geometry and primary-variant checks", result["matched_baseline"], result["full_split_coverage"], flush=True)
    print("Seconds", result["runtime_seconds"], flush=True)


if __name__ == "__main__":
    main()
