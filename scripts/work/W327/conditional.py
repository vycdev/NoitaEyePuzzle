"""Ablate conditional pair timing and projected adjacency under cycle slips."""

from argparse import ArgumentParser
from collections import Counter
import hashlib
from itertools import pairwise
import json
from pathlib import Path
from random import Random
from time import process_time

import numpy as np

from bench import ALPHABET, BULK, ENGLISH, LEFT, LENGTHS, N, PAIRS, RESULTS, RIGHT, SCALE
from bench import encode, english_runes, features, key_for, load, native, plan_widths, same_pairs, save
from bench import sha, total_cpu, utc, window

FINNISH = Path(__file__).resolve().parents[3] / "data/reference_texts/kalevala_finnish_pg7000.txt"
ARMS = ("slipped", "clean", "renamed", "shuffled")
OBJECTIVES = ("marginal", "order", "timing")
REFERENCES = {"order": "marginal", "timing": "order"}


def swap_at_boundaries(src, clean, widths, alphabet, rng):
    positions = {a: [] for a in alphabet}
    for i, a in enumerate(src):
        positions[a].append(i)
    body = clean.copy()
    swapped = 0
    for a, width in zip(alphabet, widths, strict=True):
        visits = positions[a]
        for j in range(width, len(visits), width):
            if rng.randrange(4) == 0:
                x, y = visits[j - 1], visits[j]
                body[x], body[y] = body[y], body[x]
                swapped += 1
    assert all(x != y for x, y in pairwise(body))
    assert Counter(body) == Counter(clean)
    return body, swapped


def forecast_features(body):
    gaps, count_bins = features(body)
    counts = np.bincount(body, minlength=N)
    projected_adj = np.maximum(0, counts[LEFT] + counts[RIGHT] - 1)
    opposite = gaps.sum(axis=1)
    kind = np.column_stack((projected_adj - opposite, opposite))
    assert (kind >= 0).all()
    return count_bins, kind, gaps


def calibrate(runes, alphabet, widths):
    counts = {"marginal": np.zeros((2, 91), dtype=np.int64),
              "order": np.zeros((2, 91, 2), dtype=np.int64),
              "timing": np.zeros((2, 91, 32), dtype=np.int64)}
    manifest = []
    for r, text in enumerate(runes[:16], 1):
        pools, shifts = key_for(widths, 3271000 + r)
        rng = Random(3276500 + r)
        truth = same_pairs(pools)
        at = number = changes = 0
        body_hash = hashlib.sha256()
        while at + (length := LENGTHS[number % len(LENGTHS)]) <= len(text):
            src = text[at:at + length]
            clean = encode(src, pools, shifts, alphabet, "visit")
            cipher, swapped = swap_at_boundaries(src, clean, widths, alphabet, rng)
            body_hash.update(bytes(cipher) + b"\xff")
            marginal, order, gap = forecast_features(cipher)
            for s in (False, True):
                selected = truth == s
                counts["marginal"][int(s)] += np.bincount(marginal[selected], minlength=91)
                np.add.at(counts["order"][int(s)], marginal[selected], order[selected])
                np.add.at(counts["timing"][int(s)], marginal[selected], gap[selected])
            at += length
            number += 1
            changes += swapped
        manifest.append({"rune": r, "windows": number, "glyphs": at, "slips": changes,
                         "cipher_sha256": body_hash.hexdigest()})
    return {"runes": manifest, "counts": {k: v.tolist() for k, v in counts.items()}}


def distributions(cal):
    models = {k: np.asarray(c, dtype=np.int64) + 1 for k, c in cal["counts"].items()}
    return {k: v / v.sum(axis=-1, keepdims=True) for k, v in models.items()}


def shuffled_body(body, rng):
    original = sorted(body)
    for proposal in range(1, 10_001):
        draw = original.copy()
        rng.shuffle(draw)
        if all(a != b for a, b in pairwise(draw)):
            return draw, proposal
    raise TimeoutError("no-double shuffle proposal cap")


