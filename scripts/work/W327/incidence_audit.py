"""Independently replay count-aware pool selection from plaintext visits and pair counts."""

from bisect import bisect_right
from collections import Counter
from itertools import accumulate, pairwise
from math import fsum, isclose, log
from random import Random
from statistics import median
from time import process_time

import numpy as np

from audit import deck_emit, group_edges, literal_features, literal_key, objective, source_runes
from bench import LENGTHS, PAIRS, RESULTS, SCALE, load, save, sha, utc
from flat import CALIBRATION_PACKETS
from flat_audit import quota_check, weighted_replay
from incidence import ANCHORS, ARMS, OBJECTIVES, phase_files, window_exclusions


def frozen_probabilities(mode):
    if mode == "english":
        source = load(RESULTS / "calibration.json")
        opportunities = []
        for rune in source["runes"]:
            for index in range(rune["windows"]):
                opportunities.append(LENGTHS[index % 9])
        all_counts = source["counts_other_then_same"]
    else:
        source = load(RESULTS / "flat_calibration.json")
        opportunities = LENGTHS * CALIBRATION_PACKETS
        all_counts = source["counts"]
    classes = (3316, 87)
    grow = [[c + 1 for c in row] for row in all_counts["gap"]]
    marginal = [[(n + 1) / (sum(row) + 91) for n in row] for row in all_counts["marginal"]]
    gap = [[x / sum(row) for x in row] for row in grow]
    intensity = [[x / n / sum(length - b for length in opportunities) for b, x in enumerate(row, 1)]
                 for row, n in zip(grow, classes)]
    mean_events = [sum(row) / n / len(opportunities) for row, n in zip(grow, classes)]
    return {"marginal": marginal, "gap": gap, "intensity": intensity, "mean_events": mean_events}, source


def replay_packet(mode, fitted, held, source, book, occupied):
    index = fitted["index"]
    seed = ANCHORS[mode] + 8 * index
    pools, phases = literal_key(source["widths"], seed + 1)
    assert (pools, phases) == (held["pools"], held["starts"])
    renamer = Random(seed + 4)
    shuffler = Random(seed + 5)
    origin = Random(seed)
    quotas = quota_check(source["widths"], origin) if mode == "flat" else None
    weighted = Random(seed + 2)
    duplicate_rejections = 0
    for j, length in enumerate(LENGTHS):
        if mode == "english":
            ends = list(accumulate(len(r) - length + 1 for r in book[16:]))
            for tries in range(1, 10_001):
                key = origin.randrange(ends[-1])
                local = bisect_right(ends, key)
                start = key - (ends[local - 1] if local else 0)
                bases = set(range(start, start + length))
                if not bases.intersection(occupied.get(local + 16, set())):
                    break
            else:
                raise AssertionError("independent window proposal cap")
            r = local + 16
            occupied.setdefault(r, set()).update(bases)
            text = book[r][start:start + length]
            assert held["coordinates"][j]["window"] == [r, start, start + length]
            assert held["coordinates"][j]["window_draws"] == tries
        else:
            shape = next(quotas)
            assert shape == held["quotas"][j]
            text = weighted_replay(shape, source["transition"], weighted)
        regular = deck_emit(text, pools, phases)
        perm = renamer.sample(range(83), 83)
        clock = deck_emit(text, pools, phases, clock=True)
        for tries in range(1, 10_001):
            shuffled = sorted(regular)
            shuffler.shuffle(shuffled)
            if all(a != b for a, b in pairwise(shuffled)):
                break
        else:
            raise AssertionError("independent shuffle proposal cap")
        recorded = held["coordinates"][j]["shuffle_draws"] if mode == "english" else held["shuffle_draws"][j]
        assert tries == recorded
        duplicate_rejections += tries - 1
        for arm, expected in zip(ARMS, (regular, [perm[x] for x in regular], clock, shuffled), strict=True):
            actual = fitted["arms"][arm][j] if j < 5 else held["arms"][arm][j - 5]
            assert actual == expected
            wanted_key = [[perm[g] for g in p] for p in pools] if arm == "renamed" else pools
            assert held["truth"][arm][j] == wanted_key
    return duplicate_rejections


