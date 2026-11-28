"""Measure the full-sheet zero-double likelihood under three bank and move priors."""
from collections import Counter
from math import sqrt
from random import Random
from time import process_time

from cz1759_model import prefix_lengths
from jc1962_fresh import subseed
from nj1775_model import bank
from nj2009_draw import N, conditional_move, draw_move, prepared, separator
from nj2009_intake import doubles

ARMS = ("unrestricted", "separated", "N")


def wilson(x, n):
    p, z = x / n, 1.95996398454
    center = (p + z * z / (2 * n)) / (1 + z * z / n)
    radius = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0, center - radius), min(1, center + radius)


def summarize(histograms):
    counts = {}
    for arm, hist in histograms.items():
        n = sum(hist.values())
        x = hist[0]
        counts[arm] = dict(zero=x, total=n, fraction=x / n, wilson95=wilson(x, n),
                           double_count_histogram=dict(hist))
    for arm in ARMS[:2]:
        info = counts[arm]
        low, high = info["wilson95"]
        info["lr_N_vs_this_arm"] = 1 / info["fraction"] if info["zero"] else None
        info["lr_wilson95"] = [1 / high, 1 / low if low else None]
    return counts


def measure(plan):
    start = process_time()
    lengths, opening, source, corpora = prepared(plan, "mc")
    languages = {lang: {a: Counter() for a in ARMS} for lang in ("EN", "FI")}
    books = {}
    for tag, corpus in sorted(corpora.items()):
        hist = {a: Counter() for a in ARMS}
        for i in range(plan["monte_carlo"]["draws_per_book"]):
            seed = f"{plan['monte_carlo']['seed']}/{tag}/{i}"
            plain, _ = source(corpus, subseed(seed, "source"), "P")
            normal = bank("random", subseed(seed, "unrestricted"))
            spaced = bank("no-adjacent", subseed(seed, "bank"))
            rng = Random(subseed(seed, "move"))
            reset = rng.sample(range(N), N)
            move = draw_move(rng)
            guarded, _ = conditional_move(spaced, rng, move)
            for arm, sites, row in zip(ARMS, (normal, spaced, spaced), (move, move, guarded), strict=True):
                ciphertext = separator(sites, reset, row, plain)
                assert list(map(len, ciphertext)) == lengths
                assert prefix_lengths(ciphertext) == opening
                count = sum(doubles(ciphertext))
                hist[arm][count] += 1
                assert arm != "N" or count == 0
        books[tag] = summarize(hist)
        for arm in ARMS:
            languages[tag.split("-")[1][:2]][arm].update(hist[arm])
    pooled = {a: languages["EN"][a] + languages["FI"][a] for a in ARMS}
    return dict(books=books, languages={k: summarize(v) for k, v in languages.items()},
                pooled=summarize(pooled), cpu_seconds=round(process_time() - start, 3))
