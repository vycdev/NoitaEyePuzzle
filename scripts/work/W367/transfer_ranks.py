"""Transfer order-matched timing ranks from the first five panels to the held four."""

from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from collections import defaultdict
from math import fsum

import numpy as np

from matched_pairs import summary
from projected_order import ALL_ARMS, parameter_banks, prediction
from projected_replay import independent_predictions
from replay import group_edges, literal, train_bank
from study import BULK, PAIRS, RESULTS, SCALE, forecast_features, load, pair_counts
from study import same_pairs, save, sha, total_cpu, utc


SEALED = BULK / "transfer_ranks.npz"


def signature(body, independent=False):
    if independent:
        _, _, kinds, pairs = literal(body)
    else:
        _, kinds, _ = forecast_features(body)
        pairs = zip(*pair_counts(body), strict=True)
    active = np.flatnonzero(kinds[:, 1])
    keys = [(int(a), int(b), int(k[0])) for (a, b), k in zip(pairs, kinds, strict=True)]
    return keys, active


def panel_ranks(active, keys, values, independent):
    groups = defaultdict(list)
    for j in active:
        groups[keys[j]].append(j)
    ranks = np.zeros(len(PAIRS))
    for group in groups.values():
        scores = values[group]
        if independent:
            ordered = sorted(int(w) for w in scores)
            for j in group:
                w = int(values[j])
                ranks[j] = (bisect_left(ordered, w) + bisect_right(ordered, w)) / (2 * len(ordered))
        else:
            _, members, counts = np.unique(scores, return_inverse=True, return_counts=True)
            top = np.cumsum(counts)
            ranks[group] = ((2 * top - counts) / (2 * len(group)))[members]
    return ranks


def fitted_ranks(bodies, banks, literal_bank, seen):
    cumulative = np.zeros(len(PAIRS))
    support = np.zeros(len(PAIRS), dtype=np.int32)
    bank, tilts = banks
    for body in bodies:
        keys, active = signature(body)
        assert len(body) > 0
        _, gain, _, _ = prediction(body, bank, tilts)
        values = np.rint(SCALE * gain).astype(np.int64)
        ranks = panel_ranks(active, keys, values, independent=False)
        checked_keys, checked_active = signature(body, independent=True)
        assert keys == checked_keys and np.array_equal(active, checked_active)
        _, diff, same, _ = independent_predictions(body, literal_bank, tilts, seen)
        independent_weights = np.rint(SCALE * (diff - same)).astype(np.int64)
        check = panel_ranks(checked_active, checked_keys, independent_weights, independent=True)
        assert np.array_equal(check, ranks)
        cumulative += ranks
        support[active] += 1
    means = np.divide(cumulative, support, out=np.full(len(PAIRS), .5), where=support > 0)
    return np.column_stack((np.rint(means * SCALE).astype(np.int32), support))


def fit(training, bank, cals):
    seen = set()
    results = {}
    for lang, packets in training.items():
        literal_bank = train_bank(cals[lang])
        results[lang] = np.stack([np.stack([fitted_ranks(ticket["bodies"][arm], bank[lang], literal_bank, seen)
                                           for arm in ALL_ARMS]) for ticket in packets])
    with SEALED.open("xb") as file:
        np.savez(file, **results)
    return {"sealed_ranks_sha256": sha(SEALED), "length_by_language": {k: v.shape for k, v in results.items()},
            "exact_opportunity_rows_verified": len(seen)}


def match_hold(body, roster, frozen):
    keys, active = signature(body)
    values, support = frozen.T
    eligible = [int(j) for j in active if support[j]]
    true = same_pairs(roster)
    ranks_by_cells = defaultdict(list)
    for j in eligible:
        if not true[j]:
            ranks_by_cells[*keys[j], int(support[j])].append(int(values[j]))
    for ranks in ranks_by_cells.values():
        ranks.sort()
    result = []
    for j in eligible:
        if true[j] and (scores := ranks_by_cells.get((*keys[j], int(support[j])))):
            score = int(values[j])
            points = bisect_left(scores, score) + bisect_right(scores, score)
            result.append((j, points, len(scores)))
    # Literal projections for the held signatures, with unsorted pair comparisons.
    independent_signature, observed = signature(body, independent=True)
    assert independent_signature == keys and np.array_equal(active, observed)
    expected = group_edges(roster)
    admitted = [int(j) for j in observed if support[j]]
    rivals = [(independent_signature[j], int(support[j]), int(values[j])) for j in admitted if PAIRS[j] not in expected]
    second = []
    for j in admitted:
        if PAIRS[j] not in expected:
            continue
        pool = [score for flags, n, score in rivals if flags == independent_signature[j] and n == support[j]]
        if pool:
            wins = sum(2 * (values[j] > x) + (values[j] == x) for x in pool)
            second.append((j, int(wins), len(pool)))
    assert second == result
    return [(points / (2 * cases), cases) for _, points, cases in result]


def grade(held, ranks):
    results = {}
    for lang, packets in held.items():
        rows = []
        for ticket in packets:
            arms = {}
            for j, arm in enumerate(ALL_ARMS):
                tracked = []
                for body, truth in zip(ticket["bodies"][arm], ticket["truth"][arm][5:], strict=True):
                    tracked.extend(match_hold(body, truth, ranks[lang][ticket["index"], j]))
                arms[arm] = {"percentile": fsum(x for x, _ in tracked) / len(tracked) if tracked else None,
                             "coverage": len(tracked) / 348, "eligible": len(tracked),
                             "comparisons": sum(n for _, n in tracked)}
            rows.append({"index": ticket["index"], "arms": arms})
        results[lang] = {"rows": rows, "summary": summary(rows)}
    return results


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("fit", "grade"))
    phase = parser.parse_args().phase
    started, cpu = utc(), total_cpu()
    files = load(RESULTS / "projected_draw.json")["commitments"]
    receipts = RESULTS / "transfer_rank_fit.json"
    if phase == "fit":
        training = BULK / "projected_training.json"
        residual = RESULTS / "projected_calibration.json"
        original = RESULTS / "calibration.json"
        assert sha(training) == files[training.name] and sha(residual) == files[residual.name]
        assert sha(original) == load(RESULTS / "draw.json")["commitments"][original.name]
        cals = load(original)
        banks = parameter_banks(cals, load(residual))
        payload = fit(load(training), banks, cals)
        payload.update({"train_sha256": sha(training), "calibration_sha256": sha(residual)})
        path = receipts
    else:
        held = BULK / "projected_held.json"
        assert sha(held) == files[held.name]
        fitted = load(receipts)
        assert fitted["sealed_ranks_sha256"] == sha(SEALED)
        assert fitted["train_sha256"] == files["projected_training.json"]
        with np.load(SEALED, allow_pickle=False) as ranks:
            results = grade(load(held), {key: ranks[key] for key in ranks.files})
        payload = {"fit_sha256": sha(receipts), "held_sha256": sha(held), "languages": results}
        path = RESULTS / "transfer_rank_grade.json"
    save(path, {"utc_started": started, "utc_finished": utc(), "cpu_seconds": total_cpu() - cpu, **payload})
    print(path.name, round(total_cpu() - cpu, 4), flush=True)


if __name__ == "__main__":
    main()
