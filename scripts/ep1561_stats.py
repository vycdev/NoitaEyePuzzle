"""Exact small-panel rank tests and fixed ciphertext percentile summaries."""
from bisect import bisect_left, bisect_right
from itertools import combinations
import csv
import math
from pathlib import Path

from ep1561_run import OUT, checkpoint, read
from ep1561_features import CIPHER_FEATURES


def centered_ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    ranks = [0] * len(order)
    start = 0
    while start < len(order):
        stop = start + 1
        while stop < len(order) and values[order[stop]] == values[order[start]]:
            stop += 1
        for i in order[start:stop]:
            ranks[i] = start + stop - len(order)
        start = stop
    return ranks


def rank_test(values, positive):
    n, k = len(values), sum(positive)
    ranks = centered_ranks(values)
    if not 0 < k < n or not any(ranks):
        return None
    dot = sum(r for r, y in zip(ranks, positive, strict=True) if y)
    denominator = math.sqrt(sum(r*r for r in ranks) * k * (n-k) / n)
    null = [abs(sum(ranks[i] for i in indices)) for indices in combinations(range(n), k)]
    counts = {value: sum(a >= value for a in null) for value in set(null)}
    critical = min((value for value, count in counts.items() if count <= .05 * len(null)), default=None)
    return dict(n=n, positives=k, rho=dot/denominator, p=counts[abs(dot)]/len(null),
                numerator=counts[abs(dot)], denominator=len(null),
                max_abs_rho=max(null)/denominator, min_p=min(counts.values())/len(null),
                critical_abs_rho=None if critical is None else critical/denominator)


def score_predictions(ys, pred):
    n = len(ys)
    if not n:
        return dict(n=0)
    k = sum(ys)
    hit = sum(a == b for a, b in zip(ys, pred, strict=True))
    rates = [sum(a == b == label for a, b in zip(ys, pred, strict=True))/ys.count(label)
             for label in (False, True) if label in ys]
    return dict(n=n, positives=k, correct=hit, accuracy=hit/n, majority_accuracy=max(n-k,k)/n,
                balanced_accuracy=sum(rates)/2 if len(rates) == 2 else None)


