"""Draw, fit and grade the frozen count-conditioned timing ablation."""

from argparse import ArgumentParser
from collections import Counter
import hashlib
from itertools import pairwise
from pathlib import Path
from random import Random
from statistics import median
import subprocess
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W327"))

from bench import ALPHABET, ENGLISH, LEFT, LENGTHS, N, PAIRS, RIGHT, ROOT, SCALE
from bench import encode, english_runes, key_for, load, plan_widths, pool_id, same_pairs
from bench import save, sha, total_cpu, utc, window
from conditional import FINNISH, forecast_features, swap_at_boundaries
from transfer import ALPHABET as FINNISH_ALPHABET, finnish_runes

from opportunity import Opportunities


RESULTS = ROOT / "results/work/W367"
BULK = ROOT / "generated/work_W367"
ARMS = ("slipped", "clean", "panel", "clock")
MODES = ("order", "timing")
LANGUAGES = {
    "english": (ALPHABET, ENGLISH, english_runes),
    "finnish": (FINNISH_ALPHABET, FINNISH, finnish_runes),
}
WIDTHS = (3,) * 25 + (4, 4)
EDGE_MIX = {3: 75, 4: 12}
FRAME = 66
PACKETS = 24
TICKET_CAP = 30


def seed_for(language_index, packet_index):
    return 36700000 + 10000 * language_index + 8 * packet_index


def calibration(runes, alphabet, source):
    widths, frequencies = plan_widths(runes, alphabet)
    counts = {"marginal": np.zeros((2, 91), dtype=np.int64),
              "order": np.zeros((2, 91, 2), dtype=np.int64),
              "timing_different": np.zeros((91, 32), dtype=np.int64),
              "timing_same_3": np.zeros((91, 32), dtype=np.int64),
              "timing_same_4": np.zeros((91, 32), dtype=np.int64)}
    manifest = []
    for r, text in enumerate(runes[:16], 1):
        pools, shifts = key_for(widths, 3271000 + r)
        ids = pool_id(pools)
        same = ids[LEFT] == ids[RIGHT]
        pair_width = np.asarray(widths)[ids[LEFT]]
        assert Counter(pair_width[same]) == EDGE_MIX
        rng = Random(3276500 + r)
        at = number = changes = 0
        digest = hashlib.sha256()
        while at + (length := LENGTHS[number % len(LENGTHS)]) <= len(text):
            clean = encode(text[at:at + length], pools, shifts, alphabet, "visit")
            slipped, swapped = swap_at_boundaries(text[at:at + length], clean, widths, alphabet, rng)
            digest.update(bytes(slipped) + b"\xff")
            marginal, kinds, gaps = forecast_features(slipped)
            for kind in (0, 1):
                take = same == bool(kind)
                counts["marginal"][kind] += np.bincount(marginal[take], minlength=91)
                np.add.at(counts["order"][kind], marginal[take], kinds[take])
            np.add.at(counts["timing_different"], marginal[~same], gaps[~same])
            for width in EDGE_MIX:
                take = same & (pair_width == width)
                np.add.at(counts[f"timing_same_{width}"], marginal[take], gaps[take])
            at += length
            number += 1
            changes += swapped
        manifest.append({"rune": r, "windows": number, "glyphs": at, "slips": changes,
                         "cipher_sha256": digest.hexdigest()})
    return {"widths": widths, "frequencies": frequencies, "runes": manifest,
            "source_sha256": sha(source), "alphabet": alphabet,
            "counts": {k: v.tolist() for k, v in counts.items()}}


