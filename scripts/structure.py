"""Structural tests with explicit nulls, preserved message boundaries and fixed seeds."""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

from corpus import ROOT, load

PERMS = list(itertools.permutations(range(3)))


def stats(sequence: list[int], alphabet: int = 83) -> dict:
    counts = Counter(sequence)
    n = len(sequence)
    ic = sum(v * (v - 1) for v in counts.values()) / (n * (n - 1)) if n > 1 else 0
    return {"n": n, "distinct": len(counts), "min": min(sequence), "max": max(sequence),
            "ioc": ic, "normalized_ioc": alphabet * ic,
            "entropy_bits": -sum((v / n) * math.log2(v / n) for v in counts.values()),
            "adjacent_equal": sum(a == b for a, b in zip(sequence, sequence[1:])),
            "counts": dict(sorted(counts.items()))}


def lag_counts(sequences: list[list[int]], max_lag: int = 20) -> list[int]:
    return [sum(sum(a == b for a, b in zip(s, s[k:])) for s in sequences) for k in range(1, max_lag + 1)]


def null_summary(observed: list[int], samples: list[list[int]]) -> list[dict]:
    result = []
    for i, value in enumerate(observed):
        values = [s[i] for s in samples]
        mean = sum(values) / len(values)
        sd = math.sqrt(sum((v - mean) ** 2 for v in values) / (len(values) - 1))
        p_low = (1 + sum(v <= value for v in values)) / (len(values) + 1)
        p_high = (1 + sum(v >= value for v in values)) / (len(values) + 1)
        result.append({"lag": i + 1, "observed": value, "null_mean": mean, "null_sd": sd,
                       "z_descriptive": (value - mean) / sd if sd else None,
                       "p_low_add_one": p_low, "p_high_add_one": p_high,
                       "p_two_sided_bonferroni_20": min(1, 20 * 2 * min(p_low, p_high))})
    return result


def markov_no_repeat(length: int, rng: random.Random, initial: int | None = None) -> list[int]:
    seq = [] if initial is None else [initial]
    if not seq and length:
        seq = [rng.randrange(83)]
    while len(seq) < length:
        x = rng.randrange(82)
        seq.append(x + (x >= seq[-1]))
    return seq


def reading_orders(messages: dict, rng: random.Random, trials: int) -> dict:
    triangles = [t for m in messages.values() for t in m["trigrams"]]
    orders = []
    for up, down in itertools.product(PERMS, repeat=2):
        values = []
        for t in triangles:
            p = up if t["type"] == "up" else down
            a, b, c = [t["digits"][i] for i in p]
            values.append(25 * a + 5 * b + c)
        used = set(values)
        orders.append({"up": up, "down": down, "distinct": len(used), "min": min(used), "max": max(used),
                       "outside_0_82": sum(v > 82 for v in values),
                       "contiguous": len(used) == max(used) - min(used) + 1})
    # Label permutations are explicitly part of a broader, finite search.
    label_results = []
    for labels in itertools.permutations(range(5)):
        for up, down in itertools.product(PERMS, repeat=2):
            used = set()
            for t in triangles:
                p = up if t["type"] == "up" else down
                a, b, c = [labels[t["digits"][i]] for i in p]
                used.add(25 * a + 5 * b + c)
            if len(used) == 83 and max(used) - min(used) == 82:
                label_results.append({"labels": labels, "up": up, "down": down, "min": min(used), "max": max(used)})
    # Row-wise digit permutation preserves dimensions and row orientation histograms.
    # Minimize outside-range count across ALL 36 standard orders for every null sample.
    null_best = []
    from corpus import triangles as extract
    for _ in range(trials):
        shuffled = []
        for message in messages.values():
            rows = [line.copy() for line in message["rows"]]
            for line in rows:
                rng.shuffle(line)
            shuffled.extend(extract(rows))
        best = 3108
        for up, down in itertools.product(PERMS, repeat=2):
            outside = 0
            for t in shuffled:
                p = up if t["type"] == "up" else down
                a, b, c = [t["digits"][i] for i in p]
                outside += 25 * a + 5 * b + c > 82
            best = min(best, outside)
        null_best.append(best)
    observed = min(o["outside_0_82"] for o in orders)
    return {"standard36": orders, "label_search_count": 120 * 36,
            "label_contiguous_83_results": label_results,
            "row_shuffle_null": {"trials": trials, "observed_best_outside": observed,
                                 "null_best_min": min(null_best), "null_best_max": max(null_best),
                                 "p_low_add_one": (1 + sum(v <= observed for v in null_best)) / (trials + 1),
                                 "values": null_best},
            "uniform5_analytic_log10_fixed_range_probability": 1036 * math.log10(83 / 125),
            "analytic_caveat": "iid uniform eye digits and prespecified range only; not a real-world posterior or proof of plaintext"}


