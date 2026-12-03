"""Exact joint screens for W086's predeclared trailer and twin-pupil alternatives."""

import json
from collections import Counter
from fractions import Fraction
from math import prod
from time import perf_counter

from terminal import NAMES, eligible, load_csv, probability, synthetic, write_result

WIDTHS = (2, 4, 8)
PAIRS = ((0, 1), (0, 2), (1, 2))
WIDTH_NAMES = tuple(f"last_{width}" for width in WIDTHS)
PAIR_NAMES = ("1=2 only", "1=3 only", "2=3 only")
TRAILER_VECTORS = ((1, 1, 1), (0, 1, 1), (0, 0, 1), (0, 0, 0))
PAIR_VECTORS = ((1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0))
PAIR_BACKGROUND = (7, 13, 19, 27, 38, 42, 59)
FAMILY_ALPHA = Fraction(1, 40)
OTHER = 3


def category_tallies(panels, classify):
    details = []
    for name in NAMES:
        pool, terminal_category, terminal_details = classify(panels[name])
        counts = [0] * 4
        for category in pool:
            counts[category] += 1
        details.append({"panel": name, "pool_category_counts": counts,
                        "terminal_category": terminal_category, **terminal_details})
    return details


def grade(details, vectors, settings):
    """Expand the three-variate count polynomial over independent panel pools."""
    coefficients = {(0, 0, 0): 1}
    for panel in details:
        expanded = Counter()
        for (x, y, z), ways in coefficients.items():
            for count, (i, j, k) in zip(panel["pool_category_counts"], vectors):
                if count:
                    expanded[x + i, y + j, z + k] += ways * count
        coefficients = expanded
    denominator = prod(sum(panel["pool_category_counts"]) for panel in details)
    assert sum(coefficients.values()) == denominator
    observed = [sum(vectors[panel["terminal_category"]][axis] for panel in details)
                for axis in range(3)]
    tails = []
    for axis in range(3):
        distribution = [0] * (len(details) + 1)
        for score, ways in coefficients.items():
            distribution[score[axis]] += ways
        tails.append([sum(distribution[hits:]) for hits in range(len(distribution))])

    outcomes = []
    for axis, setting in enumerate(settings):
        hits = observed[axis]
        cutoff = tails[axis][hits]
        adjusted = sum(ways for scores, ways in coefficients.items()
                       if any(score >= 4 and tails[index][score] <= cutoff
                              for index, score in enumerate(scores)))
        outcomes.append({"setting": setting, "observed_hits": hits,
                         "expected_hits": sum(score[axis] * ways for score, ways in coefficients.items())
                                          / denominator,
                         "marginal_tail": probability(cutoff, denominator),
                         "joint_tail_with_hit_bar": probability(adjusted, denominator) if hits >= 4 else None,
                         "passes": hits >= 4 and Fraction(adjusted, denominator) <= FAMILY_ALPHA})
    return {"settings": outcomes, "panels": details, "support_size": len(coefficients),
            "joint_null": [[list(score), ways] for score, ways in sorted(coefficients.items())]}


def trailer_categories(cells):
    def category(window):
        for index, width in enumerate(WIDTHS):
            if any(cell.uniform for cell in window[-width:]):
                return index
        return OTHER

    length = max(WIDTHS)
    final = cells[-length:]
    orientations = tuple(cell.orientation for cell in final)
    pool = []
    for begin in range(25, len(cells) - length + 1):
        window = cells[begin:begin + length]
        if tuple(cell.orientation for cell in window) == orientations:
            pool.append(category(window))
    terminal = category(final)
    assert pool[-1] == terminal
    return pool, terminal, {"terminal_index": cells[-1].index,
                            "orientation_pattern": list(orientations),
                            "terminal_window_members": [[cell.index, cell.digits]
                                                        for cell in final if cell.uniform]}


def pair_category(digits):
    if len(set(digits)) == 2:
        return next(index for index, (left, right) in enumerate(PAIRS) if digits[left] == digits[right])
    return OTHER


def pair_categories(cells):
    pool = [pair_category(cell.digits) for cell in eligible(cells)]
    terminal = cells[-1]
    category = pair_category(terminal.digits)
    assert pool[-1] == category
    return pool, category, {"terminal_index": terminal.index, "terminal_digits": terminal.digits}


def trailer_screen(panels):
    return grade(category_tallies(panels, trailer_categories), TRAILER_VECTORS, WIDTH_NAMES)


def pair_screen(panels):
    return grade(category_tallies(panels, pair_categories), PAIR_VECTORS, PAIR_NAMES)


def trailer_controls():
    planted = trailer_screen(synthetic((1, 2, 4, 7)))
    middle = trailer_screen(synthetic((12, 12, 12, 12)))
    assert [row["observed_hits"] for row in planted["settings"]] == [1, 2, 4]
    assert [row["passes"] for row in planted["settings"]] == [False, False, True]
    assert all(row["observed_hits"] == 0 and not row["passes"] for row in middle["settings"])
    return {"plant_offsets_1_2_4_7": planted, "middle_offset_12": middle}


def pair_controls():
    controls = {}
    for index, pair in enumerate(PAIRS):
        exceptional = next(column for column in range(3) if column not in pair)
        markers = [int("".join(str(digit + (column == exceptional)) for column in range(3)), 5)
                   for digit in range(4)]
        assert len(set(markers)) == 4
        planted = pair_screen(synthetic((0, 0, 0, 0), markers, PAIR_BACKGROUND))
        middle = pair_screen(synthetic((12, 12, 12, 12), markers, PAIR_BACKGROUND))
        assert [row["passes"] for row in planted["settings"]] == [axis == index for axis in range(3)]
        assert planted["settings"][index]["observed_hits"] == 4
        assert all(row["observed_hits"] == 0 and not row["passes"] for row in middle["settings"])
        assert planted["joint_null"] == middle["joint_null"]
        controls[PAIR_NAMES[index]] = {"marker_values": markers, "terminal": planted, "middle": middle}
    return controls


def main():
    start = perf_counter()
    all_triples = (f"{a}{b}{c}" for a in range(5) for b in range(5) for c in range(5))
    assert Counter(map(pair_category, all_triples)) == {0: 20, 1: 20, 2: 20, 3: 65}
    a_controls = trailer_controls()
    b_controls = pair_controls()
    panels = load_csv()
    a_result = trailer_screen(panels)
    b_result = pair_screen(panels)
    result = {"family_menu_sizes": [3, 3], "family_alpha": float(FAMILY_ALPHA),
              "trailer": a_result, "trailer_controls": a_controls,
              "pair": b_result, "pair_controls": b_controls,
              "elapsed_seconds": perf_counter() - start}
    write_result("followups.json", result)
    print(json.dumps({family: result[family]["settings"] for family in ("trailer", "pair")}, indent=2))


if __name__ == "__main__":
    main()
