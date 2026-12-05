"""Fit residual gap timing conditional on the actual two-glyph projection."""

from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from itertools import pairwise
from math import comb
from random import Random
from statistics import median
import subprocess

import numpy as np

from study import ARMS, BULK, LANGUAGES, LENGTHS, LEFT, MODES, PACKETS, PAIRS, RESULTS, RIGHT
from study import SCALE, TICKET_CAP, draw_packet, encode, forecast_features, key_for, load, models, native
from study import pool_id, same_pairs, save, seed_for, sha, swap_at_boundaries, total_cpu, utc
from conditional import shuffled_body


ALL_ARMS = (*ARMS, "multiset")
STRATA = (0, 3, 4)


@lru_cache(maxsize=None)
def conditional_counts(length, events, equal):
    slack = length - events - equal
    assert events >= 2 and 0 <= equal < events - 1 and slack >= 0
    counts = [0] * 32
    for blanks in range(slack + 1):
        counts[min(blanks, 31)] += comb(slack - blanks + events - 1, events - 1)
    assert sum(counts) == comb(slack + events, events)
    return tuple(counts)


@lru_cache(maxsize=None)
def conditional_prob(length, events, equal):
    counts = conditional_counts(length, events, equal)
    return np.array([v / sum(counts) for v in counts])


def timed_features(body):
    bins, order, gaps = forecast_features(body)
    active = np.flatnonzero(order[:, 1])
    active_order = order[active]
    q = np.stack([conditional_prob(len(body), int(same + cross + 1), int(same))
                  for same, cross in active_order])
    active_gaps = gaps[active]
    assert not active_gaps[q == 0].any()
    return bins, order, active_gaps, active, q


def exposure_tallies(records):
    """Aggregate raw and expected gaps over independent calibration encodings."""
    hits = np.zeros((3, 91, 32), dtype=np.int64)
    exposures = np.zeros_like(hits, dtype=np.float64)
    body_count = 0
    for body, tags in records:
        bins, projections, gaps, rows, q = timed_features(body)
        for i, width in enumerate(STRATA):
            take = tags[rows] == width
            sample = rows[take]
            ideal = q[take] * projections[sample, 1, None]
            np.add.at(hits[i], bins[sample], gaps[take])
            np.add.at(exposures[i], bins[sample], ideal)
        body_count += 1
    assert np.allclose(hits.sum(axis=-1), exposures.sum(axis=-1), rtol=2e-12, atol=1e-10)
    return {"hits": hits.tolist(), "exposures": exposures.tolist(), "bodies": body_count}


def calibration_bodies(runes, alphabet, calibration):
    widths = calibration["widths"]
    for r, text in enumerate(runes[:16], 1):
        pools, shifts = key_for(widths, 3271000 + r)
        ids = pool_id(pools)
        tags = np.where(ids[LEFT] == ids[RIGHT], np.asarray(widths)[ids[LEFT]], 0)
        rng = Random(3276500 + r)
        at = number = 0
        while at + (length := LENGTHS[number % len(LENGTHS)]) <= len(text):
            src = text[at:at + length]
            clean = encode(src, pools, shifts, alphabet, "visit")
            slipped, _ = swap_at_boundaries(src, clean, widths, alphabet, rng)
            yield slipped, tags
            at += length
            number += 1


def fresh_packet(index, language_index, runes, alphabet, widths, occupied):
    train, held = draw_packet(language_index + 2, index, runes, alphabet, widths, occupied)
    rng = Random(seed_for(language_index + 2, index) + 5)
    shuffled = [shuffled_body(body, rng) for body in train["bodies"]["slipped"] + held["bodies"]["slipped"]]
    bodies, attempts = zip(*shuffled, strict=True)
    train["bodies"]["multiset"], held["bodies"]["multiset"] = bodies[:5], bodies[5:]
    held["truth"]["multiset"] = held["truth"]["slipped"]
    held["multiset_attempts"] = attempts
    return train, held


