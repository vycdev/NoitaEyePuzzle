"""Ablate opposite-event incidence and timing with count-aware composite scores."""

from argparse import ArgumentParser
from random import Random

import numpy as np

from bench import ALPHABET, BULK, ENGLISH, LENGTHS, N, PAIRS, RESULTS, SCALE
from bench import encode, english_runes, features, key_for, load, native, probabilities
from bench import same_pairs, save, sha, total_cpu, utc, window
from conditional import shuffled_body
from flat import CALIBRATION_PACKETS, packet as flat_packet
from population import best_exchange, expected, group_score, independence_witness, rates

ARMS = ("visit", "renamed", "clock", "shuffled")
OBJECTIVES = ("marginal", "gap", "rate", "joint")
BINS = np.arange(1, 33)
CLASSES = np.array([len(PAIRS) - 87, 87], dtype=np.float64)
ANCHORS = {"english": 32730000, "flat": 32740000}


def frequencies(counts, n_boards, exposure):
    h = np.asarray(counts["gap"], dtype=np.int64) + 1
    intensity = h / CLASSES[:, None] / exposure
    mean_events = h.sum(axis=1) / CLASSES / n_boards
    return {"marginal": probabilities(counts["marginal"]), "gap": probabilities(counts["gap"]),
            "intensity": intensity, "mean_events": mean_events}


def trained(kind):
    if kind == "english":
        source = load(RESULTS / "calibration.json")
        active = [LENGTHS[j % 9] for r in source["runes"] for j in range(r["windows"])]
        counts = source["counts_other_then_same"]
    else:
        source = load(RESULTS / "flat_calibration.json")
        active = LENGTHS * CALIBRATION_PACKETS
        counts = source["counts"]
    exposure = sum(length - BINS for length in active)
    return frequencies(counts, len(active), exposure), source


def window_exclusions():
    existing = [tuple(w) for case in load(BULK / "held_and_truth.json") for w in case["coordinates"]]
    existing.extend(tuple(row["window"]) for case in load(BULK / "conditional_held.json")
                    for row in case["coordinates"])
    return existing


def natural(i, runes, widths, used):
    seed = ANCHORS["english"] + 8 * i
    source_rng, rename_rng, shuffle_rng = map(Random, (seed, seed + 4, seed + 5))
    pools, phases = key_for(widths, seed + 1)
    data = {a: [] for a in ARMS}
    truth = {a: [] for a in ARMS}
    coordinates = []
    for length in LENGTHS:
        r, at, proposed = window(source_rng, runes, used, length)
        end = at + length
        used.append((r, at, end))
        src = runes[r][at:end]
        visit = encode(src, pools, phases, ALPHABET, "visit")
        clock = encode(src, pools, phases, ALPHABET, "clock")
        perm = rename_rng.sample(range(N), N)
        renamed = [perm[x] for x in visit]
        shuffled, tries = shuffled_body(visit, shuffle_rng)
        for arm, body in zip(ARMS, (visit, renamed, clock, shuffled)):
            data[arm].append(body)
            truth[arm].append([[perm[x] for x in p] for p in pools] if arm == "renamed" else pools)
        coordinates.append({"window": [r, at, end], "window_draws": proposed, "shuffle_draws": tries})
    return {"index": i, "arms": data, "truth": truth, "coordinates": coordinates,
            "pools": pools, "starts": phases}


def weights(bodies, model):
    counts = np.zeros((len(PAIRS), 32), dtype=np.int64)
    freq = np.zeros(len(PAIRS))
    marginal = np.log(model["marginal"][1] / model["marginal"][0])
    for body in bodies:
        h, b = features(body)
        counts += h
        freq += marginal[b]
    rate = np.log(model["mean_events"][1] / model["mean_events"][0])
    dist = np.log(model["gap"][1] / model["gap"][0])
    joint = np.log(model["intensity"][1] / model["intensity"][0])
    outputs = {"marginal": freq, "gap": counts @ dist,
               "rate": counts.sum(axis=1) * rate, "joint": counts @ joint}
    # The joint log ratio factors into occurrence intensity and timing given occurrence.
    assert np.allclose(outputs["joint"], outputs["rate"] + outputs["gap"], atol=1e-10)
    return {k: np.rint(SCALE * cells).astype(np.int64) for k, cells in outputs.items()}


