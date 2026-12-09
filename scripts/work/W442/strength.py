"""Empirical tilted conditional model for one fixed facing-role statistic."""

import argparse
import json
import math
import random
import time
from collections import Counter
from fractions import Fraction

from replay import Sampler, independent_panels
from screen import MATCH, RESULTS, load, write

SIZE = 65536
SEEDS = (44219001, 44219002, 44219003, 44219004)
GRID = tuple(Fraction(v) for v in ("1", "1.1", "1.2", "1.25", "1.3", "1.4", "1.5", "1.6", "1.8", "2"))
GROUPS = (tuple(range(6)), tuple(range(6, 9)), tuple(range(9)))


def histogram(panels, seed):
    rng = random.Random(seed)
    trials = [[0, 0] for _ in panels]
    streams = [p.trials(rng, stat) for p, stat in zip(panels, trials)]
    components = []
    for p in panels:
        edges = [(i, j, MATCH[3 * ranks[0][0] + ranks[0][1]]) for i, j, _, ranks in p.contacts]
        components.append(edges)
    counts = [Counter() for _ in panels]
    for _ in range(SIZE):
        for edges, stream, hist in zip(components, streams, counts):
            tape = next(stream)
            k = sum(table[125 * tape[a] + tape[b]] for a, b, table in edges)
            hist[k] += 1
    return counts, trials


def convolution(parts):
    """Integer coefficients for the histogram of a sum of independent draws."""
    output = Counter({0: 1})
    for hist in parts:
        new = Counter()
        for a, ka in output.items():
            for b, kb in hist.items():
                new[a + b] += ka * kb
        output = new
    return output


def weights(counts, factor):
    high = max(counts)
    a, b = factor.numerator, factor.denominator
    return {k: a ** k * b ** (high - k) for k in counts}


def weighted(counts, factor):
    factors = weights(counts, factor)
    return {k: n * factors[k] for k, n in counts.items()}


def effective_size(counts, factor):
    factors = weights(counts, factor)
    first = sum(counts[k] * z for k, z in factors.items())
    second = sum(n * factors[k] ** 2 for k, n in counts.items())
    return Fraction(first ** 2, second)


def summary(sources, observed):
    dist = convolution(sources)
    assert sum(dist.values()) == SIZE ** len(sources)
    report = []
    for ratio in GRID:
        poly = weighted(dist, ratio)
        mass = sum(poly.values())
        p = Fraction(sum(n for k, n in poly.items() if k <= observed), mass)
        expectation = Fraction(sum(k * n for k, n in poly.items()), mass)
        report.append({"lambda": str(ratio), "lower_tail": float(p), "expected_matches": float(expectation),
                       "min_panel_ess": float(min(effective_size(hist, ratio) for hist in sources))})
    return report


def calc_bank(hists, raw, exact):
    means = []
    for hist, target in zip(hists, exact):
        x = Fraction(sum(k * n for k, n in hist.items()), SIZE)
        variance = sum(n * (k - x) ** 2 for k, n in hist.items()) / (SIZE - 1)
        z = float(x - target) / math.sqrt(float(variance / SIZE))
        means.append({"observed_mc_mean": float(x), "expected_exact": float(target), "error_se": z})
    rows = [summary([hists[i] for i in group], sum(raw[i] for i in group)) for group in GROUPS]
    return rows, means


def independent_weights(counts, factor):
    poly = [0] * (max(counts) + 1)
    p, q = factor.numerator, factor.denominator
    for k, n in counts.items():
        poly[k] = p ** k * q ** (len(poly) - 1 - k) * n
    return poly


def multiply_arrays(tables):
    out = [1]
    for hist in tables:
        both = [0] * (len(out) + len(hist) - 1)
        for i, count in enumerate(out):
            if count:
                for j, k in enumerate(hist):
                    both[i + j] += count * k
        out = both
    return out


def replay_bank(proof, panels):
    sampler = Sampler(panels, proof["seed"])
    independent_counts = [Counter() for _ in panels]
    positions = [[(i, j, 5 ** (2 - roles[0][0]), 5 ** (2 - roles[0][1]))
                  for i, j, _, roles, _, _ in p.contacts] for p in panels]
    for step in range(SIZE):
        for n, (where, p) in enumerate(zip(positions, panels)):
            tape = sampler.get(n, p, audit=step % 193 == 0)
            k = sum(tape[i] // base_a % 5 == tape[j] // base_b % 5 for i, j, base_a, base_b in where)
            independent_counts[n][k] += 1
    assert sampler.attempts == proof["proposals"]
    assert independent_counts == [Counter({int(k): n for k, n in z.items()}) for z in proof["histograms"]]


def main(args):
    started = time.perf_counter()
    if args.mode == "run":
        panels = load()
        raw = [p.count(p.labels)[0] for p in panels]
        certificate = json.loads((RESULTS / "exact_conditioning.json").read_bytes())
        exact = [Fraction(p["means"][0]) for p in certificate["arms"][0]["panels"]]
        banks = []
        for i, seed in enumerate(SEEDS):
            hists, proposed = histogram(panels, seed)
            rows, means = calc_bank(hists, raw, exact)
            banks.append({"seed": seed, "histograms": hists, "proposals": proposed, "grid": rows,
                          "null_mean_audit": means})
            print(f"weighted model bank {i + 1}/{len(SEEDS)}", flush=True)
        eligible = [[str(r) for j, r in enumerate(GRID) if r > 1 and
                     all(b["grid"][g][j]["lower_tail"] < .05 and b["grid"][g][j]["min_panel_ess"] >= 512
                         for b in banks)] for g in range(len(GROUPS))]
        write("strength", {"utc": args.utc, "per_bank": SIZE, "eye_counts": raw,
                           "groups": [list(g) for g in GROUPS],
                           "banks": banks, "qualifying_strengths": eligible}, started)
    else:
        stored = json.loads((RESULTS / "strength.json").read_bytes())
        e = json.loads((RESULTS / "eye.json").read_bytes())
        panels, _ = independent_panels(e)
        replay_bank(stored["banks"][0], panels)
        comparisons = 0
        for bank in stored["banks"]:
            hists = [{int(k): n for k, n in row.items()} for row in bank["histograms"]]
            for group, records in zip(stored["groups"], bank["grid"]):
                observed = sum(stored["eye_counts"][i] for i in group)
                for record in records:
                    ratio = Fraction(record["lambda"])
                    by_panel = [independent_weights(hists[i], ratio) for i in group]
                    tilted = multiply_arrays(by_panel)
                    mu = Fraction(sum(k * n for k, n in enumerate(tilted)), sum(tilted))
                    p = Fraction(sum(tilted[:observed + 1]), sum(tilted))
                    assert float(mu) == record["expected_matches"] and float(p) == record["lower_tail"]
                    comparisons += 1
        write("replay_strength", {"utc": args.utc, "independent_exact_convolutions": comparisons,
                                  "replayed_packets": SIZE}, started)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("run", "replay"))
    parser.add_argument("--utc", required=True)
    main(parser.parse_args())
