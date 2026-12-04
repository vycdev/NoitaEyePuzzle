"""Refine W197 cue accuracy and bound sensitivity to signed error directions."""

from collections import Counter
from itertools import product
from time import perf_counter

import cue_tables as grid
import endpoint_screen as model
import no_repeat_cues
from verify_cues import ERROR_PAIRS, independent_tail, qualification_dp, quality_cases

w177 = model.w177
MODES = ("symmetric2", "worst1", "worst2")
ACCURACY = range(800, 1001)
EXACT_MASKS = tuple(product((False, True), repeat=2))


def recovered_cases(stem, pins):
    """Reuse independently replayed and pinned public cue decisions."""
    files = model.paths(stem)
    files["cue_table"] = grid.table_path(stem)
    assert pins == {name: w177.digest(path) for name, path in files.items()}
    packet = {p["id"]: p for p in w177.read(files["public"])}
    forecast = {p["id"]: p["predictions"] for p in w177.read(files["cue_table"])["packets"]}
    base = {p["id"]: p["menus"] for p in w177.read(files["seal"])["packets"]}
    groups = {}
    for expected in w177.read(files["truth"])["packets"]:
        ident = expected["id"]
        tracts = expected["tracts"]
        target = [menu.index(window) for menu, window in zip(base[ident], tracts)]
        true = [*target, 1 << expected["tuple_index"]]
        group = groups.setdefault(expected["seed"], {})
        group[expected["arm"]] = {"packet": packet[ident], "cue": forecast[ident], "truth": true, "tracts": tracts}
    cases, _ = quality_cases(groups, "joint2")
    return cases


def shell_extremes(cases, radius):
    out = []
    for case in cases:
        choices = []
        for exact in EXACT_MASKS:
            item = [record for signs, record in zip(ERROR_PAIRS, case["outcomes"])
                    if max(map(abs, signs)) <= radius and tuple(s == 0 for s in signs) == exact]
            assert item
            vector = (min(r[0] for r in item), max(r[1] for r in item), max(r[2] for r in item))
            choices.append(vector)
        out.append(choices)
    return out


def scenarios(cases, mode):
    if mode == "symmetric2":
        return [r["outcomes"] for r in cases], tuple((a == 0, b == 0) for a, b in ERROR_PAIRS), 4
    return shell_extremes(cases, int(mode[-1])), EXACT_MASKS, 1


def refine(cases, mode, needed):
    outcomes, masks, support_size = scenarios(cases, mode)
    rates = []
    for k in ACCURACY:
        exact, miss = k * support_size, 1000 - k
        weights = [(exact if first else miss) * (exact if second else miss) for first, second in masks]
        distributions = []
        for observed in outcomes:
            dist = Counter()
            for vector, weight in zip(observed, weights):
                if weight:
                    dist[tuple(vector)] += weight
            assert sum(dist.values()) == (1000 * support_size) ** 2
            distributions.append(dist)
        numerator, denom = qualification_dp(distributions, needed, 4)
        assert independent_tail(distributions, needed) == (numerator, denom)
        rates.append({"p": k / 1000, "probability": numerator / denom,
                      "qualifies": numerator * 10 >= denom * 9})
    return rates


def main():
    started = perf_counter()
    first = w177.read(model.RESULTS / "cue_quality.json")
    second = w177.read(model.RESULTS / "no_repeat_cues.json")
    packets = {}
    for stem, sample in first["cohorts"].items():
        old = sample["modes"]["joint2"]
        cases = recovered_cases(stem, sample["pins"])
        assert [r["outcomes"] for r in cases] == [
            list(map(tuple, r["outcomes"])) for r in old["cases"]]
        packets[stem] = (cases, sample["needed"], old["curves"]["2"])
    for stem, sample in second["cohorts"].items():
        assert stem in no_repeat_cues.COHORTS
        packets[stem] = (recovered_cases(stem, sample["pins"]), sample["required"], sample["conditional"])
    curves = {}
    original_checks = 0
    for stem, (cases, needed, original) in packets.items():
        curves[stem] = {mode: refine(cases, mode, needed) for mode in MODES}
        sym = {r["p"]: r["probability"] for r in curves[stem]["symmetric2"]}
        for row in original:
            if row["p"] in sym:
                assert row["probability"] == sym[row["p"]]
                original_checks += 1
        for base, one, two in zip(*(curves[stem][mode] for mode in MODES)):
            assert two["probability"] <= base["probability"]
            assert two["probability"] <= one["probability"]
    minima = {}
    later_failures = {}
    for mode in MODES:
        passed = [all(curves[stem][mode][i]["qualifies"] for stem in curves)
                  for i in range(len(ACCURACY))]
        first_index = next((i for i, status in enumerate(passed) if status), None)
        minima[mode] = ACCURACY[first_index] / 1000 if first_index is not None else None
        later_failures[mode] = [ACCURACY[i] / 1000 for i in range(first_index + 1, len(passed))
                                if not passed[i]] if first_index is not None else []
    at_90 = {stem: {mode: rows[100]["probability"] for mode, rows in runs.items()}
             for stem, runs in curves.items()}
    summary = {"minimum_grid_p": minima, "later_grid_failures": later_failures,
               "probabilities_at_p90": at_90, "verified_original_grid_points": original_checks,
               "independent_polynomial_checks": len(packets) * len(MODES) * len(ACCURACY)}
    w177.write(model.RESULTS / "accuracy_bound.json", {"protocol": grid.section_pin(6),
                                                     **summary, "curves": curves})
    print(w177.json.dumps({**summary, "wall_seconds": perf_counter() - started}, indent=2))


if __name__ == "__main__":
    main()
