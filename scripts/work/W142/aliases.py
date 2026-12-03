"""Follow-up E necessary token inventory for dense exposed companion markers."""

from collections import Counter
from fractions import Fraction
from itertools import accumulate, combinations
import json
from random import Random
from time import perf_counter

from replay import load_physical
from screen import OUT, read_eye_bodies, save, utc


CONTROL_SEED = 14220267000
CONTROL_COUNT = 192
MARKER_TOKENS = 5
MAX_WORD_CELLS = 14
TWO_CUT_CELLS = 26


def envelope(histograms):
    pooled = sum(histograms, Counter())
    n = len(pooled)
    pooled_top = list(accumulate(sorted(pooled.values(), reverse=True)))
    panel_top = []
    for counts in histograms:
        ordered = sorted(counts.values(), reverse=True)
        panel_top.append(list(accumulate(ordered + [0] * (n - len(ordered)))))
    bound = []
    for i, count in enumerate(pooled_top):
        pooled_bound = count // MARKER_TOKENS
        panel_bound = sum(row[i] // MARKER_TOKENS for row in panel_top)
        bound.append((pooled_bound, panel_bound, min(pooled_bound, panel_bound)))
    return bound


def independent_envelope(histograms):
    n = len(set().union(*histograms))
    result = []
    for g in range(1, n + 1):
        pooled = Counter(glyph for h in histograms for glyph in h.elements())
        all_regions = (pooled, *histograms)
        counts = [sum(count for _, count in h.most_common(g)) // MARKER_TOKENS
                  for h in all_regions]
        result.append((counts[0], sum(counts[1:]), min(counts[0], sum(counts[1:]))))
    return result


def tiny_controls():
    rng = Random(CONTROL_SEED)
    for _ in range(CONTROL_COUNT):
        labels = rng.randrange(3, 10)
        histograms = [Counter({k: rng.randrange(1, 8) for k in range(labels)})
                      for _ in range(rng.randrange(1, 6))]
        capacity = envelope(histograms)
        assert capacity == independent_envelope(histograms)
        for g, (_, _, outer) in enumerate(capacity, 1):
            true = max(sum(sum(h[k] for k in bank) // MARKER_TOKENS for h in histograms)
                       for bank in combinations(range(labels), g))
            assert true <= outer


def coverage_thresholds(bounds, cells, panels, minimum):
    results = {}
    for mode, fraction in (("minimum_verse", minimum), ("full", Fraction(1))):
        for cuts in (False, True):
            extra = TWO_CUT_CELLS * panels if cuts else 0
            name = f"{mode}_{'cuts' if cuts else 'whole'}"
            for g, (pooled, sum_panel, limit) in enumerate(bounds, 1):
                coverage = min(cells, MAX_WORD_CELLS * limit + extra)
                if coverage * fraction.denominator >= cells * fraction.numerator:
                    previous = 0 if g == 1 else min(
                        cells, MAX_WORD_CELLS * bounds[g - 2][-1] + extra)
                    results[name] = {"necessary_union_size": g,
                                     "necessary_per_role_alias_cap": (g + MARKER_TOKENS - 1) // MARKER_TOKENS,
                                     "coverage_upper_at_previous_g": previous,
                                     "coverage_upper_at_g": coverage,
                                     "complete_word_upper_at_g": limit,
                                     "pooled_and_panel_bounds_at_g": (pooled, sum_panel)}
                    break
            else:
                raise ValueError(f"No alias inventory passes the count bound for {name}")
    return results


def main():
    timer = perf_counter()
    started = utc()
    tiny_controls()
    physical, _ = load_physical()
    eye = read_eye_bodies()
    assert eye == physical
    histograms = [Counter(body[24:]) for body in eye]
    independent = [Counter(body[24:]) for body in physical]
    capacity = envelope(histograms)
    assert capacity == independent_envelope(independent)
    receipt = json.loads((OUT / "density.json").read_text(encoding="utf-8"))
    min_density = min(Fraction(x["transformed_cells"], x["all_cells"]) for x in receipt["source_blocks"])
    cells = sum(map(sum, (h.values() for h in histograms)))
    results = coverage_thresholds(capacity, cells, len(histograms), min_density)
    save("aliases.json", {"started_utc": started, "finished_utc": utc(),
                          "elapsed_seconds": perf_counter() - timer,
                          "tiny_histograms_checked": CONTROL_COUNT, "control_seed": CONTROL_SEED,
                          "min_verse": [min_density.numerator, min_density.denominator],
                          "maximum_word_counts_by_union_size": capacity, "thresholds": results})


if __name__ == "__main__":
    main()