def aligned_runs(sequences: dict[str, list[int]]) -> list[dict]:
    runs = []
    for (a, x), (b, y) in itertools.combinations(sequences.items(), 2):
        start = None
        for i in range(min(len(x), len(y)) + 1):
            same = i < min(len(x), len(y)) and x[i] == y[i]
            if same and start is None:
                start = i
            if not same and start is not None:
                if i - start >= 2:
                    runs.append({"a": a, "b": b, "start": start, "end_exclusive": i,
                                 "length": i - start, "values": x[start:i]})
                start = None
    return sorted(runs, key=lambda r: (-r["length"], r["start"], r["a"], r["b"]))


def equality_pattern(sequence: list[int]) -> tuple[int, ...]:
    lookup = {}
    return tuple(lookup.setdefault(x, len(lookup)) for x in sequence)


def isomorphs(sequences: dict[str, list[int]], widths=range(12, 25)) -> list[dict]:
    result = []
    for width in widths:
        groups = defaultdict(list)
        for name, seq in sequences.items():
            for start in range(len(seq) - width + 1):
                sub = seq[start:start + width]
                pattern = equality_pattern(sub)
                repeats = width - len(set(pattern))
                if repeats >= 4:
                    groups[pattern].append((name, start, sub))
        for pattern, occurrences in groups.items():
            unique = {tuple(item[2]) for item in occurrences}
            if len(unique) >= 3 and len({item[0] for item in occurrences}) >= 2:
                score = (width - len(set(pattern))) * (len(unique) - 1)
                result.append({"width": width, "pattern": pattern, "repeats": width - len(set(pattern)),
                               "distinct_literal_windows": len(unique), "score": score,
                               "occurrences": [{"message": n, "start": s, "values": v} for n, s, v in occurrences]})
    return sorted(result, key=lambda x: (-x["score"], -x["width"], str(x["pattern"])))