def prepare(cals):
    # Prior coordinates are only read by the new evaluator to enforce disjointness.
    originals = load(BULK / "held.json")
    residual, training, held = {}, {}, {}
    for li, (lang, (alphabet, source, parser)) in enumerate(LANGUAGES.items()):
        cal = cals[lang]
        assert sha(source) == cal["source_sha256"]
        runes = parser()
        residual[lang] = exposure_tallies(calibration_bodies(runes, alphabet, cal))
        used = [tuple(row["window"]) for p in originals[lang] for row in p["coordinates"]]
        packets = [fresh_packet(i, li, runes, alphabet, cal["widths"], used) for i in range(PACKETS)]
        training[lang], held[lang] = zip(*packets, strict=True)
    files = {RESULTS / "projected_calibration.json": residual,
             BULK / "projected_training.json": training, BULK / "projected_held.json": held}
    for file, value in files.items():
        save(file, value)
    return {file.name: sha(file) for file in files}


def tilted_probabilities(base, bins, multipliers):
    def law(i):
        probs = base * multipliers[i, bins]
        return probs / probs.sum(axis=1, keepdims=True)

    return law(0), (75 * law(1) + 12 * law(2)) / 87


def prediction(body, bank, multipliers):
    bins, order, gaps, active, q = timed_features(body)
    different, same = tilted_probabilities(q, bins[active], multipliers)
    supported = q > 0
    log_diff = np.zeros_like(different)
    log_same = np.zeros_like(same)
    np.log(different, out=log_diff, where=supported)
    np.log(same, out=log_same, where=supported)
    gain = np.zeros(len(PAIRS))
    gain[active] = np.einsum("ij,ij->i", gaps, log_same - log_diff)
    base_loss = -float(np.einsum("ij,ij->", gaps, log_diff))
    order_score = bank["marginal"][bins] + np.sum(order * bank["order"][bins], axis=1)
    return order_score, gain, base_loss, int(gaps.sum())


def fit_ticket(train, bank, multipliers):
    start = total_cpu()
    weights = {}
    for arm, bodies in train["bodies"].items():
        parts = [prediction(b, bank, multipliers) for b in bodies]
        order = np.stack([r[0] for r in parts]).sum(axis=0)
        inc = np.stack([r[1] for r in parts]).sum(axis=0)
        weights[arm] = {k: np.rint(SCALE * score).astype(np.int64)
                        for k, score in zip(MODES, (order, order + inc), strict=True)}
    per_fit = max(0, TICKET_CAP - total_cpu() + start) / (len(ALL_ARMS) * len(MODES))
    fits = {a: {} for a in ALL_ARMS}
    for arm in ALL_ARMS:
        for mode in MODES:
            remaining = min(per_fit, TICKET_CAP - total_cpu() + start)
            if remaining <= 0:
                continue
            try:
                fits[arm][mode] = native(weights[arm][mode], train["seed"], remaining)
            except subprocess.TimeoutExpired:
                fits[arm][mode] = {"status": "capped", "cause": "owned child watchdog"}
    spent = total_cpu() - start
    complete = spent < TICKET_CAP and all(fits[a].get(m, {}).get("status") == "complete"
                                          for a in ALL_ARMS for m in MODES)
    return {"index": train["index"], "status": "complete" if complete else "capped",
            "picks": fits, "cpu_seconds": spent, "per_fit_cap": per_fit}


def grade_arm(held, truth, picks, bank, multipliers):
    choices = {k: same_pairs(v["groups"]) for k, v in picks.items()}
    overlap = Counter()
    loss = Counter()
    total = 0
    for body, roster in zip(held, truth, strict=True):
        actual = same_pairs(roster)
        checked = {**choices, "oracle": actual, "all_different": np.zeros(len(PAIRS), dtype=bool)}
        _, gain, base_loss, events = prediction(body, bank, multipliers)
        total += events
        for name, chosen in checked.items():
            overlap[name] += int((chosen & actual).sum())
            loss[name] += base_loss - float(gain[chosen].sum())
    return {"events": total, "models": {k: {"tp": overlap[k], "f1": overlap[k] / 348, "loss": v / total}
                                       for k, v in loss.items()}}


