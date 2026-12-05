"""Exact coverage and Pearson means by subset exclusion and collision counts."""

import itertools
import json
import math
from fractions import Fraction

from audit import rational_scores
from screen import ENDPOINTS, K, LENGTHS, RESULTS


def weighted_lags(n, r):
    # Sum (n-d)*r**d over lags 1 <= d < n.
    return ((n - 1) * r - n * r ** 2 + r ** (n + 1)) / (1 - r) ** 2


def marginal_sum(n, trim, r):
    return r ** trim * (1 - r ** (n - trim)) / (1 - r)


def path_count(law, k, lengths):
    if not k:
        return 0
    total = sum(lengths)
    if law == "iid":
        return k ** total
    starts = k ** len(lengths) if law == "no_double" else 1
    return starts * (k - 1) ** (total - len(lengths))


def rank_mean(law, k, lengths, trim):
    n = sum(lengths) - trim * len(lengths)
    if k == 1:
        return Fraction(n * n)
    equal = Fraction(math.comb(n, 2), k)
    if law != "iid":
        r = Fraction(-1, k - 1)
        within = sum(weighted_lags(length - trim, r) for length in lengths)
        between = Fraction()
        if law == "fixed_66":
            sums = [marginal_sum(length, trim, r) for length in lengths]
            between = sum(a * b for a, b in itertools.combinations(sums, 2))
        equal += (within + between) * Fraction(k - 1, k)
    return n + 2 * equal


def restricted_means(law, available, k, lengths):
    n = sum(lengths)
    t = n - len(lengths)
    full = rank_mean(law, available, lengths, 0) * k / n - n
    trimmed = rank_mean(law, available, lengths, 1) * k / t - t
    panels = sum(rank_mean(law, available, (length,), 0) * k / length - length
                 for length in lengths)
    return full, trimmed, panels


def exact(law, k, lengths):
    base = path_count(law, k, lengths)
    free_forbidden = k - (law == "fixed_66")
    covered = 0
    weighted = [Fraction()] * 3
    for missing in range(free_forbidden + 1):
        allowed = k - missing
        paths = path_count(law, allowed, lengths)
        if not paths:
            continue
        sign_count = (-1 if missing % 2 else 1) * math.comb(free_forbidden, missing) * paths
        covered += sign_count
        weighted = [x + sign_count * m for x, m in
                    zip(weighted, restricted_means(law, allowed, k, lengths))]
    assert 0 < covered <= base
    return {
        "coverage": Fraction(covered, base),
        "unconditional": tuple(restricted_means(law, k, k, lengths)),
        "full_coverage": tuple(x / covered for x in weighted),
    }


def brute(law, k, lengths):
    by_panel = []
    for n in lengths:
        possible = itertools.product(range(k), repeat=n)
        by_panel.append([
            word for word in possible
            if (law == "iid" or all(a != b for a, b in zip(word, word[1:])))
            and (law != "fixed_66" or word[0] == k - 1)
        ])
    raw_score_totals = [Fraction()] * 3
    complete_totals = [Fraction()] * 3
    raw_count = 0
    complete_count = 0
    for packet in itertools.product(*by_panel):
        score = rational_scores(packet, k)
        raw_score_totals = [a + b for a, b in zip(raw_score_totals, score)]
        raw_count += 1
        if set(itertools.chain.from_iterable(packet)) == set(range(k)):
            complete_totals = [a + b for a, b in zip(complete_totals, score)]
            complete_count += 1
    return {
        "coverage": Fraction(complete_count, raw_count),
        "unconditional": tuple(x / raw_count for x in raw_score_totals),
        "full_coverage": tuple(x / complete_count for x in complete_totals),
    }, raw_count


def run_moments():
    report = {"tiny_checks": [], "finite_moments": {}}
    for law in ("iid", "no_double", "fixed_66"):
        for lengths in ((3, 4), (1, 3)):
            by_paths, states = brute(law, 3, lengths)
            assert by_paths == exact(law, 3, lengths)
            report["tiny_checks"].append({"law": law, "lengths": lengths, "states": states})
        expected = exact(law, K, LENGTHS)
        probability = expected["coverage"]
        entry = {
            "coverage_probability": float(probability),
            "coverage_exact": str(probability),
            "missing_coverage_probability": float(1 - probability),
        }
        for subset in ("unconditional", "full_coverage"):
            entry[subset] = {
                name: {"mean": float(mean), "exact_mean": str(mean)}
                for name, mean in zip(ENDPOINTS, expected[subset])
            }
        report["finite_moments"][law] = entry
    file = RESULTS / "moments.json"
    file.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {file}, with {sum(x['states'] for x in report['tiny_checks'])} exact toy packets.",
          flush=True)


if __name__ == "__main__":
    run_moments()