def replay_fit(bodies, cal, choices):
    literal = [literal_features(row) for row in bodies]
    odds = {k: [log(b / a) for a, b in zip(*cal[k])]
            for k in ("marginal", "gap", "intensity")}
    rate = log(cal["mean_events"][1] / cal["mean_events"][0])
    terms = {}
    total_counts = sum(h for h, _ in literal)
    for k in OBJECTIVES:
        if k == "marginal":
            values = [fsum(odds["marginal"][m[j]] for _, m in literal) for j in range(len(PAIRS))]
        elif k == "rate":
            values = [int(x) * rate for x in total_counts.sum(axis=1)]
        else:
            distribution = odds["gap" if k == "gap" else "intensity"]
            values = [fsum(int(n) * p for n, p in zip(h, distribution)) for h in total_counts]
        groups = choices[k]["groups"]
        assert sorted(map(len, groups)) == [3] * 25 + [4, 4]
        assert sorted(g for b in groups for g in b) == list(range(83))
        assert choices[k]["score"] == objective(groups, dict(zip(PAIRS, [round(v * SCALE) for v in values])))
        terms[k] = group_edges(groups)
    return terms


def held_audit(bodies, truths, predicted, grade, cal):
    counts = {k: Counter() for k in grade}
    losses = {k: [] for k in grade}
    events = 0
    for body, truth in zip(bodies, truths, strict=True):
        known = group_edges(truth)
        expected = {**predicted, "oracle": known, "all_different": set()}
        projection, _ = literal_features(body)
        events += int(projection.sum())
        for model, within in expected.items():
            counts[model]["tp"] += len(within & known)
            mask = np.array([pair in within for pair in PAIRS])
            law = cal["intensity"]
            rates = [[p * (len(body) - g) for g, p in enumerate(law[s], 1)] for s in range(2)]
            for s in (False, True):
                number = int(np.sum(mask == s))
                histogram = projection[mask == s].sum(axis=0).tolist()
                losses[model].append(fsum(number * p - t * log(p) for t, p in zip(histogram, rates[int(s)])))
    for k, counter in counts.items():
        total = fsum(losses[k])
        assert isclose(total, grade[k]["loss"], abs_tol=1e-10)
        assert isclose(total / (len(bodies) * len(PAIRS)), grade[k]["per_pair_loss"], abs_tol=1e-12)
        assert grade[k]["opposite_events"] == events
        assert counter["tp"] == grade[k]["tp"] and counter["tp"] / 348 == grade[k]["f1"]
    return events


def compare_decisions(result):
    for obj, ref in (("rate", "marginal"), ("joint", "rate")):
        values = {}
        for arm in ARMS:
            records = [r["metrics"][arm] for r in result["rows"] if r["status"] == "complete"]
            chosen = [r[obj]["f1"] for r in records]
            baseline = [r[ref]["f1"] for r in records]
            wins = [r[obj]["per_pair_loss"] < r[ref]["per_pair_loss"] for r in records]
            values[arm] = {"n": len(records), "f1_difference": median(chosen) - median(baseline),
                           "lower_loss": sum(wins),
                           "flags": sum((a - b) >= .10 and w for a, b, w in zip(chosen, baseline, wins))}
            assert all(result["summary"][obj]["summary"][arm][k] == v for k, v in values[arm].items())
        s = values["visit"]
        assert result["summary"][obj]["passed"] == (
            all(x["n"] == 24 for x in values.values()) and s["f1_difference"] >= .10 and s["lower_loss"] >= 18
            and all(s["flags"] <= 2 for k, s in values.items() if k != "visit")
        )


def analyze():
    began = utc()
    cpu_begin = process_time()
    occupied = {}
    for rune, first, last in window_exclusions():
        occupied.setdefault(rune, set()).update(range(first, last))
    results = {}
    for mode in ANCHORS:
        cal, source = frozen_probabilities(mode)
        draw_file, train_file, hold_file, fit_file, grade_file = phase_files(mode)
        stored = load(draw_file)["model"]
        assert all(np.allclose(cal[k], stored[k], rtol=0, atol=1e-15) for k in cal)
        book = source_runes() if mode == "english" else None
        fit = load(fit_file)
        result = load(grade_file)
        gaps = rejections = 0
        for train, held, chosen, grade in zip(load(train_file), load(hold_file), fit["fits"],
                                              result["rows"], strict=True):
            assert train["index"] == held["index"] == chosen["index"] == grade["index"]
            rejections += replay_packet(mode, train, held, source, book, occupied)
            if chosen["status"] != "complete":
                continue
            for arm in ARMS:
                predictions = replay_fit(train["arms"][arm], cal, chosen["selection"][arm])
                gaps += held_audit(held["arms"][arm], held["truth"][arm][5:], predictions,
                                  grade["metrics"][arm], cal)
        compare_decisions(result)
        results[mode] = {"held_gaps_checked": gaps, "shuffled_source_rejections": rejections,
                         "fit_sha256": sha(fit_file), "grade_sha256": sha(grade_file)}
    save(RESULTS / "incidence_audit.json", {"utc_started": began, "utc_finished": utc(),
                                            "cpu_seconds": process_time() - cpu_begin, "replay": results})
    print(results, flush=True)


if __name__ == "__main__":
    analyze()