def draw_packet(language_index, i, runes, alphabet, widths, used):
    base = seed_for(language_index, i)
    source_rng, slip_rng, rename_rng = map(Random, (base, base + 2, base + 3))
    pools, phases = key_for(widths, base + 1)
    bodies = {arm: [] for arm in ARMS}
    truth = {arm: [] for arm in ARMS}
    coordinates = []
    for length in LENGTHS:
        rune, at, proposals = window(source_rng, runes, used, length)
        stop = at + length
        used.append((rune, at, stop))
        source = runes[rune][at:stop]
        clean = encode(source, pools, phases, alphabet, "visit")
        slipped, changes = swap_at_boundaries(source, clean, widths, alphabet, slip_rng)
        clock = encode(source, pools, phases, alphabet, "clock")
        perm = rename_rng.sample(range(N), N)
        renamed = [perm[x] for x in slipped]
        renamed_pools = [[perm[x] for x in pool] for pool in pools]
        for arm, body in zip(ARMS, (slipped, clean, renamed, clock), strict=True):
            assert len(body) == length and all(a != b for a, b in pairwise(body))
            bodies[arm].append(body)
            truth[arm].append(renamed_pools if arm == "panel" else pools)
        coordinates.append({"window": [rune, at, stop], "proposals": proposals, "slips": changes})
    train = {"index": i, "marker": FRAME, "seed": base + 4,
             "bodies": {k: v[:5] for k, v in bodies.items()}}
    held = {"index": i, "marker": FRAME, "bodies": {k: v[5:] for k, v in bodies.items()},
            "truth": truth, "pools": pools, "phases": phases, "coordinates": coordinates}
    return train, held


def distribution(tallies):
    counts = np.asarray(tallies, dtype=np.int64) + 1
    return counts / counts.sum(axis=-1, keepdims=True)


def models(cal):
    laws = {k: distribution(v) for k, v in cal["counts"].items()}
    trained_same = sum(w * laws[f"timing_same_{k}"] for k, w in EDGE_MIX.items()) / sum(EDGE_MIX.values())
    return {"same": trained_same, "different": laws["timing_different"],
            "order": np.log(laws["order"][1] / laws["order"][0]),
            "marginal": np.log(laws["marginal"][1] / laws["marginal"][0])}


def pair_counts(body):
    glyph_counts = np.bincount(body, minlength=N)
    left, right = glyph_counts[LEFT], glyph_counts[RIGHT]
    return np.minimum(left, right), np.maximum(left, right)


def predictive_parts(body, opportunities, bank, empirical=False):
    count_bins, kinds, gaps = forecast_features(body)
    a, b = pair_counts(body)
    observed = gaps.sum(axis=1) > 0
    q = np.stack([opportunities.probability(len(body), int(i), int(j))
                  for i, j in zip(a[observed], b[observed], strict=True)])
    supported = q > 0
    hist = gaps[observed]
    assert not hist[~supported].any()
    p = bank["same"][count_bins[observed]] * supported
    p /= p.sum(axis=1, keepdims=True)
    if empirical:
        q = bank["different"][count_bins[observed]] * supported
        q /= q.sum(axis=1, keepdims=True)
    zero = np.zeros_like(q)
    one = np.zeros_like(p)
    np.log(q, out=zero, where=supported)
    np.log(p, out=one, where=supported)
    gain = np.zeros(len(PAIRS))
    gain[observed] = np.einsum("ij,ij->i", hist, one - zero)
    baseline = -float(np.einsum("ij,ij->", hist, zero))
    order = bank["marginal"][count_bins] + np.sum(kinds * bank["order"][count_bins], axis=1)
    return order, gain, baseline, observed, int(hist.sum())


def native(weights, seed, budget):
    stdin = f"{N} {len(WIDTHS)}\n" + " ".join(map(str, WIDTHS)) + "\n"
    stdin += " ".join(map(str, weights)) + "\n"
    child = subprocess.run([str(BULK / "partition"), "local", str(budget), str(seed)],
                           input=stdin, text=True, capture_output=True, check=True,
                           timeout=max(30, 4 * budget))
    lines = child.stdout.splitlines()
    capped, score, visits, cpu = lines[0].split()
    return {"status": "capped" if capped == "1" else "complete", "score": int(score),
            "alternatives": int(visits), "native_cpu": float(cpu),
            "groups": [list(map(int, row.split())) for row in lines[1:]]}


