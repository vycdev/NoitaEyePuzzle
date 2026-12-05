"""Frozen synthetic-only W327 corpus generation, calibration, fitting and grading."""

import argparse
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import re
import resource
import subprocess
from time import perf_counter, process_time
import unicodedata

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W327"
BULK = ROOT / "generated/work_W327"
ENGLISH = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
N = 83
ALPHABET = "abcdefghijklmnopqrstuvwxyz "
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
ARMS = ("visit", "renamed", "clock")
OBJECTIVES = ("gap", "marginal")
PAIRS = tuple(combinations(range(N), 2))
LEFT, RIGHT = np.array(PAIRS).T
PAIR_ID = np.zeros((N, N), dtype=np.int16)
PAIR_ID[LEFT, RIGHT] = PAIR_ID[RIGHT, LEFT] = np.arange(len(PAIRS))
LABELS = np.arange(N)
SCALE = 1_000_000


def save(path, obj):
    with path.open("x", encoding="utf-8") as file:
        json.dump(obj, file, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        file.write("\n")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def roman_number(value):
    previous = total = 0
    for glyph in value[::-1]:
        current = {"I": 1, "V": 5, "X": 10, "L": 50}[glyph]
        total += current if current >= previous else -current
        previous = current
    return total


def normalize(text, alphabet):
    text = "".join(c for c in unicodedata.normalize("NFKD", text.lower())
                   if not unicodedata.combining(c) and c not in "'’")
    return " ".join(re.sub(f"[^{re.escape(alphabet.strip())}]+", " ", text).split())


def english_runes():
    text = ENGLISH.read_text(encoding="utf-8").split("\nGLOSSARY\n", 1)[0]
    headings = list(re.finditer(r"(?m)^RUNE ([IVXL]+)\.$", text))
    assert [roman_number(h[1]) for h in headings] == list(range(1, 51))
    return [
        normalize(text[a.end():b].lstrip("\n").split("\n", 1)[1], ALPHABET)
        for a, b in zip(headings, [*(h.start() for h in headings[1:]), len(text)])
    ]


def plan_widths(runes, alphabet):
    frequencies = Counter("".join(runes[:16]))
    order = sorted(alphabet, key=lambda a: (-frequencies[a], alphabet.index(a)))
    return tuple(4 if a in order[:2] else 3 for a in alphabet), dict(frequencies)


def key_for(widths, seed):
    rng = random.Random(seed)
    labels = rng.sample(range(N), N)
    offsets = np.cumsum((0, *widths))
    pools = [labels[a:b] for a, b in zip(offsets, offsets[1:])]
    phases = [rng.randrange(len(p)) for p in pools]
    return pools, phases


def encode(source, pools, phases, alphabet, schedule):
    glyphs = []
    steps = phases.copy()
    letter_id = {c: i for i, c in enumerate(alphabet)}
    for t, letter in enumerate(source):
        p = letter_id[letter]
        block = pools[p]
        if schedule == "visit":
            slot = steps[p]
            steps[p] = (slot + 1) % len(block)
        else:
            assert schedule == "clock"
            slot = (steps[p] + t) % len(block)
        glyphs.append(block[slot])
    assert all(a != b for a, b in zip(glyphs, glyphs[1:]))
    return glyphs


def pool_id(pools):
    ids = np.full(N, -1, dtype=np.int16)
    for i, pool in enumerate(pools):
        ids[pool] = i
    assert (ids >= 0).all()
    return ids


def same_pairs(pools):
    ids = pool_id(pools)
    return ids[LEFT] == ids[RIGHT]


def features(body):
    """Count opposite-symbol adjacency in each two-label projection."""
    glyphs = np.asarray(body, dtype=np.int16)
    at = np.arange(len(glyphs), dtype=np.int16)
    placed = np.full((len(glyphs) + 1, N), -1, dtype=np.int16)
    placed[at + 1, glyphs] = at
    previous = np.maximum.accumulate(placed, axis=0)[:-1]
    opposite = (previous > previous[at, glyphs, None]) & (glyphs[:, None] != LABELS)
    now, other = np.nonzero(opposite)
    edge = PAIR_ID[glyphs[now], other].astype(np.int64)
    hist = np.bincount(edge * 32 + np.minimum(now - previous[now, other], 32) - 1,
                       minlength=len(PAIRS) * 32).reshape(len(PAIRS), 32)
    count = np.minimum(np.bincount(glyphs, minlength=N), 12)
    high = np.maximum(count[LEFT], count[RIGHT])
    low = np.minimum(count[LEFT], count[RIGHT])
    marginal = high * (high + 1) // 2 + low
    return hist, marginal


def probabilities(tallies):
    counts = np.asarray(tallies, dtype=np.int64) + 1
    return counts / counts.sum(axis=1, keepdims=True)


def calibration(runes, alphabet, widths):
    started = process_time()
    counts = {"gap": np.zeros((2, 32), dtype=np.int64),
              "marginal": np.zeros((2, 91), dtype=np.int64)}
    manifest = []
    for r, text in enumerate(runes[:16], 1):
        pools, phases = key_for(widths, 3271000 + r)
        same = same_pairs(pools)
        at = panel = 0
        row = hashlib.sha256()
        while at + (length := LENGTHS[panel % len(LENGTHS)]) <= len(text):
            emitted = encode(text[at:at + length], pools, phases, alphabet, "visit")
            gaps, marginals = features(emitted)
            for s in (False, True):
                selected = same == s
                counts["gap"][int(s)] += gaps[selected].sum(axis=0)
                counts["marginal"][int(s)] += np.bincount(marginals[selected], minlength=91)
            row.update(bytes(emitted) + b"\xff")
            at += length
            panel += 1
        manifest.append({"rune": r, "windows": panel, "used": at,
                         "discarded": len(text) - at, "cipher_sha256": row.hexdigest()})
    return {"runes": manifest,
            "counts_other_then_same": {k: v.tolist() for k, v in counts.items()},
            "probabilities_other_then_same": {k: probabilities(v).tolist() for k, v in counts.items()},
            "cpu_seconds": process_time() - started}


def window(rng, runes, used, length):
    available = [max(0, len(rune) + 1 - length) for rune in runes[16:]]
    origin_count = sum(available)
    for retry in range(1, 10_001):
        offset = rng.randrange(origin_count)
        for r, valid in enumerate(available, 16):
            if offset < valid:
                break
            offset -= valid
        if not any(r == p and offset < stop and offset + length > start for p, start, stop in used):
            return r, offset, retry
    raise TimeoutError("window proposal cap")


def draw_packet(i, runes, alphabet, widths, source_seed_base=3272000):
    source_rng = random.Random(source_seed_base + i)
    rename_rng = random.Random(3274000 + i)
    pools, phases = key_for(widths, 3273000 + i)
    coordinates = []
    arms = {arm: [] for arm in ARMS}
    truth = {arm: [] for arm in ARMS}
    for length in LENGTHS:
        r, at, retries = window(source_rng, runes, coordinates, length)
        coordinates.append((r, at, at + length))
        text = runes[r][at:at + length]
        visit = encode(text, pools, phases, alphabet, "visit")
        clock = encode(text, pools, phases, alphabet, "clock")
        perm = rename_rng.sample(range(N), N)
        arms["visit"].append(visit)
        arms["clock"].append(clock)
        arms["renamed"].append([perm[x] for x in visit])
        truth["visit"].append(pools)
        truth["clock"].append(pools)
        truth["renamed"].append([[perm[x] for x in pool] for pool in pools])
        assert retries >= 1
    return {"index": i, "coordinates": coordinates, "pools": pools, "starts": phases,
            "truth": truth, "arms": arms}


def total_cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def score_matrices(bodies, distributions):
    marginals = np.zeros(len(PAIRS))
    gaps = np.zeros((len(PAIRS), 32), dtype=np.int64)
    log_ratio = {k: np.log(np.array(v)[1] / np.array(v)[0]) for k, v in distributions.items()}
    for body in bodies:
        gap_hist, marginal_index = features(body)
        gaps += gap_hist
        marginals += log_ratio["marginal"][marginal_index]
    return {"gap": np.rint(SCALE * (gaps @ log_ratio["gap"])).astype(np.int64),
            "marginal": np.rint(SCALE * marginals).astype(np.int64)}


def native(weights, widths, seed, budget, mode="local"):
    stdin = f"{sum(widths)} {len(widths)}\n" + " ".join(map(str, widths))
    stdin += "\n" + " ".join(map(str, weights)) + "\n"
    child = subprocess.run(
        [str(BULK / "partition"), mode, str(budget), str(seed)], input=stdin,
        text=True, capture_output=True, check=True, timeout=max(30, 4 * budget),
    )
    lines = child.stdout.splitlines()
    capped, score, visits, cpu = lines[0].split()
    return {"status": "capped" if capped == "1" else "complete", "score": int(score),
            "alternatives": int(visits), "native_cpu": float(cpu),
            "groups": [list(map(int, row.split())) for row in lines[1:]]}


def solve_packet(packet, distributions, cap=45.0):
    start = total_cpu()
    selection = {}
    try:
        for arm in ARMS:
            weights = score_matrices(packet["arms"][arm], distributions)
            selection[arm] = {}
            for obj in OBJECTIVES:
                remaining = cap - (total_cpu() - start)
                if remaining <= 0:
                    raise TimeoutError("packet CPU cap")
                result = native(weights[obj], [3] * 25 + [4, 4], 3275000 + packet["index"], remaining)
                selection[arm][obj] = result
                if result["status"] == "capped":
                    raise TimeoutError("partition CPU cap")
        status = "complete" if total_cpu() - start < cap else "capped"
    except (TimeoutError, subprocess.TimeoutExpired):
        status = "capped"
    return {"index": packet["index"], "status": status, "selected": selection,
            "cpu_seconds": total_cpu() - start}


def grade_arm(selection, bodies, truths, distributions):
    probabilities = np.asarray(distributions["gap"])
    nll = -np.log(probabilities)
    selectors = {label: same_pairs(value["groups"]) for label, value in selection.items()}
    vals = {tag: Counter() for tag in (*selectors, "oracle", "all_different")}
    for body, truth in zip(bodies, truths, strict=True):
        hist, _ = features(body)
        eligible = hist.sum(axis=1) > 0
        same = same_pairs(truth)
        predictions = {**selectors, "oracle": same, "all_different": np.zeros(len(PAIRS), dtype=bool)}
        for obj, labels in predictions.items():
            overlap = labels & same
            totals = vals[obj]
            totals["tp"] += int(overlap.sum())
            totals["pred"] += int(labels.sum())
            totals["true"] += int(same.sum())
            totals["tp_observed"] += int((eligible & overlap).sum())
            totals["pred_observed"] += int((eligible & labels).sum())
            totals["true_observed"] += int((eligible & same).sum())
            totals["gaps"] += int(hist.sum())
            totals["nll"] += float(np.sum(hist * nll[labels.astype(np.int8)]))
    return {tag: {
        **v, "f1": 2 * v["tp"] / (v["pred"] + v["true"]),
        "observed_f1": 2 * v["tp_observed"] / (v["pred_observed"] + v["true_observed"]),
        "loss": v["nll"] / v["gaps"],
    } for tag, v in vals.items()}


def summarize(graded, reference="marginal", candidate="gap"):
    summary = {}
    for arm in ARMS:
        gs = [row["metrics"][arm] for row in graded if row["status"] == "complete"]
        if not gs:
            summary[arm] = {"complete": 0}
            continue
        deltas = [row[candidate]["f1"] - row[reference]["f1"] for row in gs]
        wins = [row[candidate]["loss"] < row[reference]["loss"] for row in gs]
        median_f1 = {obj: float(np.median([row[obj]["f1"] for row in gs])) for obj in gs[0]}
        summary[arm] = {
            "complete": len(gs), "median_f1": median_f1,
            "delta_median_f1": median_f1[candidate] - median_f1[reference],
            "median_paired_delta_f1": float(np.median(deltas)),
            "median_loss": {obj: float(np.median([row[obj]["loss"] for row in gs])) for obj in gs[0]},
            "lower_loss": int(sum(wins)),
            "flags": int(sum(diff >= 0.1 and win for diff, win in zip(deltas, wins))),
        }
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("calibrate", "draw", "select", "grade"))
    args = parser.parse_args()
    start = utc()
    wall_start = perf_counter()
    cal_path = RESULTS / "calibration.json"
    if args.phase == "calibrate":
        runes = english_runes()
        widths, frequencies = plan_widths(runes, ALPHABET)
        receipt = calibration(runes, ALPHABET, widths)
        save(cal_path, {"utc": start, "source_sha256": sha(ENGLISH), "alphabet": ALPHABET,
                        "widths": widths, "frequencies": frequencies, **receipt})
        print("calibration windows", sum(row["windows"] for row in receipt["runes"]))
    else:
        cal = load(cal_path)
        distributions = cal["probabilities_other_then_same"]
        training_path = BULK / "train.json"
        held_path = BULK / "held_and_truth.json"
        selection_path = RESULTS / "selection.json"
        if args.phase == "draw":
            assert cal["source_sha256"] == sha(ENGLISH)
            runes = english_runes()
            packets = [draw_packet(i, runes, ALPHABET, cal["widths"]) for i in range(24)]
            train = [{"index": p["index"], "arms": {k: v[:5] for k, v in p["arms"].items()}}
                     for p in packets]
            held = [{"index": p["index"], "arms": {k: v[5:] for k, v in p["arms"].items()},
                     "truth": p["truth"], "coordinates": p["coordinates"],
                     "pools": p["pools"], "starts": p["starts"]} for p in packets]
            save(training_path, train)
            save(held_path, held)
            save(RESULTS / "draw.json", {"utc": start, "packets": 24, "calibration_sha256": sha(cal_path),
                                        "train_sha256": sha(training_path), "held_sha256": sha(held_path)})
        elif args.phase == "select":
            draw = load(RESULTS / "draw.json")
            assert draw["train_sha256"] == sha(training_path)
            assert draw["calibration_sha256"] == sha(cal_path)
            fitting = []
            for p in load(training_path):
                fitted = solve_packet(p, distributions)
                fitting.append(fitted)
                print("selected", p["index"], fitted["status"], round(fitted["cpu_seconds"], 3), flush=True)
            save(selection_path, {"utc_started": start, "utc_finished": utc(),
                                  "train_sha256": draw["train_sha256"], "fit": fitting})
        else:
            draw = load(RESULTS / "draw.json")
            assert draw["held_sha256"] == sha(held_path)
            assert draw["calibration_sha256"] == sha(cal_path)
            fitted = load(selection_path)
            assert fitted["train_sha256"] == draw["train_sha256"]
            rows = []
            for fit, hold in zip(fitted["fit"], load(held_path), strict=True):
                assert fit["index"] == hold["index"]
                row = {"index": fit["index"], "status": fit["status"]}
                if fit["status"] == "complete":
                    row["metrics"] = {arm: grade_arm(fit["selected"][arm], hold["arms"][arm],
                                                     hold["truth"][arm][5:], distributions)
                                      for arm in ARMS}
                rows.append(row)
            summary = summarize(rows)
            complete = all(summary[arm]["complete"] == 24 for arm in ARMS)
            met = complete and (summary["visit"]["delta_median_f1"] >= 0.1
                                and summary["visit"]["lower_loss"] >= 18
                                and all(summary[arm]["flags"] <= 2 for arm in ARMS[1:]))
            save(RESULTS / "main.json", {
                "utc": start, "selection_sha256": sha(selection_path), "pairs": len(PAIRS),
                "fit_cpu_seconds": sum(row["cpu_seconds"] for row in fitted["fit"]),
                "summary": summary, "threshold_met": met, "complete": complete, "graded": rows,
            })
            print(json.dumps({"threshold_met": met, "summary": summary}, indent=2))
    print(args.phase, start, utc(), "wall seconds", round(perf_counter() - wall_start, 3), flush=True)


if __name__ == "__main__":
    main()
