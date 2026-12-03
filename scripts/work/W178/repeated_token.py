"""Replay the two short-form TO instances under the locked names."""

import json
from collections import Counter
from fractions import Fraction
from itertools import product
from time import perf_counter

import alias_bound
import independent
import screen


OUTPUT = screen.OUTPUT.with_name("repeated_token.json")


def repeats(bodies):
    observed = Counter()
    for body, long_at, gap in product(range(len(bodies)), screen.PLACEHOLDER_STARTS,
                                      screen.PLACEHOLDER_GAPS):
        i = long_at + len(screen.FIELDS[2]) + gap
        word = bodies[body][i:i + len(screen.FIELDS[3])]
        first = word[0] == word[5]
        second = word[1] == word[6]
        observed[first, second] += 1
    return observed


def forecast_detail(bodies, layout, cap):
    fields = independent.literal_replay(bodies, screen.FIELDS, layout, cap)
    issuer = fields[1]["glyphs"]
    short = fields[3]["glyphs"]
    letters = screen.FIELDS[0] + screen.FIELDS[1]
    decoder, _ = screen.chart_for(letters, fields[0]["glyphs"] + issuer)
    trained_omicron = issuer[8]
    forced = [short[i] == trained_omicron for i in (1, 6)]
    assert forced == [decoder.get(short[i]) == "Ο" for i in (1, 6)]
    return {"layout": layout, "cap": cap, "trained_omicron": trained_omicron,
            "short_omicrons": [short[1], short[6]], "short_taus": [short[0], short[5]],
            "short_o_forecasts": forced}


def controls():
    rows = []
    for case in range(16):
        layout, cap, positive, _, shared, _ = screen.make_plant(case)
        row = forecast_detail(positive, layout, cap)
        assert all(row["short_o_forecasts"])
        rows.append(row)
    layout, cap, positive, _, shared, _ = screen.make_plant(8)
    b, start = screen.field_coordinates(layout)[3]
    revised = [list(body) for body in positive]
    revised[b][start + 6] = shared["Ο"][1]
    assert all(map(screen.SUFFIX_SAMPLER.no_doubles, revised))
    changed = forecast_detail(revised, layout, cap)
    assert changed["short_o_forecasts"] == [True, False]
    assert screen.checked(revised)[2][layout] == screen.checked(positive)[2][layout]
    return rows, changed


def exact_rates():
    output = []
    for weights in ((1,), (1, 1), (1, 1, 1), (4, 2, 1)):
        prob = Fraction(sum(w**3 for w in weights), sum(weights)**3)
        total, agree = 0, 0
        for issuer, first, second in product(range(len(weights)), repeat=3):
            weight = weights[issuer] * weights[first] * weights[second]
            total += weight
            if issuer == first == second:
                agree += weight
        assert Fraction(agree, total) == prob
        output.append({"weights": weights, "both_forced": [prob.numerator, prob.denominator]})
    return output


def main():
    utc, started = screen.utc_now(), perf_counter()
    assert (screen.FIELDS[0] + screen.FIELDS[1]).count("Ο") == 1
    assert "Τ" not in screen.FIELDS[0] + screen.FIELDS[1]
    assert screen.FIELDS[1][8] == "Ο" and screen.FIELDS[3][:2] == screen.FIELDS[3][5:] == "ΤΟ"
    known, one_changed = controls()
    csv = screen.csv_bodies(screen.CSV_PATH)
    physical = screen.physical_bodies(screen.JSON_PATH, screen.NAMES)
    assert csv == physical
    repeat_counts = repeats(physical)
    observed, witnesses = alias_bound.indexed(tuple(map(bytes, physical)))
    assert sum(repeat_counts.values()) == 90 and len(witnesses) == 3
    details = [forecast_detail(physical, layout, row[0]) for layout, row in sorted(witnesses.items())]
    info = {"start_utc": utc, "end_utc": screen.utc_now(),
            "elapsed_seconds": perf_counter() - started,
            "short_shape_counts": [[*key, value] for key, value in sorted(repeat_counts.items())],
            "all_gap_count": observed,
            "qualified_all_gap_witnesses": details,
            "both_short_o_forced": sum(all(row["short_o_forecasts"]) for row in details),
            "controls": known, "one_o_untrained": one_changed, "exact_rates": exact_rates()}
    OUTPUT.write_text(json.dumps(info, ensure_ascii=False, separators=(",", ":")) + "\n",
                      encoding="utf-8")
    print(json.dumps({key: info[key] for key in ("elapsed_seconds", "short_shape_counts",
                                               "qualified_all_gap_witnesses", "both_short_o_forced")},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