def period_ioc(sequences: list[list[int]], period: int) -> float:
    numerator = denominator = 0
    # Each message is estimated separately: pooling equal prefix positions across
    # messages artificially creates a periodic signal.
    for seq in sequences:
        for offset in range(period):
            counts = Counter(seq[offset::period])
            n = sum(counts.values())
            numerator += sum(v * (v - 1) for v in counts.values())
            denominator += n * (n - 1)
    return 83 * numerator / denominator if denominator else 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=5000)
    parser.add_argument("--spatial-trials", type=int, default=300)
    parser.add_argument("--isomorph-trials", type=int, default=500)
    parser.add_argument("--seed", type=int, default=20261001)
    args = parser.parse_args()
    messages = load()
    seqs = {n: m["values"] for n, m in messages.items()}
    full = list(seqs.values())
    tails = [s[51:] for s in full]  # excludes all observed long shared prefix runs
    result = {"parameters": vars(args), "statistics": {n: stats(s) for n, s in seqs.items()},
              "pooled_statistics": stats([v for s in full for v in s]),
              "tail_statistics": {n: stats(s[51:]) for n, s in seqs.items()},
              "aligned_runs": aligned_runs(seqs), "first_symbols": {n: s[0] for n, s in seqs.items()}}
    print("Testing reading orders and geometry-preserving nulls...", flush=True)
    result["reading_orders"] = reading_orders(messages, random.Random(args.seed + 1), args.spatial_trials)
    rng = random.Random(args.seed + 2)
    full_samples, tail_samples, markov_samples = [], [], []
    periods = list(range(1, 31))
    period_observed = [period_ioc(tails, p) for p in periods]
    period_null = []
    print("Testing lag and period statistics with frequency-matched permutations...", flush=True)
    for _ in range(args.trials):
        shuffled = [s.copy() for s in full]
        shuffled_tail = [s.copy() for s in tails]
        for s in shuffled + shuffled_tail:
            rng.shuffle(s)
        full_samples.append(lag_counts(shuffled))
        tail_samples.append(lag_counts(shuffled_tail))
        markov_samples.append(lag_counts([markov_no_repeat(len(s), rng) for s in tails]))
        # The period family is scanned for every null, accounting for selection.
        if len(period_null) < min(args.trials, 1000):
            period_null.append([period_ioc(shuffled_tail, p) for p in periods])
    result["lags_full_permutation"] = null_summary(lag_counts(full), full_samples)
    result["lags_tails_permutation"] = null_summary(lag_counts(tails), tail_samples)
    result["lags_tails_uniform_no_repeat_markov"] = null_summary(lag_counts(tails), markov_samples)
    result["adjacency_exact_uniform83"] = {"full_transitions": sum(len(s) - 1 for s in full),
        "full_zero_probability": (82 / 83) ** sum(len(s) - 1 for s in full),
        "tail_transitions": sum(len(s) - 1 for s in tails),
        "tail_zero_probability": (82 / 83) ** sum(len(s) - 1 for s in tails),
        "caveat": "full probability overcounts shared-prefix evidence; tail test is conservative sensitivity check"}
    period_rows = []
    null_maxima = [max(sample) for sample in period_null]
    for i, period in enumerate(periods):
        values = [s[i] for s in period_null]
        period_rows.append({"period": period, "normalized_ioc_tails": period_observed[i],
                            "null_mean": sum(values) / len(values),
                            "p_high": (1 + sum(v >= period_observed[i] for v in values)) / (len(values) + 1),
                            "p_family_max": (1 + sum(v >= period_observed[i] for v in null_maxima)) / (len(values) + 1)})
    result["period_scan"] = period_rows
    print("Mining equality patterns with a prefix-preserving no-repeat null...", flush=True)
    patterns = isomorphs(seqs)
    observed_score = patterns[0]["score"] if patterns else 0
    pattern_scores = []
    rng = random.Random(args.seed + 3)
    for _ in range(args.isomorph_trials):
        sim = {}
        for name, seq in seqs.items():
            prefix = seq[:51]
            sim[name] = prefix + markov_no_repeat(len(seq) - 50, rng, prefix[-1])[1:]
        mined = isomorphs(sim)
        pattern_scores.append(mined[0]["score"] if mined else 0)
    result["isomorphs"] = {"search": "widths 12..24; >=4 repeat constraints; >=3 distinct literal windows; >=2 messages",
                          "top": patterns[:25], "observed_max_score": observed_score,
                          "null": "copy actual first 51 symbols; independent uniform83 no-repeat tails; repeat identical mining pipeline",
                          "null_scores": pattern_scores,
                          "p_family_add_one": (1 + sum(v >= observed_score for v in pattern_scores)) / (len(pattern_scores) + 1),
                          "caveat": "patterns were community-selected; significance supports structure, not equal plaintext or a unique cipher"}
    # Full transition table and digit distributions are reusable data, not pictures.
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    transition = Counter((a, b) for s in full for a, b in zip(s, s[1:]))
    with (out / "transitions.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["from", "to", "count"])
        writer.writerows((a, b, transition[a, b]) for a in range(83) for b in range(83))
    result["digit_slot_histograms"] = {
        kind: [dict(sorted(Counter(t["digits"][slot] for m in messages.values() for t in m["trigrams"] if t["type"] == kind).items())) for slot in range(3)]
        for kind in ("up", "down")}
    (out / "structure.json").write_text(json.dumps(result, indent=2) + "\n", "utf-8", newline="\n")
    print(json.dumps({"total": result["pooled_statistics"]["n"], "alphabet": result["pooled_statistics"]["distinct"],
                      "doubles": sum(stats(s)["adjacent_equal"] for s in full),
                      "lag4_full": result["lags_full_permutation"][3],
                      "lag4_tails": result["lags_tails_permutation"][3],
                      "top_isomorph_score": observed_score, "isomorph_p": result["isomorphs"]["p_family_add_one"]}, indent=2))


if __name__ == "__main__":
    main()
