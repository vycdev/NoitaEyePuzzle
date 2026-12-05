"""Regenerate balanced W327 sources and score their literal pair projections."""

from bisect import bisect_right
from collections import Counter
import hashlib
from itertools import accumulate, pairwise
from math import fsum, isclose, log
from random import Random
from statistics import median
from time import process_time

import numpy as np

from audit import deck_emit, group_edges, literal_features, literal_key, objective, source_runes, training_weights
from bench import ALPHABET, BULK, ENGLISH, LENGTHS, OBJECTIVES, PAIRS, RESULTS, features, load, save, sha, utc
from flat import ARMS, CALIBRATION_PACKETS, TEST_ANCHOR, TRAIN_ANCHOR


def source_check(cal):
    assert cal["source_sha256"] == sha(ENGLISH)
    verse = source_runes()[:16]
    assert cal["source_counts"] == dict(Counter(c for r in verse for c in r))
    alphabet = {x: i for i, x in enumerate(ALPHABET)}
    counts = np.zeros(27, dtype=np.int64)
    transitions = np.zeros((27, 27), dtype=np.int64)
    for r in verse:
        positions = [alphabet[c] for c in r]
        counts += np.bincount(positions, minlength=27)
        for t in range(1, len(positions)):
            transitions[positions[t - 1], positions[t]] += 1
    reference = np.maximum(1, 10**6 * (transitions + 1) // (counts[None, :] + 27))
    order = sorted(range(27), key=lambda x: (-counts[x], x))
    assert cal["widths"] == [4 if x in order[:2] else 3 for x in range(27)]
    assert reference.tolist() == cal["transition"]


def quota_check(widths, rng):
    slots = {m: [i for i, w in enumerate(widths) if w == m] for m in (3, 4)}
    extras = Counter()
    for j, length in enumerate(LENGTHS):
        if j == 5:
            extras.clear()
        combinations = [(a, b) for a in range(26) for b in range(3) if 83 + 3 * a + 4 * b == length]
        assert len(combinations) == 1
        additional = set()
        for width, n in zip((3, 4), combinations[0]):
            order = slots[width].copy()
            rng.shuffle(order)
            rank = dict(zip(order, range(len(order))))
            chosen = sorted(slots[width], key=lambda x: (extras[x], rank[x]))[:n]
            additional.update(chosen)
            extras.update(chosen)
        yield [w * (1 + (i in additional)) for i, w in enumerate(widths)]


def weighted_replay(quotas, model, rng):
    supply = dict(zip(range(27), quotas))
    glyphs = []
    previous = None
    for _ in range(sum(quotas)):
        bias = ([1] * 27 if previous is None else model[previous])
        positions = list(accumulate(supply[i] * bias[i] for i in range(27)))
        previous = bisect_right(positions, rng.randrange(positions[-1]))
        supply[previous] -= 1
        glyphs.append(ALPHABET[previous])
    assert not any(supply.values())
    return "".join(glyphs)


def validate_counts(bodies):
    for body, length in zip(bodies, LENGTHS, strict=True):
        assert len(body) == length and len(set(body)) == 83
        assert set(Counter(body).values()) == {1, 2}
    for lo, hi, floor in ((0, 5, 6), (5, 9, 5)):
        totals = Counter(x for body in bodies[lo:hi] for x in body)
        assert len(totals) == 83 and set(totals.values()) == {floor, floor + 1}
        assert sum(totals.values()) == sum(LENGTHS[lo:hi])


def calibration_check(cal):
    gap = np.zeros((2, 32), dtype=np.int64)
    count_bins = np.zeros((2, 91), dtype=np.int64)
    hashed = hashlib.sha256()
    for i in range(CALIBRATION_PACKETS):
        seed = TRAIN_ANCHOR + 8 * i
        pools, positions = literal_key(cal["widths"], seed + 1)
        true_pairs = group_edges(pools)
        classes = np.array([int(p in true_pairs) for p in PAIRS], dtype=np.int8)
        text_rng = Random(seed + 2)
        visit = []
        for quotas in quota_check(cal["widths"], Random(seed)):
            text = weighted_replay(quotas, cal["transition"], text_rng)
            body = deck_emit(text, pools, positions)
            visit.append(body)
            hashed.update(bytes([*body, 255]))
            hist, marginal = literal_features(body)
            assert all(np.array_equal(a, b) for a, b in zip(features(body), (hist, marginal)))
            np.add.at(count_bins, (classes, marginal), 1)
            for s in range(2):
                gap[s] += hist[classes == s].sum(axis=0)
        validate_counts(visit)
    assert cal["cipher_sha256"] == hashed.hexdigest()
    assert cal["counts"] == {"gap": gap.tolist(), "marginal": count_bins.tolist()}


def draw_replay(i, train, held, cal, profile_record):
    seed = TEST_ANCHOR + 8 * i
    pools, phases = literal_key(cal["widths"], seed + 1)
    assert pools == held["pools"] and phases == held["starts"]
    text_rng, uniform_rng, renamer, shuffle_rng = map(Random, range(seed + 2, seed + 6))
    visit = []
    for panel, quotas in enumerate(quota_check(cal["widths"], Random(seed))):
        assert quotas == held["quotas"][panel]
        source = weighted_replay(quotas, cal["transition"], text_rng)
        normal = deck_emit(source, pools, phases)
        visit.append(normal)
        uniform = list("".join(c * n for c, n in zip(ALPHABET, quotas)))
        uniform_rng.shuffle(uniform)
        permutation = renamer.sample(range(83), 83)
        clock = deck_emit(source, pools, phases, clock=True)
        for proposals in range(1, 10_001):
            shuffled = sorted(normal)
            shuffle_rng.shuffle(shuffled)
            if all(a != b for a, b in pairwise(shuffled)):
                break
        else:
            raise AssertionError("independent no-double shuffle cap")
        assert proposals == held["shuffle_draws"][panel]
        items = [normal, [permutation[c] for c in normal], clock, shuffled, deck_emit(''.join(uniform), pools, phases)]
        assert Counter(normal) == Counter(shuffled) == Counter(items[-1])
        for arm, body in zip(ARMS, items, strict=True):
            target = train["arms"][arm][panel] if panel < 5 else held["arms"][arm][panel - 5]
            assert target == body
            mapped = [[permutation[g] for g in p] for p in pools] if arm == "renamed" else pools
            assert held["truth"][arm][panel] == mapped
    validate_counts(visit)
    edge_counts = Counter()
    for pool in pools:
        profiles = {tuple(b.count(g) for b in visit[:5]) for g in pool}
        assert len(profiles) == 1
        edge_counts[next(iter(profiles))] += 1
    shared = sum(len(p) * (len(p) - 1) // 2 for p in pools
                 if edge_counts[tuple(b.count(p[0]) for b in visit[:5])] > 1)
    assert profile_record == {"signatures": len(edge_counts), "ambiguous_true_edges": shared}


def replay_metrics(train, hold, chosen, received, probs):
    weights = training_weights(train, probs)
    predictions = {}
    for obj in OBJECTIVES:
        selection = chosen[obj]
        assert sorted(map(len, selection["groups"])) == [3] * 25 + [4, 4]
        assert sorted(g for p in selection["groups"] for g in p) == list(range(83))
        assert selection["score"] == objective(selection["groups"], dict(zip(PAIRS, weights[obj])))
        predictions[obj] = group_edges(selection["groups"])
    tests = [literal_features(b)[0] for b, _ in hold]
    for b, (body, _) in zip(tests, hold):
        assert np.array_equal(b, features(body)[0])
    all_gaps = sum(int(e.sum()) for e in tests)
    for obj in (*OBJECTIVES, "oracle", "all_different"):
        c = Counter()
        n = [[0] * 32, [0] * 32]
        for table, (_, key) in zip(tests, hold):
            truth = group_edges(key)
            predicted = truth if obj == "oracle" else predictions.get(obj, set())
            visible = {p for p, bins in zip(PAIRS, table) if bins.any()}
            c.update({
                "gaps": int(table.sum()), "tp": len(predicted & truth), "pred": len(predicted),
                "true": len(truth), "tp_observed": len(predicted & truth & visible),
                "pred_observed": len(predicted & visible), "true_observed": len(truth & visible),
            })
            positive = np.array([p in predicted for p in PAIRS], dtype=bool)
            for s in range(2):
                n[s] = [a + int(b) for a, b in zip(n[s], table[positive == s].sum(axis=0))]
        r = received[obj]
        assert all(r[k] == v for k, v in c.items())
        assert r["f1"] == 2 * c["tp"] / (c["pred"] + c["true"])
        assert r["observed_f1"] == 2 * c["tp_observed"] / (c["pred_observed"] + c["true_observed"])
        loss_sum = fsum(-d * log(p) for output, law in zip(n, probs["gap"]) for d, p in zip(output, law))
        assert isclose(r["nll"], loss_sum, rel_tol=1e-12)
        assert isclose(r["loss"], loss_sum / all_gaps, rel_tol=1e-12)
    return all_gaps


def repeat_decision(result):
    scores = {}
    for arm in ARMS:
        rows = [r["metrics"][arm] for r in result["graded"] if r["status"] == "complete"]
        gap = [r["gap"]["f1"] for r in rows]
        opt = [r["marginal"]["f1"] for r in rows]
        wins = [r["gap"]["loss"] < r["marginal"]["loss"] for r in rows]
        scores[arm] = {"n": len(rows), "f1_difference": median(gap) - median(opt),
                       "lower_loss": sum(wins),
                       "flags": sum(w and g - f >= .10 for g, f, w in zip(gap, opt, wins))}
        assert all(result["summary"][arm][k] == v for k, v in scores[arm].items())
    visit = scores["visit"]
    assert result["threshold_met"] == (
        all(v["n"] == 24 for v in scores.values()) and visit["f1_difference"] >= .10
        and visit["lower_loss"] >= 18 and all(scores[k]["flags"] <= 2 for k in ("renamed", "clock", "shuffled"))
    )


def main():
    start = utc()
    cpu_begin = process_time()
    cal = load(RESULTS / "flat_calibration.json")
    source_check(cal)
    calibration_check(cal)
    train = load(BULK / "flat_train.json")
    hold = load(BULK / "flat_held.json")
    selected = load(RESULTS / "flat_selection.json")["fit"]
    profiles = load(RESULTS / "flat_draw.json")["profiles"]
    result = load(RESULTS / "flat_graded.json")
    models = {k: [[(x + 1) / (sum(row) + len(row)) for x in row] for row in banks]
              for k, banks in cal["counts"].items()}
    test_gaps = 0
    for i, (tr, ho, fit, row, profile) in enumerate(zip(
            train, hold, selected, result["graded"], profiles, strict=True)):
        assert fit["index"] == row["index"] == tr["index"] == ho["index"]
        draw_replay(i, tr, ho, cal, profile)
        if fit["status"] != "complete":
            continue
        marginals = fit["selected"]["visit"]["marginal"]["groups"]
        assert marginals == fit["selected"]["uniform"]["marginal"]["groups"]
        assert marginals == fit["selected"]["shuffled"]["marginal"]["groups"]
        for arm in ARMS:
            paired = list(zip(ho["arms"][arm], ho["truth"][arm][5:], strict=True))
            test_gaps += replay_metrics(tr["arms"][arm], paired, fit["selected"][arm], row["metrics"][arm], models)
    repeat_decision(result)
    receipt = {"utc_started": start, "utc_finished": utc(), "calibration_glyphs": 216 * sum(LENGTHS),
               "test_cipher_glyphs": 24 * sum(LENGTHS) * len(ARMS), "held_gaps_checked": test_gaps,
               "cpu_seconds": process_time() - cpu_begin}
    save(RESULTS / "flat_replay.json", receipt)
    print(receipt, flush=True)


if __name__ == "__main__":
    main()
