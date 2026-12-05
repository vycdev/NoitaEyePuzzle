"""Finite two-score dominance certificates for the sealed W403 menus."""

from collections import Counter
import itertools
import math
import time

from screen import (ARMS, BULK, LANGUAGE, NOTE, OUT, ROOT, digest, nominee, pin,
                    read, utc, write)

SIZES = (1, 4, 16, 64)


def vector(scores, index):
    return scores[0][index], scores[1][index]


def dominates(anchor, candidates):
    return any(a >= anchor[0] and b >= anchor[1] for a, b in candidates)


def by_sweep(clean, alternatives):
    result = {}
    remaining = iter(sorted(alternatives, reverse=True))
    next_point = next(remaining, None)
    highest_tail = -math.inf
    for root, (whole, tail) in sorted(clean.items(), key=lambda row: -row[1][0]):
        while next_point is not None and next_point[0] >= whole:
            highest_tail = max(highest_tail, next_point[1])
            next_point = next(remaining, None)
        result[root] = highest_tail >= tail
    return result


def compare(rows, index, size, arms):
    positives = {row["id"]: vector(row["clean"], index) for row in rows}
    by_root = {row["id"]: [vector(scores, index) for arm in arms
                            if row["menus"][arm]["status"] == "complete"
                            for scores in row["menus"][arm]["scores"][:size]] for row in rows}
    all_alternatives = list(itertools.chain.from_iterable(by_root.values()))
    dominated = {root: dominates(point, all_alternatives) for root, point in positives.items()}
    assert dominated == by_sweep(positives, all_alternatives)
    own = {root: dominates(positives[root], points) for root, points in by_root.items()}
    assert all(value == by_sweep({root: positives[root]}, by_root[root])[root] for root, value in own.items())
    return {"remaining_clean": sum(not value for value in dominated.values()),
            "own_root_dominated": sum(own.values()),
            "undominated_ids": [root for root, flag in dominated.items() if not flag]}


def cut_passes(scores, limits, true_index):
    nominal = [nominee(mode) for mode in scores]
    known = all(mode[true_index] >= limits[true_index][i] for i, mode in enumerate(scores))
    deployed = all(score >= limits[lang][i] for i, (lang, score) in enumerate(nominal))
    return known, deployed


def check_rules(rows, limits, index):
    clean = [cut_passes(row["clean"], limits, index) for row in rows]
    metrics = {"clean": dict(zip(("known", "deployed", "agreement"),
                                 (sum(x[0] for x in clean), sum(x[1] for x in clean),
                                  sum(x[1] and nominee(row["clean"][0])[0] == nominee(row["clean"][1])[0]
                                      for x, row in zip(clean, rows)))))}
    for arm in ARMS:
        passed = Counter()
        for row in rows:
            menu = row["menus"][arm]
            if menu["status"] != "complete":
                continue
            passed["eligible"] += 1
            slot_calls = [cut_passes(s, limits, index) for s in menu["scores"]]
            passed["known"] += any(x[0] for x in slot_calls)
            passed["deployed"] += any(x[1] for x in slot_calls)
            p, q = menu["selected"]
            passed["agreement"] += (p["accept"] and q["accept"] and p["lang"] == q["lang"]
                                    and menu["offers"][p["slot"]] == menu["offers"][q["slot"]])
        metrics[arm] = passed
    return metrics


def main():
    start = time.perf_counter()
    seal = read(OUT / "primary_seal.json")
    path = BULK / "primary_scores.json.gz"
    assert pin(path) == seal["bulk"][str(path.relative_to(ROOT))]
    bulk = read(path)
    cells = {}
    for (source, width), group in itertools.groupby(bulk["rows"], key=lambda x: (x["source"], x["width"])):
        rows = list(group)
        index = ("EN", "FI").index(LANGUAGE[source])
        metrics = {}
        for size in SIZES:
            metrics[size] = {arm: compare(rows, index, size, (arm,)) for arm in ARMS}
            metrics[size]["union"] = compare(rows, index, size, ARMS)
        limits = [bulk["cutoffs"][lang][str(width)] for lang in ("EN", "FI")]
        cells[f"{source}/{width}"] = {"n": len(rows), "dominance": metrics,
                                      "frozen_conjunction": check_rules(rows, limits, index)}
    protocol = NOTE.read_text().split("### Follow-up 4", 1)[1].split("\n## Results\n", 1)[0].strip()
    write(OUT / "joint.json", {"utc": utc(), "primary_seal": pin(OUT / "primary_seal.json"),
                               "protocol_sha256": digest(protocol.encode()),
                               "script": pin(ROOT / "scripts/work/W403/joint.py"),
                               "sizes": SIZES, "cells": cells,
                               "wall_seconds": time.perf_counter() - start})


if __name__ == "__main__":
    main()
