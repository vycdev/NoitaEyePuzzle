"""Screen the run-collapse and stationary-homophone alternatives everywhere."""

import argparse
import json
import random
from collections import Counter
from dataclasses import asdict
from itertools import groupby, islice
from string import ascii_uppercase
from time import perf_counter

from replay import first_occurrences, replay
from run import ORDER, insert, load_inputs, plant_plans, setup, write_receipt
from screen import (EMPTY_SCORE, FIRST, MIN_FORECASTS, SECOND, Site, Trial, evaluate,
                    other_sites, register, rename_clauses, shuffle_clauses)

REPLICATES = 199
SEEDS = {"collapse": (382221441, 382221442, 382221443),
         "homophones": (382221451, 382221452, 382221453)}


def collapse(text):
    return "".join(letter for letter, _ in groupby(text))


def all_sites(bodies, registered):
    known = {(site.panel, site.start): site for site in registered}
    return tuple(known.get((panel, start), Site(panel, start, "unregistered"))
                 for panel in ORDER for start in range(len(bodies[panel])))


def pool_fit(first, second, window, heads):
    chart, bindings = {}, []
    forecasts = ()
    for i, (letter, glyph) in enumerate(zip(first + second, window.first + window.second)):
        if i == len(first):
            forecasts = tuple((j, wanted, chart[g][0], g)
                              for j, (wanted, g) in enumerate(zip(second, window.second))
                              if g in chart)
        if glyph in chart:
            previous_letter, previous_index = chart[glyph]
            if letter != previous_letter:
                stage = int(i >= len(first))
                correct = sum(wanted == predicted for _, wanted, predicted, _ in forecasts)
                return Trial((previous_index, i, "inverse"), tuple(bindings), forecasts, (),
                             (stage, correct, i))
        else:
            chart[glyph] = (letter, i)
            bindings.append((i, letter, glyph))
    frozen = {glyph: letter for glyph, (letter, i) in chart.items() if i < len(first)}
    checks = []
    for other in other_sites(window.site, heads):
        diff = next(((i, letter, frozen.get(glyph))
                     for i, (letter, glyph) in enumerate(zip(first, heads[other]))
                     if frozen.get(glyph) != letter), ())
        checks.append((other, diff))
    correct = sum(wanted == predicted for _, wanted, predicted, _ in forecasts)
    match = any(not diff for _, diff in checks)
    stage = 3 if match and correct >= MIN_FORECASTS else 2
    return Trial((), tuple(bindings), forecasts, tuple(checks), (stage, correct, len(first) + len(second)))


def pool_replay(first, second, window, csv_bodies, heads):
    site = window.site
    carrier = csv_bodies[site.panel]
    split = site.start + len(first)
    left = carrier[site.start:split]
    right = carrier[split + window.gap:split + window.gap + len(second)]
    assert (left, carrier[split:split + window.gap], right) == (window.first, window.skipped, window.second)
    labels = left + right
    indices = first_occurrences(labels)
    text = first + second
    prefix = next((i for i, previous in enumerate(indices) if text[previous] != text[i]), len(text))
    bindings = tuple((i, text[i], labels[i]) for i in range(prefix) if indices[i] == i)
    if prefix < len(first):
        return Trial((indices[prefix], prefix, "inverse"), bindings, (), (), (0, 0, prefix))

    forecasts = tuple((i - len(first), text[i], text[indices[i]], labels[i])
                      for i in range(len(first), len(text)) if indices[i] < len(first))
    correct = sum(wanted == predicted for _, wanted, predicted, _ in forecasts)
    if prefix < len(text):
        return Trial((indices[prefix], prefix, "inverse"), bindings, forecasts, (), (1, correct, prefix))

    pools = {letter: {glyph for c, glyph in zip(text, labels) if c == letter} for letter in set(text)}
    assert sum(map(len, pools.values())) == len(set(labels))
    replayed = tuple(next(g for g in pools[letter] if g == chosen) for letter, chosen in zip(text, labels))
    restored = replayed[:len(first)] + carrier[split:split + window.gap] + replayed[len(first):]
    assert restored == carrier[site.start:split + window.gap + len(second)]

    checks = []
    for other in heads:
        if other.panel == site.panel or site.start_class != other.start_class:
            continue
        glyphs = csv_bodies[other.panel][other.start:other.start + len(first)]
        assert glyphs == heads[other]
        decoded = tuple(first[left.index(g)] if g in left else None for g in glyphs)
        conflict = ()
        if decoded != tuple(first):
            i = next(i for i in range(len(first)) if first[i] != decoded[i])
            conflict = (i, first[i], decoded[i])
        checks.append((other, conflict))
    stage = 3 if correct >= MIN_FORECASTS and any(not difference for _, difference in checks) else 2
    return Trial((), bindings, forecasts, tuple(checks), (stage, correct, prefix))