def draw(i, runes, alphabet, widths, used):
    rng, key_seed, perturb, rename, shuffle = [3276000 + i + t * 100 for t in range(5)]
    source_rng = Random(rng)
    swap_rng = Random(perturb)
    rename_rng = Random(rename)
    shuffle_rng = Random(shuffle)
    pools, phases = key_for(widths, key_seed)
    packet = {arm: [] for arm in ARMS}
    truth = {arm: [] for arm in ARMS}
    coordinates = []
    for length in LENGTHS:
        r, start, proposals = window(source_rng, runes, used, length)
        stop = start + length
        used.append((r, start, stop))
        src = runes[r][start:stop]
        clean = encode(src, pools, phases, alphabet, "visit")
        slipped, changes = swap_at_boundaries(src, clean, widths, alphabet, swap_rng)
        perm = rename_rng.sample(range(N), N)
        shuffled, shuffle_proposals = shuffled_body(slipped, shuffle_rng)
        mapped = [[perm[g] for g in p] for p in pools]
        bodies = [slipped, clean, [perm[g] for g in slipped], shuffled]
        for arm, body in zip(ARMS, bodies, strict=True):
            packet[arm].append(body)
            truth[arm].append(mapped if arm == "renamed" else pools)
        coordinates.append({"window": [r, start, stop], "window_draws": proposals,
                            "shuffle_draws": shuffle_proposals, "slips": changes})
    fit = {"index": i, "bodies": {k: v[:5] for k, v in packet.items()}}
    hold = {"index": i, "bodies": {k: v[5:] for k, v in packet.items()},
            "pools": pools, "starts": phases, "truth": truth, "coordinates": coordinates}
    return fit, hold


def scores(bodies, llr):
    marginal = np.zeros(len(PAIRS))
    order = np.zeros(len(PAIRS))
    time = np.zeros(len(PAIRS))
    for body in bodies:
        count_bin, kind, gap = forecast_features(body)
        marginal += llr["marginal"][count_bin]
        order += np.sum(kind * llr["order"][count_bin], axis=1)
        time += np.sum(gap * llr["timing"][count_bin], axis=1)
    scores = (marginal, marginal + order, marginal + order + time)
    return {k: np.rint(SCALE * s).astype(np.int64) for k, s in zip(OBJECTIVES, scores)}


def fit_packet(packet, models):
    started = total_cpu()
    cap = 45.0
    llr = {k: np.log(v[1] / v[0]) for k, v in models.items()}
    picks = {}
    stopped = False
    for arm in ARMS:
        picks[arm] = {}
        weights = scores(packet["bodies"][arm], llr)
        for obj in OBJECTIVES:
            remaining = cap - (total_cpu() - started)
            if remaining <= 0:
                stopped = True
                break
            result = native(weights[obj], [3] * 25 + [4, 4], 3276600 + packet["index"], remaining)
            picks[arm][obj] = result
            if result["status"] != "complete":
                stopped = True
                break
        if stopped:
            break
    spent = total_cpu() - started
    return {"index": packet["index"], "picks": picks, "cpu_seconds": spent,
            "status": "capped" if stopped or spent >= cap else "complete"}


def grade_arm(picks, held, truths, nll):
    stats = {k: Counter() for k in (*OBJECTIVES, "oracle", "all_different")}
    observed_events = 0
    predictions = {k: same_pairs(v["groups"]) for k, v in picks.items()}
    others = np.zeros(len(PAIRS), dtype=bool)
    for body, truth in zip(held, truths, strict=True):
        counts, _, gap = forecast_features(body)
        same = same_pairs(truth)
        prediction = {**predictions, "oracle": same, "all_different": others}
        observed_events += int(gap.sum())
        for obj, labels in prediction.items():
            overlap = labels & same
            observed = gap.sum(axis=1) > 0
            stats[obj]["tp"] += int(overlap.sum())
            stats[obj]["tp_observed"] += int((overlap & observed).sum())
            stats[obj]["pred_observed"] += int((labels & observed).sum())
            stats[obj]["true_observed"] += int((same & observed).sum())
            stats[obj]["loss_sum"] += float(np.sum(gap * nll[labels.astype(np.int8), counts]))
    return {k: {**v, "gaps": observed_events,
                "f1": v["tp"] / (348 if k != "all_different" else 174),
                "conditional_loss": v["loss_sum"] / observed_events} for k, v in stats.items()}


