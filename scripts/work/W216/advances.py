"""W216 follow-up A: exact fixed advances with shared or individual tail placement."""

from collections import Counter, defaultdict
from itertools import combinations, product
from random import Random
from time import perf_counter

from replay import HOLDOUT, LENGTHS, NAMES, RANKS, TRAIN, core_positions, equality_kernel
from screen import (
    MENU, ORDERS, OUT, PAIRS, assignment, bind, fill_body, has_no_double,
    read_csv, shuffle_bodies, without_frame, write_json,
)


def occurrences(tail, settings, clauses):
    stages = Counter()
    complete = []
    nulli_start = 0 if clauses[0] == "NULLIERGO" else len(clauses[0])
    nulli_end = nulli_start + len("NULLIERGO")
    clauses_end = len(clauses[0]) + len(clauses[1])
    for _, gap1, gap2, trailing, points, ll in settings:
        slope = (tail[ll + 1] - tail[ll]) % 83
        if bind(tail, points[nulli_start:nulli_end], slope) is None:
            continue
        stages["nulli"] += 1
        if bind(tail, points[:clauses_end], slope) is None:
            continue
        stages["both_clauses"] += 1
        chart = bind(tail, points, slope)
        if chart is None:
            continue
        stages["all_three"] += 1
        ranks = tuple(chart[letter] for letter in sorted(chart))
        relative = tuple((rank - chart["D"]) % 83 for rank in ranks)
        complete.append(((slope, gap1, gap2, trailing), ranks, relative, points))
    return dict(stages), complete


def brute_occurrences(tail, settings):
    found = set()
    for _, gap1, gap2, trailing, points, ll in settings:
        letters = tuple(letter for _, letter in points)
        for slope in range(83):
            if (tail[ll] - slope * ll) % 83 != (tail[ll + 1] - slope * (ll + 1)) % 83:
                continue
            corrected = tuple((tail[i] - slope * i) % 83 for i, _ in points)
            if equality_kernel(letters, corrected):
                found.add((slope, gap1, gap2, trailing))
    return found


def holdout_distinct(group, relaxed):
    eligible = {name: rows for name, rows in group.items()
                if name in HOLDOUT and any(outside >= 8 for _, outside, _ in rows)}
    if relaxed:
        return len({rows[0][2] for rows in eligible.values()})
    return len({tail for rows in eligible.values() for _, outside, tail in rows if outside >= 8})


def collapse(groups, relaxed):
    best = pair_rows = qualifying = 0
    evidence = []
    for key, group in groups.items():
        training = sorted(set(TRAIN).intersection(group))
        pairs = tuple(combinations(training, 2))
        if not pairs:
            continue
        pair_rows += len(pairs)
        distinct = holdout_distinct(group, relaxed)
        best = max(best, distinct)
        if distinct >= 2:
            qualifying += len(pairs)
            evidence.append({"group": key, "training_pairs": pairs, "placements": {
                name: [[setting, credit] for setting, credit, _ in placements]
                for name, placements in group.items()
            }})
    return {"train_rows": pair_rows, "qualified_rows": qualifying, "max_credit": best,
            "qualified": evidence}


