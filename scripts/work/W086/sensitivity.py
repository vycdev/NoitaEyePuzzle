"""W086 exact conditional sensitivity under the saved orientation and geometry pools."""

import json
from fractions import Fraction
from itertools import combinations
from math import comb, prod
from time import perf_counter

from terminal import RESULTS, count_polynomial, write_result


def first_crossing(coefficients, alpha):
    denominator = sum(coefficients)
    return next((hits for hits, ways in enumerate(coefficients) if hits >= 4 and ways
                 and sum(coefficients[hits:]) <= alpha * denominator), None)


def joint_thresholds(family):
    points = [(tuple(scores), weight) for scores, weight in family["joint_null"]]
    panel_count = len(family["panels"])
    denominator = sum(weight for _, weight in points)
    tails = [[sum(weight for point, weight in points if point[axis] >= hits)
              for hits in range(panel_count + 2)] for axis in range(3)]
    output = []
    for axis, tail in enumerate(tails):
        threshold = None
        for hits in range(4, panel_count + 1):
            if tail[hits] == tail[hits + 1]:
                continue
            adjusted = sum(weight for scores, weight in points
                           if any(count >= 4 and tails[i][count] <= tail[hits] for i, count in enumerate(scores)))
            if 40 * adjusted <= denominator:
                threshold = hits
                break
        output.append((threshold, Fraction(tail[threshold], denominator) if threshold is not None else Fraction(0)))
    return output


def force_probability(counts, forced, threshold):
    if threshold is None:
        return Fraction(0)
    remaining = [counts[panel] for panel in range(len(counts)) if panel not in forced]
    weights, denominator = count_polynomial(remaining)
    return Fraction(sum(weights[max(0, threshold - len(forced)):]), denominator)


def mask_routes(counts):
    weights = []
    for mask in range(1 << len(counts)):
        weight = prod(hits if mask & (1 << panel) else total - hits
                      for panel, (hits, total) in enumerate(counts))
        if weight:
            weights.append((mask, bin(mask).count("1"), weight))
    return weights


def conditional_check(weights, forced, threshold):
    required = sum(1 << panel for panel in forced)
    surviving = [(score, weight) for mask, score, weight in weights if mask & required == required]
    total = sum(weight for _, weight in surviving)
    accepted = sum(weight for score, weight in surviving if threshold is not None and score >= threshold)
    return Fraction(accepted, total)


def fraction_value(value):
    return {"numerator": value.numerator, "denominator": value.denominator, "p": float(value)}


def calibrate(setting, counts, threshold, original_null):
    support = [panel for panel, (hits, _) in enumerate(counts) if hits > 0]
    weights = mask_routes(counts)
    assert force_probability(counts, (), threshold) == original_null == conditional_check(weights, (), threshold)
    out = []
    for forced_count in (4, 6):
        powers = []
        for forced in combinations(support, forced_count):
            power = force_probability(counts, forced, threshold)
            assert power == conditional_check(weights, forced, threshold)
            if threshold is not None and forced_count >= threshold:
                assert power == 1
            powers.append(power)
        assert len(powers) == comb(len(support), forced_count)
        out.append({"forced_panels": forced_count, "subset_count": len(powers),
                    "min": fraction_value(min(powers)) if powers else None,
                    "mean": fraction_value(sum(powers) / len(powers)) if powers else None,
                    "max": fraction_value(max(powers)) if powers else None})
    return {"setting": setting, "observed_pool_counts": counts,
            "panels_with_any_eligible_hit": len(support), "least_passing_score": threshold,
            "null_rejection_probability": fraction_value(original_null), "forced_panel_power": out}


def binary_setting(setting, receipt, member_key, alpha):
    counts = [(row[member_key], row["pool_size"]) for row in receipt["panels"]]
    coefficients = receipt["null_coefficients"]
    threshold = first_crossing(coefficients, alpha)
    null_rate = Fraction(sum(coefficients[threshold:]), sum(coefficients)) if threshold is not None else Fraction(0)
    return calibrate(setting, counts, threshold, null_rate)


def multi_setting(receipt, categories):
    output = []
    for row, category, (threshold, null_rate) in zip(receipt["settings"], categories, joint_thresholds(receipt)):
        pools = [row["pool_category_counts"] for row in receipt["panels"]]
        counts = [(sum(pool[index] for index in category), sum(pool)) for pool in pools]
        output.append(calibrate(row["setting"], counts, threshold, null_rate))
    return output


def main():
    start = perf_counter()
    example = [(1, 2)] * 4 + [(1, 3), (2, 5), (1, 4)]
    forced = (0, 1, 2, 3)
    expected = 1 - Fraction(2, 3) * Fraction(3, 5) * Fraction(3, 4)
    assert expected == force_probability(example, forced, 5) == conditional_check(mask_routes(example), forced, 5)
    t, f, g = (json.loads((RESULTS / file).read_text(encoding="utf-8"))
               for file in ("terminal.json", "followups.json", "geometry.json"))
    rows = [binary_setting("terminal uniform", t["primary"], "member_count", Fraction(1, 20))]
    rows.extend(multi_setting(f["trailer"], ((0,), (0, 1), (0, 1, 2))))
    rows.extend(multi_setting(f["pair"], ((0,), (1,), (2,))))
    rows.append(binary_setting("closing physical row pair", g["closing_row"], "marker_count", Fraction(1, 160)))
    result = {"settings": rows,
              "matched_forced_subsets_checked": sum(row["subset_count"] for setting in rows
                                                    for row in setting["forced_panel_power"]),
              "elapsed_seconds": perf_counter() - start}
    write_result("sensitivity.json", result)
    for setting in rows:
        print(setting["setting"], setting["least_passing_score"], setting["panels_with_any_eligible_hit"],
              [(row["subset_count"], row["min"]["p"] if row["min"] else None,
                row["mean"]["p"] if row["mean"] else None, row["max"]["p"] if row["max"] else None)
               for row in setting["forced_panel_power"]])


if __name__ == "__main__":
    main()