def summary(rows):
    summaries = {}
    for arm in ALL_ARMS:
        data = [r["arms"][arm]["models"] for r in rows if r["status"] == "complete"]
        if not data:
            summaries[arm] = {"n": 0}
            continue
        f1 = {k: median(r[k]["f1"] for r in data) for k in data[0]}
        loss = {k: median(r[k]["loss"] for r in data) for k in data[0]}
        win = [r["timing"]["loss"] < r["order"]["loss"] for r in data]
        flags = sum(w and d["timing"]["tp"] - d["order"]["tp"] >= 35 for w, d in zip(win, data, strict=True))
        summaries[arm] = {"n": len(data), "median_f1": f1, "median_loss": loss,
                          "f1_gain": f1["timing"] - f1["order"], "lower_loss": sum(win), "flags": flags}
    slipped = summaries["slipped"]
    qualified = (len(rows) == PACKETS and all(s["n"] == PACKETS for s in summaries.values())
                 and slipped["f1_gain"] >= .10 and slipped["lower_loss"] >= 18
                 and all(summaries[a]["flags"] <= 2 for a in ("clock", "panel", "multiset")))
    return {"arms": summaries, "qualified": qualified}


def parameter_banks(calibration, residual):
    return {language: (models(cal), (np.array(residual[language]["hits"]) + 1) /
                      (np.array(residual[language]["exposures"]) + 1))
            for language, cal in calibration.items()}


def fit_all(train, banks):
    return {lang: [fit_ticket(t, *banks[lang]) for t in train[lang]] for lang in train}


def grade_all(fits, held, banks):
    results = {}
    for lang in held:
        results[lang] = []
        for fit, evaluation in zip(fits[lang], held[lang], strict=True):
            assert fit["index"] == evaluation["index"]
            complete = fit["status"] == "complete"
            scores = {a: grade_arm(evaluation["bodies"][a], evaluation["truth"][a][5:], fit["picks"][a], *banks[lang])
                      for a in ALL_ARMS} if complete else {}
            results[lang].append({"index": fit["index"], "status": fit["status"], "arms": scores})
    return results


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prepare", "select", "grade"))
    phase = parser.parse_args().phase
    started, cpu = utc(), total_cpu()
    original = load(RESULTS / "draw.json")["commitments"]
    assert original["calibration.json"] == sha(RESULTS / "calibration.json")
    calibration = load(RESULTS / "calibration.json")
    receipt = RESULTS / "projected_draw.json"
    if phase == "prepare":
        assert original["held.json"] == sha(BULK / "held.json")
        assert (RESULTS / "projected_qualification.json").is_file()
        payload = {"commitments": prepare(calibration)}
        path = receipt
    else:
        hashes = load(receipt)["commitments"]
        residual = RESULTS / "projected_calibration.json"
        assert sha(residual) == hashes[residual.name]
        banks = parameter_banks(calibration, load(residual))
        selection = RESULTS / "projected_selection.json"
        if phase == "select":
            train = BULK / "projected_training.json"
            assert sha(train) == hashes[train.name]
            path = selection
            payload = {"train_sha256": hashes[train.name], "residual_sha256": hashes[residual.name],
                       "tickets": fit_all(load(train), banks)}
        else:
            held = BULK / "projected_held.json"
            assert sha(held) == hashes[held.name]
            fit = load(selection)
            assert fit["train_sha256"] == hashes["projected_training.json"]
            assert fit["residual_sha256"] == hashes[residual.name]
            rows = grade_all(fit["tickets"], load(held), banks)
            payload = {"selection_sha256": sha(selection), "held_sha256": sha(held),
                       "rows": rows, "summary": {k: summary(v) for k, v in rows.items()}}
            path = RESULTS / "projected_grade.json"
    save(path, {"utc_started": started, "utc_finished": utc(), "cpu_seconds": total_cpu() - cpu, **payload})
    print(path.name, round(total_cpu() - cpu, 4), flush=True)


if __name__ == "__main__":
    main()