def select_ticket(train, bank, opp):
    start = total_cpu()
    weights = {}
    for arm, bodies in train["bodies"].items():
        assert len(bodies) == 5
        order = np.zeros(len(PAIRS))
        timing = order.copy()
        for body in bodies:
            o, t, _, _, _ = predictive_parts(body, opp, bank)
            order += o
            timing += t
        weights[arm] = {"order": np.rint(SCALE * order).astype(np.int64),
                        "timing": np.rint(SCALE * (order + timing)).astype(np.int64)}
    per_fit = max(0, TICKET_CAP - (total_cpu() - start)) / (len(ARMS) * len(MODES))
    picks = {a: {} for a in ARMS}
    for arm in ARMS:
        for mode in MODES:
            budget = min(per_fit, TICKET_CAP - (total_cpu() - start))
            if budget > 0:
                try:
                    picks[arm][mode] = native(weights[arm][mode], train["seed"], budget)
                except subprocess.TimeoutExpired:
                    picks[arm][mode] = {"status": "capped", "cause": "owned child watchdog"}
    elapsed = total_cpu() - start
    complete = elapsed < TICKET_CAP and all(picks[a].get(m, {}).get("status") == "complete"
                                            for a in ARMS for m in MODES)
    return {"index": train["index"], "status": "complete" if complete else "capped",
            "cpu_seconds": elapsed, "per_fit_cap": per_fit, "picks": picks}


def grade_arm(picks, held, truths, opp, bank):
    predicted = {mode: same_pairs(pick["groups"]) for mode, pick in picks.items()}
    names = (*MODES, "oracle", "all_different")
    metrics = {k: Counter() for k in names}
    for body, actual in zip(held, truths, strict=True):
        truth = same_pairs(actual)
        labs = {**predicted, "oracle": truth, "all_different": np.zeros(len(PAIRS), dtype=bool)}
        _, gain, baseline, observed, events = predictive_parts(body, opp, bank)
        for model, chosen in labs.items():
            row = metrics[model]
            row["tp"] += int((chosen & truth).sum())
            row["predicted"] += int(chosen.sum())
            row["true"] += int(truth.sum())
            row["tp_observed"] += int((chosen & truth & observed).sum())
            row["predicted_observed"] += int((chosen & observed).sum())
            row["true_observed"] += int((truth & observed).sum())
            row["gap_count"] += events
            row["negative_log_sum"] += baseline - float(gain[chosen].sum())
    for row in metrics.values():
        row["f1"] = 2 * row["tp"] / (row["predicted"] + row["true"])
        observed_mass = row["predicted_observed"] + row["true_observed"]
        row["f1_observed"] = 2 * row["tp_observed"] / observed_mass if observed_mass else 0
        row["held_loss"] = row["negative_log_sum"] / row["gap_count"]
    return {k: dict(v) for k, v in metrics.items()}


def summarize(rows):
    summary = {}
    for arm in ARMS:
        complete = [r["metrics"][arm] for r in rows if r["status"] == "complete"]
        if not complete:
            summary[arm] = {"n": 0}
            continue
        modes = complete[0]
        f1 = {k: median(r[k]["f1"] for r in complete) for k in modes}
        f1_obs = {k: median(r[k]["f1_observed"] for r in complete) for k in modes}
        losses = {k: median(r[k]["held_loss"] for r in complete) for k in modes}
        gains = [r["timing"]["f1"] - r["order"]["f1"] for r in complete]
        wins = [r["timing"]["held_loss"] < r["order"]["held_loss"] for r in complete]
        # 0.10 on a 348-edge denominator is equivalent to at least 35 edges.
        flags = sum(win and r["timing"]["tp"] - r["order"]["tp"] >= 35
                    for r, win in zip(complete, wins, strict=True))
        summary[arm] = {"n": len(complete), "median_f1": f1, "median_f1_observed": f1_obs,
                        "median_loss": losses, "median_gain": f1["timing"] - f1["order"],
                        "median_paired_gain": median(gains), "lower_loss": sum(wins), "flags": flags}
    qualified = (all(v["n"] == PACKETS for v in summary.values())
                 and summary["slipped"]["median_gain"] >= 0.10
                 and summary["slipped"]["lower_loss"] >= 18
                 and max(summary[k]["flags"] for k in ("clock", "panel")) <= 2)
    return {"arms": summary, "qualified": qualified}


