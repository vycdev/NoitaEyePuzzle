"""Repeat the original comparison when every ciphertext glyph has balanced counts."""

from argparse import ArgumentParser
from collections import Counter
import hashlib
from itertools import chain, pairwise
from random import Random
from time import process_time

import numpy as np

from bench import ALPHABET, BULK, ENGLISH, LENGTHS, N, OBJECTIVES, RESULTS
from bench import encode, english_runes, features, grade_arm, key_for, load, native, plan_widths, probabilities
from bench import same_pairs, save, score_matrices, sha, total_cpu, utc
from conditional import shuffled_body

ARMS = ("visit", "renamed", "clock", "shuffled", "uniform")
TRAIN_ANCHOR = 32710000
TEST_ANCHOR = 32720000
CALIBRATION_PACKETS = 216


def transition_model(runes):
    early = runes[:16]
    pairs = Counter(chain.from_iterable(pairwise(s) for s in early))
    counts = Counter("".join(early))
    return [[max(1, (10**6 * (pairs[a, b] + 1)) // (counts[b] + 27)) for b in ALPHABET]
            for a in ALPHABET]


def controlled_quotas(widths, rng):
    counts = [0] * len(widths)
    for j, length in enumerate(LENGTHS):
        if j == 5:
            counts = [0] * len(widths)
        quotas = list(widths)
        extra = length - N
        fours = extra % 3
        threes = (extra - 4 * fours) // 3
        for width, k in ((3, threes), (4, fours)):
            order = [s for s, w in enumerate(widths) if w == width]
            rng.shuffle(order)
            order.sort(key=lambda i: counts[i])
            assert 0 <= k <= len(order)
            for i in order[:k]:
                counts[i] += 1
                quotas[i] += width
        assert sum(quotas) == length
        yield quotas


def weighted_source(quotas, model, rng):
    available = quotas.copy()
    seq = []
    prev = None
    for _ in range(sum(quotas)):
        weight = available if prev is None else [left * w for left, w in zip(available, model[prev])]
        draw = rng.randrange(sum(weight))
        for letter, n in enumerate(weight):
            if draw < n:
                break
            draw -= n
        seq.append(ALPHABET[letter])
        available[letter] -= 1
        prev = letter
    assert sum(available) == 0
    return "".join(seq)


def packet(i, base, widths, transition, controls):
    seed = base + 8 * i
    pools, phases = key_for(widths, seed + 1)
    source_rng, uniform_rng, rename_rng, shuffle_rng = map(Random, range(seed + 2, seed + 6))
    schedule = controlled_quotas(widths, Random(seed))
    arms = ARMS if controls else ("visit",)
    out = {k: [] for k in arms}
    truth = {k: [] for k in arms}
    quotas = []
    shuffle_draws = []
    for planned in schedule:
        src = weighted_source(planned, transition, source_rng)
        visit = encode(src, pools, phases, ALPHABET, "visit")
        quotas.append(planned)
        out["visit"].append(visit)
        truth["visit"].append(pools)
        if controls:
            uniform = [a for a, copies in zip(ALPHABET, planned) for _ in range(copies)]
            uniform_rng.shuffle(uniform)
            perm = rename_rng.sample(range(N), N)
            shuffled, tries = shuffled_body(visit, shuffle_rng)
            out["renamed"].append([perm[g] for g in visit])
            out["clock"].append(encode(src, pools, phases, ALPHABET, "clock"))
            out["shuffled"].append(shuffled)
            out["uniform"].append(encode(uniform, pools, phases, ALPHABET, "visit"))
            truth["renamed"].append([[perm[g] for g in b] for b in pools])
            for k in ("clock", "shuffled", "uniform"):
                truth[k].append(pools)
            shuffle_draws.append(tries)
            assert Counter(out["uniform"][-1]) == Counter(visit) == Counter(shuffled)
    for body in out["visit"]:
        assert set(body) == set(range(N)) and set(Counter(body).values()) <= {1, 2}
    for lo, hi, wanted in ((0, 5, {6, 7}), (5, 9, {5, 6})):
        assert set(Counter(chain.from_iterable(out["visit"][lo:hi])).values()) == wanted
    return {"index": i, "arms": out, "truth": truth, "quotas": quotas,
            "pools": pools, "starts": phases, "shuffle_draws": shuffle_draws}


def calibrate(widths, transition):
    gap_counts = np.zeros((2, 32), dtype=np.int64)
    frequencies = np.zeros((2, 91), dtype=np.int64)
    digest = hashlib.sha256()
    for i in range(CALIBRATION_PACKETS):
        draw = packet(i, TRAIN_ANCHOR, widths, transition, False)
        same = same_pairs(draw["pools"])
        for row in draw["arms"]["visit"]:
            digest.update(bytes(row) + b"\xff")
            hist, bin_index = features(row)
            for label in (False, True):
                selected = same == label
                gap_counts[int(label)] += hist[selected].sum(axis=0)
                frequencies[int(label)] += np.bincount(bin_index[selected], minlength=91)
    return {"counts": {"gap": gap_counts.tolist(), "marginal": frequencies.tolist()},
            "cipher_sha256": digest.hexdigest()}


def fit_packet(train, models):
    started = total_cpu()
    cap = 45.0
    selected = {}
    stopped = False
    for arm in ARMS:
        selected[arm] = {}
        weights = score_matrices(train["arms"][arm], models)
        for obj in OBJECTIVES:
            remaining = cap - (total_cpu() - started)
            if remaining <= 0:
                stopped = True
                break
            choice = native(weights[obj], [3] * 25 + [4, 4], TEST_ANCHOR + 8 * train["index"] + 6, remaining)
            selected[arm][obj] = choice
            if choice["status"] != "complete":
                stopped = True
                break
        if stopped:
            break
    spent = total_cpu() - started
    return {"index": train["index"], "selected": selected, "cpu_seconds": spent,
            "status": "capped" if stopped or spent >= cap else "complete"}


def profile_strength(bodies, pools):
    profile = [Counter(body) for body in bodies]
    signatures = {g: tuple(c[g] for c in profile) for g in range(N)}
    pool_signatures = Counter()
    for block in pools:
        assert len({signatures[g] for g in block}) == 1
        pool_signatures[signatures[block[0]]] += 1
    ambiguous = sum(len(p) * (len(p) - 1) // 2 for p in pools if pool_signatures[signatures[p[0]]] > 1)
    return {"signatures": len(pool_signatures), "ambiguous_true_edges": ambiguous}


def summarize(rows):
    summaries = {}
    for arm in ARMS:
        records = [r["metrics"][arm] for r in rows if r["status"] == "complete"]
        if not records:
            summaries[arm] = {"n": 0}
            continue
        meds = {k: float(np.median([r[k]["f1"] for r in records])) for k in records[0]}
        loss = {k: float(np.median([r[k]["loss"] for r in records])) for k in records[0]}
        diff = [r["gap"]["f1"] - r["marginal"]["f1"] for r in records]
        won = [r["gap"]["loss"] < r["marginal"]["loss"] for r in records]
        summaries[arm] = {"n": len(records), "median_f1": meds, "median_loss": loss,
                          "f1_difference": meds["gap"] - meds["marginal"], "lower_loss": int(sum(won)),
                          "flags": int(sum(d >= .1 and w for d, w in zip(diff, won)))}
    selected = summaries["visit"]
    passed = (all(s["n"] == 24 for s in summaries.values()) and selected["f1_difference"] >= .10
              and selected["lower_loss"] >= 18 and all(summaries[k]["flags"] <= 2
                                                       for k in ("renamed", "clock", "shuffled")))
    return summaries, passed


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("calibrate", "draw", "select", "grade"))
    phase = parser.parse_args().phase
    begin = utc()
    cpu_begin = process_time()
    cal_path = RESULTS / "flat_calibration.json"
    draw_path = RESULTS / "flat_draw.json"
    train_path = BULK / "flat_train.json"
    hold_path = BULK / "flat_held.json"
    fit_path = RESULTS / "flat_selection.json"
    if phase == "calibrate":
        runes = english_runes()
        widths, frequency = plan_widths(runes, ALPHABET)
        model = transition_model(runes)
        result = calibrate(widths, model)
        save(cal_path, {"utc_started": begin, "utc_finished": utc(), "source_sha256": sha(ENGLISH),
                        "widths": widths, "source_counts": frequency, "transition": model,
                        "calibration_packets": CALIBRATION_PACKETS, **result})
    elif phase == "draw":
        cal = load(cal_path)
        assert cal["source_sha256"] == sha(ENGLISH)
        cases = [packet(i, TEST_ANCHOR, cal["widths"], cal["transition"], True) for i in range(24)]
        train = [{"index": c["index"], "arms": {k: v[:5] for k, v in c["arms"].items()}} for c in cases]
        held = [{**c, "arms": {k: v[5:] for k, v in c["arms"].items()}} for c in cases]
        save(train_path, train)
        save(hold_path, held)
        save(draw_path, {"utc_started": begin, "cal_sha256": sha(cal_path), "train_sha256": sha(train_path),
                         "held_sha256": sha(hold_path), "profiles": [
                             profile_strength(t["arms"]["visit"], h["pools"])
                             for t, h in zip(train, held, strict=True)]})
    elif phase == "select":
        draw = load(draw_path)
        assert draw["cal_sha256"] == sha(cal_path) and draw["train_sha256"] == sha(train_path)
        models = {k: probabilities(v) for k, v in load(cal_path)["counts"].items()}
        fitted = []
        for train in load(train_path):
            row = fit_packet(train, models)
            fitted.append(row)
            print("flat selected", train["index"], row["status"], round(row["cpu_seconds"], 3), flush=True)
        save(fit_path, {"utc_started": begin, "utc_finished": utc(),
                        "train_sha256": draw["train_sha256"], "fit": fitted})
    else:
        draw = load(draw_path)
        assert draw["cal_sha256"] == sha(cal_path) and draw["held_sha256"] == sha(hold_path)
        models = {k: probabilities(v) for k, v in load(cal_path)["counts"].items()}
        selected = load(fit_path)
        assert selected["train_sha256"] == draw["train_sha256"]
        result = []
        for fit, hold in zip(selected["fit"], load(hold_path), strict=True):
            assert fit["index"] == hold["index"]
            metrics = {arm: grade_arm(fit["selected"][arm], hold["arms"][arm],
                                     hold["truth"][arm][5:], models)
                       for arm in ARMS} if fit["status"] == "complete" else {}
            result.append({"index": fit["index"], "status": fit["status"], "metrics": metrics})
        summary, passed = summarize(result)
        save(RESULTS / "flat_graded.json", {"utc_started": begin, "utc_finished": utc(),
                                           "selection_sha256": sha(fit_path),
                                           "summary": summary, "threshold_met": passed, "graded": result})
        print("flat", summary, "threshold", passed, flush=True)
    print("flat", phase, begin, utc(), "CPU seconds", round(process_time() - cpu_begin, 3), flush=True)


if __name__ == "__main__":
    main()
