"""Finite-menu acceptance frontiers from the sealed primary vectors."""

import itertools
import math
import time

from screen import ARMS, BULK, LANGUAGE, MODES, OUT, ROOT, nominee, pin, read, utc, write

SIZES = (1, 4, 16, 64)
UNION = "union"


def select(vectors, mode, true_language):
    if true_language is None:
        candidates = [nominee(vector[mode]) for vector in vectors]
        return max(candidates, key=lambda row: row[1])
    index = ("EN", "FI").index(true_language)
    return index, max(vector[mode][index] for vector in vectors)


def oracle(clean, negative):
    largest = [max((s for i, s in negative if index == i), default=None) for index in range(2)]
    passed = sum(largest[i] is None or s > largest[i] for i, s in clean)
    # Independent exhaustive breakpoints. Accepting at a score and accepting
    # immediately above it are the only cases needed for an inclusive cutoff.
    audited = 0
    for index in range(2):
        pos = [s for i, s in clean if i == index]
        neg = [s for i, s in negative if i == index]
        trial = {-math.inf, math.inf}
        for s in pos + neg:
            trial.add(s)
            trial.add(math.nextafter(s, math.inf))
        audited += max(sum(s >= x for s in pos) for x in trial if all(s < x for s in neg))
    assert audited == passed
    return largest, passed


def group_profile(rows, cutoffs, lang_condition):
    results = {}
    width = str(rows[0]["width"])
    assert all(str(row["width"]) == width for row in rows)
    for method, mode in enumerate(MODES):
        thresholds = [cutoffs[lang][width][method] for lang in ("EN", "FI")]
        truth = [select([row["clean"]], method, lang_condition) for row in rows]
        result = {}
        for size in SIZES:
            negatives = {}
            for arm in ARMS:
                negatives[arm] = [
                    select(row["menus"][arm]["scores"][:size], method, lang_condition)
                    for row in rows if row["menus"][arm]["status"] == "complete"
                ]
            negatives[UNION] = list(itertools.chain.from_iterable(negatives[arm] for arm in ARMS))
            result[size] = {}
            for arm, negative in negatives.items():
                largest, positives = oracle(truth, negative)
                result[size][arm] = {
                    "menus": len(negative), "oracle_retention": positives,
                    "largest_negative": largest,
                }
                if arm != UNION:
                    result[size][arm]["frozen_accept"] = sum(s >= thresholds[i] for i, s in negative)
        results[mode] = result
    return results


def main():
    start = time.perf_counter()
    seal = read(OUT / "primary_seal.json")
    path = BULK / "primary_scores.json.gz"
    assert pin(path) == seal["bulk"][str(path.relative_to(ROOT))]
    bulk = read(path)
    rows, cutoffs = bulk["rows"], bulk["cutoffs"]
    result = {}
    for (source, width), cell in itertools.groupby(rows, key=lambda row: (row["source"], row["width"])):
        group = list(cell)
        result[f"{source}/{width}"] = {
            "n": len(group),
            "deployed": group_profile(group, cutoffs, None),
            "known_language": group_profile(group, cutoffs, LANGUAGE[source]),
        }
    for width in (98, 117, 136):
        group = [row for row in rows if row["width"] == width and row["source"] != "epic_en"]
        result[f"both_FI/{width}"] = {
            "n": len(group),
            "deployed": group_profile(group, cutoffs, None),
            "known_language": group_profile(group, cutoffs, "FI"),
        }
    write(OUT / "frontier.json", {"utc": utc(), "primary_seal": pin(OUT / "primary_seal.json"),
                                  "sizes": SIZES, "cells": result,
                                  "wall_seconds": time.perf_counter() - start})


if __name__ == "__main__":
    main()