def finish(rows):
    summaries = {}
    passed = {}
    for test, ref in REFERENCES.items():
        compared = {}
        for arm in ARMS:
            records = [r["metrics"][arm] for r in rows if r["status"] == "complete"]
            if not records:
                compared[arm] = {"n": 0}
                continue
            mids = {k: float(np.median([r[k]["f1"] for r in records])) for k in records[0]}
            losses = {k: float(np.median([r[k]["conditional_loss"] for r in records]))
                      for k in records[0]}
            wins = [r[test]["conditional_loss"] < r[ref]["conditional_loss"] for r in records]
            paired = [r[test]["f1"] - r[ref]["f1"] for r in records]
            compared[arm] = {"n": len(records), "median_f1": mids, "median_loss": losses,
                             "f1_difference": mids[test] - mids[ref], "lower_loss": int(sum(wins)),
                             "flags": int(sum(df >= .10 and win for df, win in zip(paired, wins)))}
        summary = compared["slipped"]
        complete = all(v["n"] == len(rows) for v in compared.values())
        passed[test] = (complete and summary["f1_difference"] >= .10 and summary["lower_loss"] >= 18
                        and max(compared[k]["flags"] for k in ("renamed", "shuffled")) <= 2)
        summaries[test] = compared
    return summaries, passed


def run_phases(phase, suffix, get_runes, alphabet, source_path, use_main=True):
    started = utc()
    begin = process_time()
    cal_path = RESULTS / f"{suffix}_calibration.json"
    train_path = BULK / f"{suffix}_train.json"
    held_path = BULK / f"{suffix}_held.json"
    draw_path = RESULTS / f"{suffix}_draw.json"
    fit_path = RESULTS / f"{suffix}_selection.json"
    grade_path = RESULTS / f"{suffix}_graded.json"
    if phase == "calibrate":
        runes = get_runes()
        widths, frequencies = plan_widths(runes, alphabet)
        cal = calibrate(runes, alphabet, widths)
        save(cal_path, {"utc_started": started, "utc_finished": utc(), "source_sha256": sha(source_path),
                        "alphabet": alphabet, "widths": widths, "frequencies": frequencies, **cal})
    elif phase == "draw":
        cal = load(cal_path)
        assert cal["source_sha256"] == sha(source_path)
        used = [win for old in load(BULK / "held_and_truth.json") for win in old["coordinates"]] if use_main else []
        runes = get_runes()
        train, hold = zip(*(draw(i, runes, alphabet, cal["widths"], used) for i in range(24)))
        save(train_path, train)
        save(held_path, hold)
        save(draw_path, {"utc_started": started, "cal_sha256": sha(cal_path),
                         "train_sha256": sha(train_path), "hold_sha256": sha(held_path)})
    elif phase == "select":
        receipt = load(draw_path)
        assert receipt["cal_sha256"] == sha(cal_path) and receipt["train_sha256"] == sha(train_path)
        cal = distributions(load(cal_path))
        picks = []
        for packet in load(train_path):
            row = fit_packet(packet, cal)
            picks.append(row)
            print(suffix, "selected", packet["index"], row["status"],
                  round(row["cpu_seconds"], 3), flush=True)
        save(fit_path, {"utc_started": started, "utc_finished": utc(), "selection": picks,
                        "train_sha256": receipt["train_sha256"]})
    elif phase == "grade":
        receipt = load(draw_path)
        assert receipt["cal_sha256"] == sha(cal_path) and receipt["hold_sha256"] == sha(held_path)
        picks = load(fit_path)
        assert picks["train_sha256"] == receipt["train_sha256"]
        nll = -np.log(distributions(load(cal_path))["timing"])
        rows = []
        for pick, hold in zip(picks["selection"], load(held_path), strict=True):
            assert pick["index"] == hold["index"]
            metrics = {arm: grade_arm(pick["picks"][arm], hold["bodies"][arm], hold["truth"][arm][5:], nll)
                       for arm in ARMS} if pick["status"] == "complete" else {}
            rows.append({"index": pick["index"], "status": pick["status"], "metrics": metrics})
        summary, passed = finish(rows)
        save(grade_path, {"utc_started": started, "utc_finished": utc(), "selection_sha256": sha(fit_path),
                          "rows": rows, "summary": summary, "threshold_met": passed})
        print(json.dumps({"threshold_met": passed, **summary}, indent=2))
    print(suffix, phase, started, utc(), "Python CPU seconds", round(process_time() - begin, 3), flush=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("calibrate", "draw", "select", "grade"))
    args = parser.parse_args()
    run_phases(args.phase, "conditional", english_runes, ALPHABET, ENGLISH)


if __name__ == "__main__":
    main()