def fit_packet(train, model, base):
    start = total_cpu()
    selections = {}
    stopped = False
    for arm in ARMS:
        if total_cpu() - start >= 45:
            stopped = True
            break
        scores = weights(train["arms"][arm], model)
        choices = {}
        for k in OBJECTIVES:
            remaining = 45 - (total_cpu() - start)
            if remaining <= 0:
                stopped = True
                break
            choices[k] = native(scores[k], [3] * 25 + [4, 4], base + 8 * train["index"] + 6, remaining)
            if choices[k]["status"] == "capped":
                stopped = True
                break
        selections[arm] = choices
        if stopped:
            break
    spent = total_cpu() - start
    return {"index": train["index"], "selection": selections, "cpu_seconds": spent,
            "status": "capped" if stopped or spent >= 45 else "complete"}


def grade_arm(selected, held, truths, model):
    roles = {k: same_pairs(v["groups"]) for k, v in selected.items()}
    roles["all_different"] = np.zeros(len(PAIRS), dtype=bool)
    stats = {k: {"loss": 0.0, "tp": 0, "opposite_events": 0}
             for k in (*roles, "oracle")}
    for row, key in zip(held, truths, strict=True):
        true_pairs = same_pairs(key)
        means = model["intensity"] * (len(row) - BINS)
        gaps, _ = features(row)
        em = int(gaps.sum())
        for k, predicted in {**roles, "oracle": true_pairs}.items():
            stats[k]["tp"] += int(np.sum(predicted & true_pairs))
            predicted_means = means[predicted.astype(np.int8)]
            stats[k]["loss"] += float(np.sum(predicted_means - gaps * np.log(predicted_means)))
            stats[k]["opposite_events"] += em
    return {k: {**v, "per_pair_loss": v["loss"] / (len(held) * len(PAIRS)), "f1": v["tp"] / 348}
            for k, v in stats.items()}


def summarize(rows):
    results = {}
    for test, reference in (("rate", "marginal"), ("joint", "rate")):
        selected = {}
        for arm in ARMS:
            records = [r["metrics"][arm] for r in rows if r["status"] == "complete"]
            if not records:
                selected[arm] = {"n": 0}
                continue
            mids = {k: float(np.median([r[k]["f1"] for r in records])) for k in records[0]}
            losses = {k: float(np.median([r[k]["per_pair_loss"] for r in records])) for k in records[0]}
            diffs = [r[test]["f1"] - r[reference]["f1"] for r in records]
            wins = [r[test]["per_pair_loss"] < r[reference]["per_pair_loss"] for r in records]
            selected[arm] = {"n": len(records), "median_f1": mids, "median_loss": losses,
                             "f1_difference": mids[test] - mids[reference], "lower_loss": int(sum(wins)),
                             "flags": int(sum(adv >= .10 and w for adv, w in zip(diffs, wins)))}
        s = selected["visit"]
        good = (all(v["n"] == 24 for v in selected.values()) and s["f1_difference"] >= .10
                and s["lower_loss"] >= 18 and all(selected[k]["flags"] <= 2 for k in ARMS[1:]))
        results[test] = {"summary": selected, "passed": good}
    return results


def population_test():
    widths = load(RESULTS / "calibration.json")["widths"]
    model_names = {"flat_iid": "flat", "english_iid": "english"}
    results = {}
    for source in load(RESULTS / "population.json")["source_laws"]:
        label = source["label"]
        tag = model_names[label]
        bank, y, pools = rates(widths, source["probabilities"], max(LENGTHS), "closed")
        alt, y_replay, replay_pools = rates(widths, source["probabilities"], max(LENGTHS), "state")
        assert pools == replay_pools and np.array_equal(y, y_replay)
        first = expected(bank, LENGTHS[:5])
        first_alt = expected(alt, LENGTHS[:5])
        scores = {}
        for name, f in (("population", bank), ("empirical", None)):
            if f is None:
                model, _ = trained(tag)
                a = b = model["intensity"]
                m = n = model["mean_events"]
            else:
                h = expected(f, LENGTHS)
                hs = expected(alt, LENGTHS)
                shared = np.array([h[~y].sum(axis=0), h[y].sum(axis=0)]) / CLASSES[:, None]
                second = np.array([hs[~y].sum(axis=0), hs[y].sum(axis=0)]) / CLASSES[:, None]
                a, b = shared, second
                m, n = shared.sum(axis=1), second.sum(axis=1)
            for name_obj in ("rate", "joint"):
                if name_obj == "rate":
                    weight = first.sum(axis=1) * np.log(m[1] / m[0])
                    second = first_alt.sum(axis=1) * np.log(n[1] / n[0])
                else:
                    weight = first @ np.log(a[1] / a[0])
                    second = first_alt @ np.log(b[1] / b[0])
                assert np.allclose(weight, second, rtol=0, atol=1e-10)
                gain, roster, tested = best_exchange(pools, weight)
                other_gain, _, alternatives = best_exchange(pools, second, verify=True)
                assert abs(gain - other_gain) < 1e-10 and tested == alternatives
                difference = float(weight[y].min() - weight[~y].max())
                state = "separates" if difference > 0 else ("wrong_maximum" if gain > 1e-9 else "unknown")
                scores[f"{name}_{name_obj}"] = {
                    "status": state, "separation": difference, "best_exchange_gain": gain,
                    "objective_at_truth": group_score(pools, weight), "menu": tested,
                    "exchange": independence_witness(pools, roster, weight, second) if state == "wrong_maximum" else None,
                }
        results[label] = scores
    return results


