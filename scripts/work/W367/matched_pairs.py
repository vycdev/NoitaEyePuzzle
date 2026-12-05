"""Measure held timing discrimination among count-and-order matched pairs."""

from bisect import bisect_left, bisect_right
from collections import defaultdict
from math import fsum
from statistics import median

import numpy as np

from projected_order import ALL_ARMS, parameter_banks, prediction
from projected_replay import independent_predictions
from replay import group_edges, literal, train_bank
from study import BULK, PACKETS, PAIRS, RESULTS, SCALE, forecast_features, load, pair_counts
from study import same_pairs, save, sha, total_cpu, utc


def match(body, roster, bank, multipliers):
    _, kinds, _ = forecast_features(body)
    small, large = pair_counts(body)
    _, timing, _, _ = prediction(body, bank, multipliers)
    values = np.rint(SCALE * timing).astype(np.int64)
    true = same_pairs(roster)
    hist = defaultdict(list)
    focal = []
    for j in np.flatnonzero(kinds[:, 1]):
        key = (int(small[j]), int(large[j]), int(kinds[j, 0]))
        if true[j]:
            focal.append((j, key))
        else:
            hist[key].append(int(values[j]))
    for scores in hist.values():
        scores.sort()
    relative = []
    for j, key in focal:
        if rivals := hist.get(key):
            wins = bisect_left(rivals, int(values[j]))
            no_losses = bisect_right(rivals, int(values[j]))
            relative.append((j, wins + no_losses, len(rivals)))
    return relative


def independent_match(body, truth, bank, multipliers, seen):
    _, _, kinds, exact_counts = literal(body)
    _, nll_diff, nll_same, _ = independent_predictions(body, bank, multipliers, seen)
    weights = np.rint(SCALE * (nll_diff - nll_same)).astype(np.int64)
    keys = [(a, b, int(same)) for (a, b), (same, _) in zip(exact_counts, kinds, strict=True)]
    actual = group_edges(truth)
    rivals = [(key, int(w)) for key, w, p, k in zip(keys, weights, PAIRS, kinds, strict=True)
              if p not in actual and k[1]]
    result = []
    for j, (pair, key, w, k) in enumerate(zip(PAIRS, keys, weights, kinds, strict=True)):
        if pair not in actual or k[1] == 0:
            continue
        compatible = [z for r, z in rivals if key == r]
        if compatible:
            points = sum(2 * (w > z) + (w == z) for z in compatible)
            result.append((j, int(points), len(compatible)))
    return result


def summary(rows):
    arms = {}
    for arm in ALL_ARMS:
        data = [r["arms"][arm] for r in rows]
        auc = [r["percentile"] for r in data if r["percentile"] is not None]
        arms[arm] = {"n": len(data), "with_matches": len(auc),
                     "median_percentile": median(auc) if auc else None,
                     "median_coverage": median(r["coverage"] for r in data),
                     "above_chance": sum(v > .50 for v in auc),
                     "covered_and_above_point55": sum(r["percentile"] is not None and r["percentile"] >= .55
                                                      and r["coverage"] >= 1 / 3 for r in data),
                     "true_edges_with_matches": sum(r["eligible"] for r in data),
                     "exact_matched_comparisons": sum(r["comparisons"] for r in data)}
    plant = arms["slipped"]
    passed = (plant["with_matches"] == PACKETS and plant["median_percentile"] >= .55
              and plant["median_coverage"] >= 1 / 3 and plant["above_chance"] >= 18
              and all(arms[k]["covered_and_above_point55"] <= 2 for k in ("panel", "clock", "multiset")))
    return {"arms": arms, "qualifying_association": passed}


def main():
    started, cpu = utc(), total_cpu()
    draw = load(RESULTS / "projected_draw.json")["commitments"]
    held_file = BULK / "projected_held.json"
    residual_file = RESULTS / "projected_calibration.json"
    assert all(sha(p) == draw[p.name] for p in (held_file, residual_file))
    cal = load(RESULTS / "calibration.json")
    assert sha(RESULTS / "calibration.json") == load(RESULTS / "draw.json")["commitments"]["calibration.json"]
    banks = parameter_banks(cal, load(residual_file))
    seen = set()
    output = {}
    for language, packets in load(held_file).items():
        rows = []
        for ticket in packets:
            arms = {}
            for arm in ALL_ARMS:
                tracked = []
                for body, truth in zip(ticket["bodies"][arm], ticket["truth"][arm][5:], strict=True):
                    bank, tilts = banks[language]
                    main_result = match(body, truth, bank, tilts)
                    assert main_result == independent_match(body, truth, train_bank(cal[language]), tilts, seen)
                    tracked.extend(main_result)
                ranks = [points / (2 * comparisons) for _, points, comparisons in tracked]
                arms[arm] = {"percentile": fsum(ranks) / len(ranks) if ranks else None,
                             "coverage": len(ranks) / 348, "eligible": len(ranks),
                             "comparisons": sum(n for _, _, n in tracked)}
            rows.append({"index": ticket["index"], "arms": arms})
        output[language] = {"rows": rows, "summary": summary(rows)}
    save(RESULTS / "matched_pairs.json", {"utc_started": started, "utc_finished": utc(), "cpu_seconds": total_cpu() - cpu,
                                        "held_sha256": draw[held_file.name], "residual_sha256": draw[residual_file.name],
                                        "exact_conditional_rows_checked": len(seen), "languages": output})
    print({k: v["summary"] for k, v in output.items()}, flush=True)


if __name__ == "__main__":
    main()
