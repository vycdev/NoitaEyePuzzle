"""Price reset-offset errors and check equivalence in raw deck units."""

from collections import Counter, defaultdict
from itertools import permutations

from reset_screen import (
    ANSWERS, PUBLIC, RECEIPT, RESULTS, SEAL, SEALED_OUTPUT, Budget,
    actions_from, consensus, digest, dump, literal_join, load, physical_replay,
)
from screen import independent_menu

CALIBRATION = RESULTS / "calibration.json"


def record(candidates, expected):
    return {
        "survivors": len(candidates),
        "true_survives": expected in candidates,
        "empty": not candidates,
        "correct_unique": candidates == [expected],
        "wrong_unique": len(candidates) == 1 and expected not in candidates,
    }


def raw_census(entry):
    """Enumerate in physical coordinates, without gauge anchors or a chart scale."""
    q = entry["q"]
    assert q == 5
    left, right = entry["windows"]
    out = {}
    labels = left["seen"] + right["seen"]
    identity = list(range(q))
    for selectors in permutations(range(1, q), 4):
        left_legal = []
        use = (q, entry["slopes"], selectors, identity)
        for reset in range(q):
            coords = physical_replay(*use, left["actions"], reset)[:len(left["seen"])]
            if literal_join(q, left["seen"], coords):
                left_legal.append((reset, coords))
        for candidate in independent_menu(right["actions"], 5):
            for right_reset in range(q):
                right_coords = physical_replay(*use, candidate, right_reset)[:len(right["seen"])]
                for left_reset, left_coords in left_legal:
                    if literal_join(q, labels, left_coords + right_coords):
                        word = "".join(map(str, candidate))
                        by_hint = out.setdefault(word, Counter())
                        by_hint[(right_reset - left_reset) % q] += 1
    return out


def lifting_counts(models, q):
    out = Counter()
    for model in models:
        if model["delta"] == 0:
            out[0] += q * (q - 1)
        else:
            for hint in range(1, q):
                out[hint] += q
    return out


def materialize_raw(entry, candidate, model, raw):
    q = entry["q"]
    left, right = entry["windows"]
    selectors = model["key"][:4]
    resets = [-selectors[left["actions"][0]] % q, model["key"][-1]]
    actions = [left["actions"], actions_from(candidate)]
    chart = {}
    identity = list(range(q))
    for cut, seq, reset in zip(entry["windows"], actions, resets):
        coordinates = physical_replay(q, entry["slopes"], selectors, identity, seq, reset)
        chart.update(zip(cut["seen"], coordinates))
    chart.update(zip(sorted(set(identity) - chart.keys()), sorted(set(identity) - set(chart.values()))))
    assert len(chart) == len(set(chart.values())) == q
    normalized = model["delta"]
    scale = raw * pow(normalized, -1, q) % q if normalized else q - 1
    assert scale
    shift = 1
    transformed = [(scale * chart[glyph] + shift) % q for glyph in range(q)]
    transformed_selectors = [scale * selector % q for selector in selectors]
    transformed_resets = [(scale * reset + shift) % q for reset in resets]
    assert (transformed_resets[1] - transformed_resets[0]) % q == raw
    for cut, seq, reset in zip(entry["windows"], actions, transformed_resets):
        labels = physical_replay(q, entry["slopes"], transformed_selectors, transformed, seq, reset)
        assert labels[:len(cut["seen"])] == cut["seen"]
    return sum(map(len, actions))


