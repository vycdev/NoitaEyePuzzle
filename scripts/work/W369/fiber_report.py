"""Independent exact-fiber toy and selected importance-weight replay."""

from collections import Counter
from fractions import Fraction
from itertools import product
import json
from math import ceil, exp, fsum, log, log1p
from pathlib import Path
from statistics import median
import sys

from equal_replay import LENGTHS, PALETTE, PREFIX, panel_log_probabilities
from primary_report import read_table
from rank_report import compare, robust_rank

DRAWS = 4096
METRICS = ("full", "graph", "order")


def logmean(a, b):
    return max(a, b) + log1p(exp(-abs(a - b))) - log(2)


def ratio(values):
    return logmean(*values[:2]) - values[2]


def weights_summary(values):
    center = max(values)
    weights = [exp(x - center) for x in values]
    first = fsum(weights)
    second = fsum(x * x for x in weights)
    return log(first / len(values)) + center, first * first / second


def tiny_fiber(word):
    counts = Counter(zip(word, word[1:]))

    def visit(path):
        if len(path) == len(word):
            assert path[-1] == word[-1]
            yield tuple(path)
            return
        for a, b in counts:
            if a == path[-1] and counts[a, b]:
                counts[a, b] -= 1
                yield from visit(path + [b])
                counts[a, b] += 1

    return list(visit([word[0]]))


def tiny_probability(trail, q):
    weighted_strings = []
    for states in product(range(2), repeat=len(trail) - 1):
        mass = Fraction(1, 2)
        for i, (a, b) in enumerate(zip(trail, trail[1:])):
            state = states[i]
            w0, w1 = (3, 1) if state == 0 else (1, 3)
            normalizer = 41 * w0 + 42 * w1 - (w0 if a < 41 else w1)
            mass *= Fraction(w0 if b < 41 else w1, normalizer)
            if i:
                mass *= q if states[i - 1] != state else 1 - q
        weighted_strings.append(mass)
    return sum(weighted_strings)


def exact_toys():
    words = ((52, 0, 1, 52, 1, 0, 52), (52, 0, 52, 42, 0, 42, 1))
    fibers = [tiny_fiber(word) for word in words]
    assert all(len(fiber) > 1 for fiber in fibers)
    rates = (Fraction(1, 100), Fraction(1, 10), Fraction(11, 200))
    tables = [{trial: [tiny_probability(trial, q) for q in rates] for trial in fiber} for fiber in fibers]
    direct_totals = [Fraction(0), Fraction(0)]
    original_probabilities = []
    for left, right in product(*fibers):
        q0, q1, fixed = [a * b for a, b in zip(tables[0][left], tables[1][right])]
        mixture = (q0 + q1) / 2
        direct_totals[0] += mixture
        direct_totals[1] += fixed
        original_probabilities.append((mixture, fixed))
    graph_means = []
    for table in tables:
        graph_means.append([sum(items) / len(table) for items in zip(*table.values())])
    q0, q1, fixed = [a * b for a, b in zip(*graph_means)]
    estimate_ratio = ((q0 + q1) / 2) / fixed
    assert estimate_ratio == direct_totals[0] / direct_totals[1]
    conditional_null_mass_times_ratio = sum(
        (fixed / direct_totals[1]) * ((mixed / fixed) / estimate_ratio)
        for mixed, fixed in original_probabilities
    )
    assert conditional_null_mass_times_ratio == 1
    return {"panel_fiber_sizes": list(map(len, fibers)), "joint_exact_paths": len(original_probabilities)}