def phase_files(mode):
    base = f"incidence_{mode}"
    return (RESULTS / (base + "_draw.json"), BULK / (base + "_train.json"),
            BULK / (base + "_hold.json"), RESULTS / (base + "_select.json"),
            RESULTS / (base + "_grade.json"))


def run_phase(action, mode):
    start = utc()
    draw_file, train_file, hold_file, fit_file, grade_file = phase_files(mode)
    model, source = trained(mode)
    if action == "draw":
        if mode == "english":
            assert source["source_sha256"] == sha(ENGLISH)
            verse = english_runes()
            occupied = window_exclusions()
            packets = [natural(i, verse, source["widths"], occupied) for i in range(24)]
        else:
            packets = [flat_packet(i, ANCHORS[mode], source["widths"], source["transition"], True)
                       for i in range(24)]
        train = [{"index": p["index"], "arms": {k: p["arms"][k][:5] for k in ARMS}} for p in packets]
        hold = [{**p, "arms": {k: p["arms"][k][5:] for k in ARMS}} for p in packets]
        save(train_file, train)
        save(hold_file, hold)
        save(draw_file, {"utc_started": start, "train_sha256": sha(train_file), "hold_sha256": sha(hold_file),
                         "model": {k: v.tolist() for k, v in model.items()}})
    elif action == "select":
        seal = load(draw_file)
        assert seal["train_sha256"] == sha(train_file)
        assert seal["model"] == {k: v.tolist() for k, v in model.items()}
        selected = []
        for train in load(train_file):
            run = fit_packet(train, model, ANCHORS[mode])
            selected.append(run)
            print("incidence", mode, "selected", train["index"], run["status"],
                  round(run["cpu_seconds"], 3), flush=True)
        save(fit_file, {"utc_started": start, "utc_finished": utc(), "fits": selected,
                        "train_sha256": seal["train_sha256"]})
    elif action == "grade":
        seal = load(draw_file)
        assert seal["hold_sha256"] == sha(hold_file)
        selected = load(fit_file)
        assert selected["train_sha256"] == seal["train_sha256"]
        result = []
        for fit, hold in zip(selected["fits"], load(hold_file), strict=True):
            assert fit["index"] == hold["index"]
            metrics = {arm: grade_arm(fit["selection"][arm], hold["arms"][arm], hold["truth"][arm][5:], model)
                       for arm in ARMS} if fit["status"] == "complete" else {}
            result.append({"index": fit["index"], "status": fit["status"], "metrics": metrics})
        summary = summarize(result)
        save(grade_file, {"utc_started": start, "utc_finished": utc(), "rows": result,
                          "selection_sha256": sha(fit_file), "summary": summary})
        print({m: {k: v["summary"]["visit"][k] for k in ("f1_difference", "lower_loss", "flags")}
               for m, v in summary.items()}, "thresholds", {m: v["passed"] for m, v in summary.items()})


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("population", "draw", "select", "grade"))
    parser.add_argument("--mode", choices=tuple(ANCHORS))
    args = parser.parse_args()
    start = utc()
    if args.phase == "population":
        result = population_test()
        save(RESULTS / "incidence_population.json", {"utc_started": start, "utc_finished": utc(), "cells": result})
        print({k: {law: r["status"] for law, r in v.items()} for k, v in result.items()})
    else:
        if args.mode is None:
            parser.error("--mode is required for packet runs")
        run_phase(args.phase, args.mode)


if __name__ == "__main__":
    main()