def scan(bodies, cores, audit=False):
    results = {}
    for order, all_settings in MENU.items():
        settings = all_settings[:len(all_settings) // 2]
        common = defaultdict(lambda: defaultdict(list))
        relative = defaultdict(lambda: defaultdict(list))
        panel_stages = {}
        local = {}
        for name, body in bodies.items():
            tail = body[-40:]
            stages, hits = occurrences(tail, settings, ORDERS[order])
            if audit:
                assert {row[0] for row in hits} == brute_occurrences(tail, settings)
            panel_stages[name] = stages
            if hits:
                local[name] = []
            for setting, ranks, normalized, points in hits:
                outside = sum(len(body) - 40 + i not in cores[name] for i, _ in points)
                common[setting, ranks][name].append((setting, outside, tail[points[0][0]:]))
                relative[setting[0], normalized][name].append((setting, outside, tail))
                local[name].append({"setting": setting, "ranks_in_letter_order": ranks, "outside": outside})
        results[order] = {"stages": panel_stages, "local": local,
                          "common": collapse(common, False), "private": collapse(relative, True)}
    return results


def random_plant(rng, index, private):
    slope = rng.randint(2, 82)
    training = PAIRS[index]
    planted = (*training, *HOLDOUT)
    letter_order = sorted(set("".join(ORDERS["documented"])))
    layouts = {}
    for k, name in enumerate(planted):
        if private:
            gap1 = 1 + (index + 2 * k) % 12
            gap2 = (index + 2 * k) % 4
            trailing = (0, 4, 8)[(index + k) % 3] if name in TRAIN else 0
            gap1 = min(gap1, 20 - gap2 - trailing)
        else:
            gap1, gap2, trailing = index + 1, index % 4, 0
        layouts[name] = (gap1, gap2, trailing)
    phases = dict(zip(planted, rng.sample(RANKS, len(planted)))) if private else dict.fromkeys(planted, 0)
    for _ in range(10_000):
        chart = dict(zip(letter_order, rng.sample(RANKS, len(letter_order))))
        outlines = {}
        for name, gaps in layouts.items():
            outlines[name] = {i: (chart[letter] + phases[name] + slope * i) % 83
                              for i, letter in assignment(ORDERS["documented"], *gaps)}
        if all(all(outline.get(i + 1) != glyph for i, glyph in outline.items()) for outline in outlines.values()):
            break
    else:
        raise RuntimeError("no supplied advance plant chart")
    # Force distinct raw complete tails even for a shared placement.
    if not private:
        first_outline = outlines[planted[0]]
        marker = next(i for i in range(min(first_outline), 40) if i not in first_outline)
        choices = [glyph for glyph in RANKS
                   if glyph not in (first_outline.get(marker - 1), first_outline.get(marker + 1))]
        for name, marker_glyph in zip(planted, rng.sample(choices, len(planted))):
            outlines[name][marker] = marker_glyph
    bodies = {}
    for name, length in zip(NAMES, LENGTHS):
        prescribed = {length - 40 + i: glyph for i, glyph in outlines.get(name, {}).items()}
        bodies[name] = fill_body(rng, length, prescribed | {0: 66})
    return bodies, slope, training, chart, layouts, phases


def plant_checks(cores):
    rng = Random(2161207)
    samples = []
    for private, index in product((False, True), range(12)):
        bodies, slope, training, chart, layouts, phases = random_plant(rng, index, private)
        result = scan(bodies, cores, audit=True)["documented"]
        law = "private" if private else "common"
        assert result[law]["max_credit"] >= 2
        if private:
            assert len(set(phases.values())) == 5
            assert not result["common"]["qualified_rows"]
        for name, gaps in layouts.items():
            tail = bodies[name][-40:]
            found = next(row for row in result["local"][name] if row["setting"] == (slope, *gaps))
            expected = tuple((chart[letter] + phases[name]) % 83 for letter in sorted(chart))
            assert found["ranks_in_letter_order"] == expected
            for i, letter in assignment(ORDERS["documented"], *gaps):
                assert (tail[i] - slope * i - phases[name]) % 83 == chart[letter]
                assert (chart[letter] + phases[name] + slope * i) % 83 == tail[i]
        samples.append({"law": law, "slope": slope, "training": training,
                        "layouts": layouts, "phases": phases,
                        "common_credit": result["common"]["max_credit"],
                        "private_credit": result["private"]["max_credit"]})
    return samples


def rotating_null(bodies, rng):
    altered = {}
    for name, body in bodies.items():
        prefix, tail = body[:-40], body[-40:]
        eligible = []
        for i in range(40):
            rotated = tail[i:] + tail[:i]
            if prefix[-1] != rotated[0] and has_no_double(rotated):
                eligible.append(rotated)
        assert tail in eligible
        altered[name] = prefix + rng.choice(eligible)
    return altered


def maxima(result, order_names):
    return max(result[order][law]["max_credit"] for order in order_names for law in ("common", "private"))


def null_study(bodies, cores, eye_score, seed, rotate):
    rng = Random(seed)
    scores = Counter()
    stages = Counter()
    attempt_max = 0
    for _ in range(399):
        if rotate:
            null = rotating_null(bodies, rng)
        else:
            null, attempts = shuffle_bodies(bodies, rng, False)
            attempt_max = max(attempt_max, attempts)
        result = scan(null, cores)
        scores[maxima(result, ORDERS)] += 1
        stages[tuple(sum(panel.get(stage, 0) for panel in result[order]["stages"].values())
                     for order in ORDERS for stage in ("nulli", "both_clauses", "all_three"))] += 1
    return {"scores": dict(scores), "seed": seed, "attempt_max": attempt_max,
            "stage_histogram": [[row, count] for row, count in sorted(stages.items())],
            "p_numerator": 1 + sum(n for k, n in scores.items() if k >= eye_score),
            "p_denominator": 400}


def main():
    start = perf_counter()
    cores = core_positions()
    plants = plant_checks(cores)
    print(f"{len(plants)} full-size follow-up plants complete", flush=True)
    bodies = without_frame(read_csv(False))
    eye = scan(bodies, cores, audit=True)
    print(f"Eye advances: {eye}", flush=True)
    eye_score = maxima(eye, ("documented",))
    nulls = {
        "suffix": null_study(bodies, cores, eye_score, 2161208, False),
        "rotation": null_study(bodies, cores, eye_score, 2161209, True),
    }
    write_json(OUT / "advances.json", {
        "plants": plants, "eye": eye, "nulls": nulls, "seconds": perf_counter() - start,
    })


if __name__ == "__main__":
    main()