def audit_reference_trails(packets, rows, selected):
    errors = Counter()
    selected_packets = 0
    with open(selected, "rb") as stream:
        for row in rows:
            if int(row["index"]) >= 2:
                continue
            full = [0.0, 0.0, 0.0]
            marginalized = [0.0, 0.0, 0.0]
            audit_halves = [[0.0, 0.0, 0.0] for _ in range(2)]
            minimum_ess = DRAWS
            seen = set()
            for length in LENGTHS:
                original = stream.read(length)
                assert len(original) == length and original[:25] == PREFIX
                seen.update(original[1:])
                head_anchor = original[24:25]
                reference = Counter(zip(original[24:-1], original[25:]))
                for i, score in enumerate(panel_log_probabilities(original)):
                    full[i] += score
                values = [[], [], []]
                for _ in range(DRAWS):
                    sample = stream.read(length - 25)
                    augmented = head_anchor + sample
                    assert len(sample) == length - 25 and sample[-1] == original[-1]
                    assert Counter(zip(augmented, augmented[1:])) == reference
                    rendered = PREFIX + sample
                    for k, p in enumerate(panel_log_probabilities(rendered)):
                        values[k].append(p)
                for k, group in enumerate(values):
                    log_weight, ess = weights_summary(group)
                    minimum_ess = min(minimum_ess, ess)
                    marginalized[k] += log_weight
                    for h in range(2):
                        chunk = DRAWS // 2
                        audit_halves[h][k] += weights_summary(group[h * chunk:(h + 1) * chunk])[0]
            assert seen == PALETTE
            rebuilt = {
                "full": ratio(full), "graph": ratio(marginalized), "order": ratio(full) - ratio(marginalized),
                "half0": ratio(full) - ratio(audit_halves[0]), "half1": ratio(full) - ratio(audit_halves[1]),
                "min_ess": minimum_ess,
            }
            for key, value in rebuilt.items():
                difference = abs(value - float(row[key]))
                errors[key] = max(errors[key], difference)
                assert difference < (1e-7 if key == "min_ess" else 1e-9), (key, difference, row)
            selected_packets += 1
        assert not stream.read(1)
    assert selected_packets == packets
    return {"packets": selected_packets, "trails": selected_packets * 9 * DRAWS, "maximum_replay_error": dict(errors)}


def main():
    table, selected, output = sys.argv[1:]
    rows = read_table(table)
    assert len(rows) == 2048
    calibration = [row for row in rows if row["phase"] == "0"]
    assert len(calibration) == 1024
    cut = {metric: sorted(robust_rank(metric, row) for row in calibration)[973] for metric in METRICS}
    heldout = {}
    power = {}
    for arm, name in ((0, "mixture"), (1, "fixed")):
        subset = [row for row in rows if row["arm"] == str(arm) and row["phase"] == "1"]
        assert len(subset) == 512
        heldout[name] = subset
        power[name] = compare(subset, cut, METRICS)
    stability = {}
    for name, subset in heldout.items():
        differences = sorted(abs(float(row["half0"]) - float(row["half1"])) for row in subset)
        ess = [float(row["min_ess"]) for row in subset]
        qualified = sum(x >= 128 for x in ess)
        p95 = differences[ceil(0.95 * len(subset)) - 1]
        stability[name] = {
            "qualified_ess": qualified,
            "minimum_ess": min(ess),
            "median_minimum_ess": median(ess),
            "halves_median_difference": median(differences),
            "halves_95p_difference": p95,
            "means": {key: fsum(float(row[key]) for row in subset) / len(subset) for key in METRICS},
            "precision_passed": qualified >= ceil(0.95 * len(subset)) and median(differences) <= 0.10 and p95 <= 0.50,
        }

    all_precise = all(item["precision_passed"] for item in stability.values())
    powers = power["mixture"]["rates"]
    size = power["fixed"]["rates"]
    qualified = (all_precise and powers["full"]["calls"] - powers["order"]["calls"] >= 52
                 and size["full"]["calls"] <= 34 and size["order"]["calls"] <= 34)
    audit = audit_reference_trails(6, rows, selected)
    tiny = exact_toys()
    output_data = {
        "draws_per_panel": DRAWS,
        "trails": len(rows) * 9 * DRAWS,
        "power": power,
        "stability": stability,
        "conditioning_loss_qualified": qualified,
        "cutoffs": cut,
        "independent_replay": audit,
        "tiny_exact": tiny,
    }
    Path(output).write_text(json.dumps(output_data, indent=2) + "\n")


if __name__ == "__main__":
    main()