def fitted_cut(values, positive, rho):
    sign = 1 if rho >= 0 else -1
    grid = sorted(set(values))
    candidates = [grid[0]-1] + [(a + b)/2 for a, b in zip(grid, grid[1:])] + [grid[-1]+1]
    ranks = []
    for cut in candidates:
        predictions = [sign * (x-cut) > 0 for x in values]
        ranks.append(score_predictions(positive, predictions)["balanced_accuracy"])
    maxima = [value for value, score in zip(candidates, ranks, strict=True) if score == max(ranks)]
    return dict(cut=maxima[(len(maxima)-1)//2], positive_side="higher" if sign == 1 else "lower",
                balanced_accuracy=max(ranks))


def leave_one_out(rows, feature, name):
    folds = {}
    for cohort in ("1544", "1554", "1558"):
        training = [r for r in rows if r["cohort"] != cohort]
        held = [r for r in rows if r["cohort"] == cohort]
        values = [r["features"][feature] for r in training]
        labels = [r[name] for r in training]
        test = rank_test(values, labels)
        if not test:
            folds[cohort] = dict(training_n=len(training), held_n=len(held), status="constant training column or outcome")
            continue
        selector = fitted_cut(values, labels, test["rho"])
        sign = 1 if selector["positive_side"] == "higher" else -1
        prediction = [sign * (r["features"][feature] - selector["cut"]) > 0 for r in held]
        grade = score_predictions([r[name] for r in held], prediction)
        folds[cohort] = dict(training=test, rule=selector, heldout=grade,
                             training_above_effect_bar=abs(test["rho"]) > .60)
    return folds


def one_outcome(rows, name):
    n = len(rows)
    k = sum(r[name] for r in rows)
    reference = rank_test(list(range(n)), [True]*k + [False]*(n-k))
    results, dropped = {}, {}
    keys = sorted({f for r in rows for f in r["features"]})
    for feature in keys:
        usable = [r for r in rows if r["features"].get(feature) is not None]
        values = [r["features"][feature] for r in usable]
        labels = [r[name] for r in usable]
        if len(set(values)) < 2:
            dropped[feature] = "constant or empty"
            continue
        test = rank_test(values, labels)
        if not test:
            dropped[feature] = "one outcome after missing values removed"
            continue
        cut = fitted_cut(values, labels, test["rho"]) if abs(test["rho"]) > .60 and test["p"] <= .05 else None
        results[feature] = dict(**test, separator=bool(cut), full_sample_cut=cut,
                                leave_one_cohort_out=leave_one_out(usable, feature, name))
    previous = 0
    for i, item in enumerate(sorted(results.values(), key=lambda r: r["p"])):
        previous = item["holm_p"] = min(1., max(previous, item["p"] * (len(results)-i)))
    return dict(n=n, positives=k, untied_rank_reference=reference, tested=results, dropped=dropped)


def stage3():
    checkpoint("STAGE3_START", status="RUNNING")
    stage2 = read(OUT / "STAGE2.json")
    assert stage2["status"] == "COMPLETE"
    features = {(r["cohort"], r["tag"]): r["features"] for r in stage2["rows"]}
    new = read(OUT / "STAGE1.json")["runs"]
    panel = []
    for plant in read(OUT / "STAGE0_INVENTORY.json")["plants"]:
        cohort, tag = plant["cohort"], plant["tag"]
        if (cohort, tag) not in features:
            continue
        if cohort == "1558":
            result = new.get(tag)
            if not result or not result["evaluable"]:
                continue
            found, c1, arm = result["certificates"] > 0, result["C1_correct"], "1558 background"
            count, status = result["certificates"], result["status"]
        else:
            arm = "1544 main untied" if cohort == "1544" else "1557 background"
            row = next(r for r in plant["historical_decodes"] if r["arm"] == arm)
            found, c1 = row["certificate_found"], row["C1_correct"]
            count, status = row["legal_texts"], row["status"]
        panel.append(dict(cohort=cohort, tag=tag, source=plant["book"]["title"], arm=arm,
                          status=status, legal_texts=count, C1_correct=c1, certificate=found,
                          read_98=c1 is not None and c1 >= 1007, features=features[cohort, tag]))

    wall = one_outcome(panel, "certificate")
    ambiguity = one_outcome([r for r in panel if r["certificate"]], "read_98")
    fields = ("cohort", "tag", "source", "arm", "status", "legal_texts", "C1_correct", "certificate", "read_98")
    names = sorted({f for row in panel for f in row["features"]})
    with (OUT / "PLANTS.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=[*fields, *names], lineterminator="\n")
        writer.writeheader()
        for row in panel:
            writer.writerow({k: row[k] for k in fields} | row["features"])
    checkpoint("STAGE3", status="COMPLETE", panel=panel, wall=wall, ambiguity=ambiguity)


def empirical_percentile(ordered, value):
    return 100 * (bisect_left(ordered, value) + bisect_right(ordered, value)) / (2 * len(ordered))


def quantile(ordered, probability):
    index = (len(ordered)-1)*probability
    lo, hi = math.floor(index), math.ceil(index)
    return ordered[lo] + (index-lo)*(ordered[hi]-ordered[lo])


def percentile_table(eye, census, analysis):
    rows = {}
    for key in CIPHER_FEATURES:
        value = eye[key]
        arms = {}
        for size, draws in census.items():
            ordered = sorted(r["features"][key] for r in draws if key in r["features"])
            if not ordered:
                arms[size] = dict(n=0)
                continue
            lo, hi = (quantile(ordered, p) for p in (.025, .975))
            arms[size] = dict(n=len(ordered), percentile=empirical_percentile(ordered, value),
                              central95=[lo, hi], min=ordered[0], max=ordered[-1],
                              below=bisect_left(ordered, value),
                              equal=bisect_right(ordered, value)-bisect_left(ordered, value),
                              outside=value < lo or value > hi)
            if key not in ("same_glyph_returns", "glyph_flatness"):
                complete = sorted(r["features"][key] for r in draws if key in r["features"]
                                  and r["details"]["repair_status"] == "COMPLETE")
                arms[size]["complete_repair_count"] = len(complete)
                if complete:
                    arms[size]["complete_repair_percentile"] = empirical_percentile(complete, value)
        hints = {}
        for label in ("wall", "ambiguity"):
            result = analysis[label]["tested"].get(key)
            if result and result["separator"]:
                rule = result["full_sample_cut"]
                positive = value > rule["cut"] if rule["positive_side"] == "higher" else value < rule["cut"]
                hints[label] = "certificate" if label == "wall" and positive else (
                    "wall" if label == "wall" else "read" if positive else "unread among certificate holders")
        rows[key] = dict(eye=value, controls=arms, eye_fact=arms[83].get("n") == 40 and arms[83]["outside"],
                         hints=hints)
    return rows


if __name__ == "__main__":
    stage3()
