"""One occurrence per label makes a full-inventory timing-only positive control."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb, fsum, isclose
from random import Random
from statistics import median

import numpy as np

from opportunity import Opportunities
from replay import group_edges, literal_key
from study import BULK, FRAME, LEFT, MODES, N, PAIRS, RESULTS, RIGHT, SCALE, WIDTHS
from study import key_for, load, native, save, sha, total_cpu, utc
from audit import literal_features


ARMS = ("slipped", "panel", "multiset")
TRAIN, HELD = (BULK / f"timing_only_{name}.json" for name in ("train", "held"))


def probabilities(replay=False):
    def position_law(n):
        distances = Counter(min(32, b - a) for a, b in combinations(range(n), 2))
        return [Fraction(distances[g], comb(n, 2)) for g in range(1, 33)]

    if replay:
        q = position_law(N)
        laws = [position_law(n) for n in (3, 4)]
    else:
        histogram = Opportunities(N).bins(N, 1, 1)
        q = [Fraction(h, sum(histogram)) for h in histogram]
        laws = [[Fraction(max(0, n - g), comb(n, 2)) for g in range(1, 33)] for n in (3, 4)]
    same = [(Fraction(31, 32) * (75 * p + 12 * r) / 87 + u / 32)
            for u, p, r in zip(q, *laws, strict=True)]
    assert sum(q) == sum(same) == 1
    return q, same


def packet(index, replay=False):
    base = 36760000 + 8 * index
    pools, _ = (literal_key if replay else key_for)(WIDTHS, base)
    plant, relabel, null = map(Random, (base + 1, base + 2, base + 3))
    panels = {k: [] for k in ARMS}
    truth = {k: [] for k in ARMS}
    for _ in range(9):
        ranks = plant.sample(range(27), 27)
        orders = [plant.sample(pools[j], len(pools[j])) for j in ranks]
        body = sum(orders, []) if replay else [g for pool in orders for g in pool]
        permutation = relabel.sample(range(N), N)
        for arm, tape in zip(ARMS, (body, [permutation[g] for g in body], null.sample(range(N), N)), strict=True):
            assert sorted(tape) == list(range(N))
            panels[arm].append(tape)
            truth[arm].append([[permutation[g] for g in p] for p in pools] if arm == "panel" else pools)
    return ({"index": index, "marker": FRAME, "seed": base + 4, "bodies": {k: p[:5] for k, p in panels.items()}},
            {"index": index, "marker": FRAME, "bodies": {k: p[5:] for k, p in panels.items()}, "truth": truth})


def gap_bins(body):
    positions = np.argsort(body)
    return np.minimum(32, np.abs(positions[LEFT] - positions[RIGHT])) - 1


def fit(train, log_ratio):
    start = total_cpu()
    weights = {k: np.rint(SCALE * sum(log_ratio[gap_bins(b)] for b in bodies)).astype(np.int64)
               for k, bodies in train["bodies"].items()}
    per_fit = max(0, 30 - total_cpu() + start) / (len(ARMS) * len(MODES))
    result = {}
    for arm, w in weights.items():
        result[arm] = {}
        for mode, score in zip(MODES, (np.zeros(len(PAIRS), dtype=np.int64), w), strict=True):
            remaining = min(per_fit, 30 - total_cpu() + start)
            result[arm][mode] = native(score, train["seed"], remaining) if remaining > 0 else {"status": "capped"}
    elapsed = total_cpu() - start
    complete = elapsed < 30 and all(c["status"] == "complete" for row in result.values() for c in row.values())
    return {"index": train["index"], "status": "complete" if complete else "capped", "picks": result,
            "cpu_seconds": elapsed, "common_cap": per_fit}


def evaluate_train(train, held, fit, probabilities_exact):
    # Independent route uses literal projections and integer receipts.
    assert (train, held) == packet(train["index"], replay=True)
    q, same = (np.array(p, dtype=np.float64) for p in probabilities_exact)
    log_ratio = np.log(same / q)
    loss_q, loss_same = -np.log(q), -np.log(same)
    result = {"index": fit["index"], "status": fit["status"], "arms": {}}
    if fit["status"] != "complete":
        return result
    for arm in ARMS:
        train_gaps = []
        for body in train["bodies"][arm]:
            hist, counts, equal = literal_features(body, with_equal=True)
            assert np.all(counts == 2) and np.all(hist.sum(axis=1) == 1) and not equal.any()
            indices = np.argmax(hist, axis=1)
            assert np.array_equal(indices, gap_bins(body))
            train_gaps.append(indices)
        truth_fit = group_edges(held["truth"][arm][0])
        consistent = {edge for j, edge in enumerate(PAIRS) if all(g[j] < 3 for g in train_gaps)}
        row = {"spurious_short_edges": len(consistent - truth_fit), "models": {}}
        scoring = []
        for body, key in zip(held["bodies"][arm], held["truth"][arm][5:], strict=True):
            hist, _ = literal_features(body)
            bins = np.argmax(hist, axis=1)
            assert np.all(hist.sum(axis=1) == 1) and np.array_equal(bins, gap_bins(body))
            scoring.append((group_edges(key), bins))
        for mode in MODES:
            choice = fit["picks"][arm][mode]
            roster = choice["groups"]
            assert sorted(map(len, roster)) == list(WIDTHS)
            assert sorted(g for b in roster for g in b) == list(range(N))
            picked = group_edges(roster)
            weights = np.rint(SCALE * sum(log_ratio[g] for g in train_gaps)).astype(np.int64)
            checked_score = sum(w for p, w in zip(PAIRS, weights, strict=True) if p in picked) if mode == "timing" else 0
            assert checked_score == choice["score"]
            hit_count = sum(len(picked & key) for key, _ in scoring)
            total = fsum(loss_same[g] if p in picked else loss_q[g]
                         for _, gaps in scoring for p, g in zip(PAIRS, gaps, strict=True))
            vector_total = fsum(float(np.where([p in picked for p in PAIRS], loss_same[g], loss_q[g]).sum()) for _, g in scoring)
            assert isclose(total, vector_total, rel_tol=1e-12)
            row["models"][mode] = {"tp": hit_count, "f1": hit_count / 348, "loss": total / (4 * len(PAIRS))}
        result["arms"][arm] = row
    return result


def summarize(rows):
    result = {}
    for arm in ARMS:
        data = [r["arms"][arm] for r in rows if r["status"] == "complete"]
        if not data:
            result[arm] = {"complete": 0}
            continue
        stats = [r["models"] for r in data]
        f1 = {k: median(r[k]["f1"] for r in stats) for k in MODES}
        wins = [r for r in stats if r["timing"]["loss"] < r["order"]["loss"]]
        result[arm] = {"complete": len(stats), "median_f1": f1, "gain": f1["timing"] - f1["order"],
                       "loss_wins": len(wins), "flags": sum(r["timing"]["tp"] - r["order"]["tp"] >= 35 for r in wins),
                       "max_spurious_short_edges": max(r["spurious_short_edges"] for r in data)}
    passed = (all(a["complete"] == 24 for a in result.values()) and result["slipped"]["gain"] >= .10
              and result["slipped"]["loss_wins"] >= 18 and all(result[a]["flags"] <= 2 for a in ARMS[1:]))
    return {"arms": result, "positive_control_passed": passed}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("draw", "fit", "grade"))
    phase = parser.parse_args().phase
    started, cpu = utc(), total_cpu()
    receipt = RESULTS / "timing_only_draw.json"
    selection = RESULTS / "timing_only_selection.json"
    q, p = probabilities()
    assert (q, p) == probabilities(replay=True)
    if phase == "draw":
        train, held = zip(*(packet(i) for i in range(24)), strict=True)
        save(TRAIN, train)
        save(HELD, held)
        path, out = receipt, {"training_sha256": sha(TRAIN), "held_sha256": sha(HELD),
                              "q": list(map(str, q)), "same": list(map(str, p))}
    elif phase == "fit":
        pins = load(receipt)
        assert pins["training_sha256"] == sha(TRAIN)
        log_ratio = np.log(np.array(p, dtype=float) / np.array(q, dtype=float))
        path, out = selection, {"draw_sha256": sha(receipt), "tickets": [fit(t, log_ratio) for t in load(TRAIN)]}
    else:
        pins = load(receipt)
        assert (pins["training_sha256"], pins["held_sha256"]) == (sha(TRAIN), sha(HELD))
        assert load(selection)["draw_sha256"] == sha(receipt)
        rows = [evaluate_train(t, h, s, (q, p)) for t, h, s in zip(load(TRAIN), load(HELD), load(selection)["tickets"], strict=True)]
        path = RESULTS / "timing_only_grade.json"
        out = {"selection_sha256": sha(selection), "rows": rows, "summary": summarize(rows)}
    save(path, {"utc_started": started, "utc_finished": utc(), "cpu_seconds": total_cpu() - cpu, **out})
    print(path.name, round(total_cpu() - cpu, 4), flush=True)


if __name__ == "__main__":
    main()