def screen(model, first, second, active, heads, csv_bodies, keep=False):
    main, independent = (evaluate, replay) if model == "collapse" else (pool_fit, pool_replay)
    scores = {"registered": EMPTY_SCORE, "unregistered": EMPTY_SCORE}
    stages = {"registered": [0] * 4, "unregistered": [0] * 4}
    full_rows, targets = [], []
    clashes = Counter()
    forecasts = Counter()
    supports = Counter()
    for window in active:
        trial = main(first, second, window, heads)
        checked = independent(first, second, window, csv_bodies, heads)
        assert trial == checked, (window, trial, checked)
        group = "unregistered" if window.site.start_class == "unregistered" else "registered"
        scores[group] = max(scores[group], trial.score)
        stages[group][trial.score[0]] += 1
        if keep:
            group_key = (group, window.gap)
            targets.append((window, trial))
            if trial.clash:
                clashes[group_key + trial.clash] += 1
            else:
                full_rows.append((window, trial))
            if trial.score[0]:
                forecasts[group_key + (len(trial.forecasts), trial.score[1])] += 1
            left = set(zip(first, window.first))
            support = sum(eq in left for eq in zip(second, window.second))
            assert support >= trial.score[1]
            supports[group_key + (support,)] += 1
    score = max(scores.values())
    return {"score": score, "group_scores": scores, "stages": stages,
            "clashes": sorted(clashes.items()), "forecasts": sorted(forecasts.items()),
            "physical_support": sorted(supports.items())}, full_rows, targets


def no_double_shuffle(rng, first, second):
    output = []
    for original in (first, second):
        for _ in range(256):
            shuffled, _ = shuffle_clauses(rng, original, "")
            if shuffled == collapse(shuffled):
                output.append(shuffled)
                break
        else:
            raise RuntimeError("no-double position null reached 256 proposals")
    return tuple(output)


def null(model, kind, seed, first, second, active, heads, csv_bodies, observed):
    rng = random.Random(seed)
    maxima = Counter()
    counts = [0] * 4
    transform = rename_clauses if kind == "identity" else (
        no_double_shuffle if model == "collapse" else shuffle_clauses)
    for _ in range(REPLICATES):
        try:
            a, b = transform(rng, first, second)
        except RuntimeError as error:
            return {"status": "UNKNOWN", "completed": sum(maxima.values()), "reason": str(error), "seed": seed}
        for l, r in zip((first, second), (a, b)):
            if kind == "identity":
                assert first_occurrences(l) == first_occurrences(r)
            else:
                assert Counter(l) == Counter(r)
        summary, _, _ = screen(model, a, b, active, heads, csv_bodies)
        maxima[summary["score"]] += 1
        for group in summary["stages"].values():
            for stage, count in enumerate(group):
                counts[stage] += count
    return {"seed": seed, "draws": REPLICATES, "stage_totals": counts,
            "whole_menu_maxima": sorted(maxima.items()),
            "tail": [1 + sum(n for score, n in maxima.items() if score >= observed), 1 + REPLICATES]}