def prepare():
    cals, train, held = {}, {}, {}
    for li, (language, (alphabet, source, parser)) in enumerate(LANGUAGES.items()):
        runes = parser()
        cals[language] = calibration(runes, alphabet, source)
        windows = []
        paired = [draw_packet(li, i, runes, alphabet, cals[language]["widths"], windows) for i in range(PACKETS)]
        train[language], held[language] = zip(*paired, strict=True)
    files = {RESULTS / "calibration.json": cals, BULK / "training.json": train, BULK / "held.json": held}
    for path, obj in files.items():
        save(path, obj)
    return {p.name: sha(p) for p in files}


def select(cal, opp):
    selected = {}
    for lang, train in load(BULK / "training.json").items():
        bank = models(cal[lang])
        selected[lang] = []
        for packet in train:
            fit = select_ticket(packet, bank, opp)
            selected[lang].append(fit)
            print(lang, packet["index"], fit["status"], round(fit["cpu_seconds"], 4), flush=True)
    return selected


def grade(cal, opp, selected):
    rows = {}
    for lang, held in load(BULK / "held.json").items():
        bank = models(cal[lang])
        rows[lang] = []
        for ticket, masked in zip(selected[lang], held, strict=True):
            assert ticket["index"] == masked["index"]
            metrics = {a: grade_arm(ticket["picks"][a], masked["bodies"][a], masked["truth"][a][5:], opp, bank)
                       for a in ARMS} if ticket["status"] == "complete" else {}
            rows[lang].append({"index": ticket["index"], "status": ticket["status"], "metrics": metrics})
    summary = {k: summarize(v) for k, v in rows.items()}
    return rows, summary


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prepare", "select", "grade"))
    phase = parser.parse_args().phase
    started, cpu_start = utc(), total_cpu()
    if phase == "prepare":
        assert (RESULTS / "denominator_qualification.json").is_file()
        commitments = prepare()
        path, out = RESULTS / "draw.json", {"commitments": commitments}
    else:
        receipt = load(RESULTS / "draw.json")["commitments"]
        assert receipt["calibration.json"] == sha(RESULTS / "calibration.json")
        calibration_data = load(RESULTS / "calibration.json")
        opportunities = Opportunities(max(LENGTHS))
        if phase == "select":
            assert receipt["training.json"] == sha(BULK / "training.json")
            out = {"training_sha256": receipt["training.json"], "tickets": select(calibration_data, opportunities)}
            path = RESULTS / "selection.json"
        else:
            assert receipt["held.json"] == sha(BULK / "held.json")
            sealed = RESULTS / "selection.json"
            fit = load(sealed)
            assert fit["training_sha256"] == receipt["training.json"]
            rows, summary = grade(calibration_data, opportunities, fit["tickets"])
            out = {"selection_sha256": sha(sealed), "held_sha256": receipt["held.json"],
                   "rows": rows, "summary": summary,
                   "qualified": all(s["qualified"] for s in summary.values())}
            path = RESULTS / "primary.json"
    save(path, {"utc_started": started, "utc_finished": utc(), "cpu_seconds": total_cpu() - cpu_start, **out})
    print(phase, path.name, round(total_cpu() - cpu_start, 4), flush=True)


if __name__ == "__main__":
    main()