def point_decisions(entry, fits, expected):
    q = entry["q"]
    hint = entry["relative_reset"]
    offsets = {candidate: {model["delta"] for model in models} for candidate, models in fits.items()}
    inverted = defaultdict(list)
    for candidate, values in sorted(offsets.items()):
        for value in values:
            inverted[value].append(candidate)
    sole_true = inverted[hint] == [expected]
    for value in range(q):
        direct = sorted(candidate for candidate, values in offsets.items() if value in values)
        assert inverted[value] == direct
    profile = {}
    for value in range(q):
        difference = (value - hint + q // 2) % q - q // 2
        profile[difference] = record(inverted[value], expected)
    return profile, inverted, sole_true


def band_decision(fits, hint, center, radius, q, expected, withheld, sole_true):
    band = {(hint + center + j) % q for j in range(-radius, radius + 1)}
    eligible = {candidate: [model["forecast"] for model in models if model["delta"] in band]
                for candidate, models in fits.items()}
    words = sorted(candidate for candidate, forecasts in eligible.items() if forecasts)
    forecast = consensus([forecast for forecasts in eligible.values() for forecast in forecasts], len(withheld))
    outcome = record(words, expected)
    return {
        **outcome, "reversed_unique": sole_true and not outcome["correct_unique"],
        "forecast_named": sum(glyph is not None for glyph in forecast),
        "forecast_correct": sum(a == b for a, b in zip(forecast, withheld)),
    }


def run():
    main = load(RECEIPT)
    budget = Budget(main["timing"]["cpu_seconds"])
    assert load(SEAL) == main["seal"] == {"public": digest(PUBLIC), "forecasts": digest(SEALED_OUTPUT)}
    public = {entry["case"]: entry for entry in load(PUBLIC)}
    forecasts, truths = load(SEALED_OUTPUT), load(ANSWERS)
    point_totals = defaultdict(Counter)
    band_totals = defaultdict(Counter)
    raw_totals = defaultdict(Counter)
    tiny_tests = 0
    lift_checks = 0
    lift_glyphs = 0
    calibration_count = 0
    detailed = {}
    for name, actual in truths.items():
        expected = "".join(map(str, actual["actions"][1]))
        for arm, packet in actual["packets"].items():
            entry = public[packet["id"]]
            q, hint = entry["q"], entry["relative_reset"]
            sealed = forecasts[packet["id"]]
            fits = sealed["fits"]
            raw = (actual["resets"][1] - actual["resets"][0]) % q
            if q == 5:
                brute = raw_census(entry)
                assert brute == {word: lifting_counts(models, q) for word, models in fits.items()}
                tiny_tests += 106 * 5
                continue
            left, right = entry["windows"]
            second_selector = actual["selectors"][left["actions"][1]]
            raw_to_gauge = entry["slopes"][left["actions"][0]] * pow(second_selector, -1, q) % q
            assert raw * raw_to_gauge % q == hint
            calibration_count += 1
            by_difference, inverse, sole_true = point_decisions(entry, fits, expected)
            assert inverse[hint] == sealed["settings"]["true"]["words"]
            assert inverse[(hint + 1) % q] == sealed["settings"]["plus_one"]["words"]
            withheld = actual["emissions"][1][len(right["seen"]):]
            bands = {}
            for center in (-1, 0, 1):
                for radius in (1, 2, 4):
                    label = f"{center:+d}/{radius}"
                    decision = band_decision(fits, hint, center, radius, q, expected, withheld, sole_true)
                    assert not sole_true or decision["correct_unique"] or decision["reversed_unique"]
                    if arm != "three":
                        assert decision["true_survives"]
                    bands[label] = decision
                    band_totals[arm, label].update(decision)
            raw_words = []
            for candidate, models in sorted(fits.items()):
                eligible = [model for model in models if bool(raw) == bool(model["delta"])]
                if eligible:
                    raw_words.append(candidate)
                    for model in eligible:
                        lift_glyphs += materialize_raw(entry, candidate, model, raw)
                        lift_checks += 1
            for scope in (name[:2], "all"):
                for difference, outcome in by_difference.items():
                    point_totals[scope, arm, str(difference)].update(outcome)
                raw_totals[scope, arm].update(record(raw_words, expected))
            detailed[f"{name}/{arm}"] = {
                "nonempty_points": {str(k): v for k, v in by_difference.items() if not v["empty"]},
                "bands": bands, "raw_words": raw_words, "raw_reset": raw,
            }
    dump(CALIBRATION, {
        "points": {"/".join(key): dict(counter) for key, counter in point_totals.items()},
        "bands": {"/".join(key): dict(counter) for key, counter in band_totals.items()},
        "raw": {"/".join(key): dict(counter) for key, counter in raw_totals.items()},
        "tiny_word_offset_checks": tiny_tests, "physical_lifts": lift_checks, "physical_lift_glyphs": lift_glyphs,
        "selector_calibrations": calibration_count, "cases": detailed, "timing": budget.timing(),
    })
    print(f"Calibration replayed {lift_checks} full-size raw lifts and {tiny_tests} tiny word-offset counts.")


if __name__ == "__main__":
    run()