def controls(model, first, second, registered, atlas, seed):
    rng = random.Random(seed)
    records = []
    for site, copy, gap in islice(plant_plans(registered, atlas), 24):
        drawn = rng.sample([g for g in range(83) if g != 66], 27)
        embed = dict(zip(ascii_uppercase, drawn))
        filler = sorted(set(range(83)) - set(drawn) - {66})
        carrier = {panel: (66,) + tuple(rng.choices(filler, k=139)) for panel in ORDER}
        left = [embed[c] for c in first]
        copy_glyphs = left.copy()
        if model == "homophones":
            left[2] = drawn[-1]
            copy_glyphs[1] = drawn[-1]
            assert left[1] != left[2] and left != copy_glyphs
        right = [embed[c] for c in second]
        carrier = insert(carrier, site.panel, site.start, left)
        carrier = insert(carrier, copy.panel, copy.start, copy_glyphs)
        b_start = site.start + len(first) + gap
        positive = insert(carrier, site.panel, b_start, right)
        mutant = insert(positive, site.panel, b_start + 1, (embed["E"],))
        settings = all_sites(positive, registered)
        plan = {"primary": asdict(site), "copy": asdict(copy), "gap": gap, "cases": {}}
        for name, packet, expected in (("positive", positive, (3, 17)), ("mutant", mutant, (1, 16))):
            heads, active, _ = setup(packet, settings, first, second)
            summary, _, details = screen(model, first, second, active, heads, packet, keep=True)
            window, trial = next((w, t) for w, t in details if w.site == site and w.gap == gap)
            assert trial.score[:2] == expected
            assert window.skipped == carrier[site.panel][site.start + len(first):b_start]
            if expected[0] == 3:
                assert dict(trial.confirmations)[copy] == ()
                assert tuple(right) == window.second
            plan["cases"][name] = {"score": trial.score, "clash": trial.clash,
                                   "other_qualified": sum(group[3] for group in summary["stages"].values())
                                   - (expected[0] == 3)}
        if model == "collapse":
            lengths = [len(list(run)) for _, run in groupby(FIRST)]
            assert first == "".join(FIRST[sum(lengths[:i])] for i in range(len(lengths)))
            assert FIRST == "".join(c * n for c, n in zip(first, lengths))
        records.append(plan)
    return records


def serialize_match(window, trial):
    return {"site": asdict(window.site), "gap": window.gap, "gap_glyphs": window.skipped,
            "first_glyphs": window.first, "second_glyphs": window.second, "score": trial.score,
            "forecasts": trial.forecasts, "bindings": trial.bindings,
            "confirmations": [asdict(site) for site, conflict in trial.confirmations if not conflict]}


def main(model, started_utc):
    start = perf_counter()
    first, second = (collapse(FIRST), collapse(SECOND)) if model == "collapse" else (FIRST, SECOND)
    seeds = SEEDS[model]
    hashes = {}
    atlas, physical, csv_bodies, _ = load_inputs(hashes)
    registered = register(ORDER, atlas)
    plants = controls(model, first, second, registered, atlas, seeds[2])
    sites = all_sites(physical, registered)
    heads, active, omitted = setup(physical, sites, first, second, csv_bodies)
    summary, matches, _ = screen(model, first, second, active, heads, csv_bodies, keep=True)
    nulls = {kind: null(model, kind, seed, first, second, active, heads, csv_bodies, summary["score"])
             for kind, seed in zip(("identity", "positions"), seeds)}
    receipt = {"model": model, "started_utc": started_utc, "sha256": hashes, "literals": [first, second],
               "eye": summary, "declared": len(active) + len(omitted), "off_body": len(omitted),
               "fits": [serialize_match(w, t) for w, t in matches], "nulls": nulls,
               "plants": plants, "plant_seed": seeds[2], "seconds": perf_counter() - start}
    write_receipt(f"{model}.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in {"plants", "fits", "eye"}}
                     | {"eye_score": summary["score"], "stages": summary["stages"], "fit_count": len(matches)}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=tuple(SEEDS))
    parser.add_argument("--started-utc", required=True, help="Record of date -u at launch")
    args = parser.parse_args()
    main(args.model, args.started_utc)
