"""Exact erasure bounds, including the first native boundary outside the primary band."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import hashlib
from itertools import product
import json
from random import Random
import sys
from time import perf_counter, process_time

from core import INVOCATION, LENGTHS, NOTE, OUT, PANELS, QUOTE, ROOT, fit, load
from homophones import LAYOUTS, build_trials, fit_decoder, make_span
from repeat import render, runs
from stacked import bracket_menu, csv_geometry, physical_geometry

sys.path.insert(0, str(ROOT / "scripts/work/W366"))
from matching import rectangular, token_mask

MODES = ("literal", "collapse", "marker", "homophones")
ANCHORS = "ILAH"


def independent_counts(rows):
    unique = set(rows)
    return {entry: rows.count(entry) for entry in unique}


def compatible(edges, bijective):
    return (len({glyph for _, glyph in edges}) == len(edges)
            and (not bijective or len({token for token, _ in edges}) == len(edges)))


def weight_optimum(equations, check_equations, bijective, forced=()):
    weights = Counter(equations)
    replay = independent_counts(check_equations)
    assert weights == replay
    if bijective:
        total, chosen = rectangular(weights, forced)
        assert total == token_mask(replay, forced)
    else:
        letters_by_glyph = defaultdict(list)
        for token, glyph in weights:
            letters_by_glyph[glyph].append(token)
        reserved = {glyph: token for token, glyph in forced}
        decisions = {glyph: reserved[glyph] if glyph in reserved else
                     min(options, key=lambda token: (-weights[token, glyph], token))
                     for glyph, options in letters_by_glyph.items()}
        chosen = {(token, glyph) for glyph, token in decisions.items()}
        total = sum(weights[pair] for pair in chosen)
        replay_by_glyph = defaultdict(list)
        for pair, count in replay.items():
            replay_by_glyph[pair[1]].append(count)
        assert total == sum(replay[(reserved[glyph], glyph)] if glyph in reserved else max(values)
                            for glyph, values in replay_by_glyph.items())
    assert compatible(chosen, bijective) and set(forced) <= chosen
    return len(equations) - total, chosen


def force_options(train, companion, replay_train, replay_companion, anchors, bijective):
    available = set(train).intersection(companion)
    options = [
        [None] + sorted(edge for edge in available if edge[0] == token)
        for token in anchors
    ]
    possible = set()
    for trial in product(*options):
        selected = tuple(edge for edge in trial if edge is not None)
        if compatible(selected, bijective):
            possible.add(selected)

    independent = {()}
    for name in anchors:
        additions = set()
        for letter, glyph in replay_companion:
            if letter != name or not any(pair == (letter, glyph) for pair in replay_train):
                continue
            for kept in independent:
                if any(old_glyph == glyph for _, old_glyph in kept):
                    continue
                additions.add(kept + ((letter, glyph),))
        independent.update(additions)
    assert possible == independent
    return possible


def bounds(training, held_plain, held_companion, replay, anchors, bijective):
    def pairs(cells):
        return tuple((cell.letter, cell.glyph) for cell in cells)

    equation_sets = (training, held_plain, held_companion)
    train, plain, companion = map(pairs, equation_sets)
    rt, rp, rc = map(pairs, replay)
    all_rows = train + plain + companion
    rechecked_rows = rt + rp + rc
    solve = lambda a, b, forced=(): weight_optimum(a, b, bijective, forced)
    train_damage, _ = solve(train, rt)
    damage, kept = solve(all_rows, rechecked_rows)
    options = force_options(train, companion, rt, rc, anchors, bijective)
    max_forecast = max(map(len, options))
    complete_options = sorted(choice for choice in options if len(choice) == len(anchors))
    best = None
    if complete_options:
        alternatives = [(solve(all_rows, rechecked_rows, forced), forced)
                        for forced in complete_options]
        (best, kept), forced = min(alternatives, key=lambda item: (item[0][0], item[1]))
        assert set(forced) <= set(rt) and set(forced) <= set(rc)

    checker = fit if bijective else fit_decoder
    replayed = tuple(cell for span in replay for cell in span if (cell.letter, cell.glyph) in kept)
    assert checker(replayed)[0] is None
    retained = sum((letter, glyph) in kept for letter, glyph in rechecked_rows)
    assert len(replayed) == retained == len(all_rows) - (damage if best is None else best)
    return (train_damage, damage, max_forecast, best), kept


def compare(bodies, physical, trial, invocation, quote, bijective):
    arm, p, a, q, b = trial
    def equations(packet, replay=False):
        first = make_span(packet, p, a, "plain", invocation, quote, physical=replay)
        companion = make_span(packet, q, b, arm, invocation, quote, physical=replay)
        return first.left + companion.left + companion.quote, first.right, companion.right

    observed = equations(bodies)
    independent = equations(physical, replay=True)
    outcome, kept = bounds(*observed, independent, ANCHORS, bijective)
    omitted = [[PANELS[c.panel], c.index, c.letter, c.glyph] for cells in observed for c in cells
               if (c.letter, c.glyph) not in kept]
    return outcome, omitted


def tiny_graphs():
    from core import Cell

    for case in range(128):
        rng = Random(3792276800 + case)
        training, held = tuple(tuple((rng.choice("ABC"), rng.randrange(4))
                                     for _ in range(rng.randrange(3, 6))) for _ in range(2))
        words = training + held
        aligned = tuple(tuple(Cell(p, i, letter, glyph) for i, (letter, glyph) in enumerate(cells))
                        for p, cells in enumerate((training, (), held)))
        for bijective in (True, False):
            max_total = max_training = max_named = 0
            max_qualified = None
            for mask in range(1 << len(words)):
                first = [pair for i, pair in enumerate(training) if mask & (1 << i)]
                second = [pair for i, pair in enumerate(held) if mask & (1 << (i + len(training)))]
                if not compatible(set(first + second), bijective):
                    continue
                n = len(first) + len(second)
                count = len({letter for letter, glyph in first if (letter, glyph) in second})
                max_total = max(max_total, n)
                max_training = max(max_training, len(first))
                max_named = max(max_named, count)
                if count == 3:
                    max_qualified = max(max_qualified or 0, n)
            expected = (len(training) - max_training, len(words) - max_total, max_named,
                        None if max_qualified is None else len(words) - max_qualified)
            assert bounds(*aligned, aligned, "ABC", bijective)[0] == expected


def plant(rng, trial, invocation, quote, bijective):
    arm, p, a, q, b = trial
    plain = tuple((0,)*length for length in LENGTHS)
    spans = (make_span(plain, p, a, "plain", invocation, quote),
             make_span(plain, q, b, arm, invocation, quote))
    pool = sorted(set(invocation + quote))
    choices = rng.sample(range(83), len(pool) + 5)
    chart = dict(zip(pool, choices))
    alt_l, alt_y, new_m, first_l, second_l = choices[-5:]
    second_glyph = {"L": alt_l, "Y": alt_y}
    filler = sorted(set(range(83)) - set(choices))
    packets = [[rng.choice(filler) for _ in range(n)] for n in LENGTHS]
    for span in spans:
        previous = None
        for cell in span.tape():
            double = (previous is not None and previous.index + 1 == cell.index
                      and previous.letter == cell.letter)
            packets[cell.panel][cell.index] = (
                second_glyph[cell.letter] if double and not bijective else chart[cell.letter]
            )
            previous = cell
    damaged = [row[:] for row in packets]
    anchor_foil = [row[:] for row in packets]
    bad_m = next(cell.index for cell in spans[1].right if cell.letter == "M")
    damaged[q][bad_m] = new_m if bijective else chart["B"]
    for cell, label in zip((c for c in spans[1].right if c.letter == "L"), (first_l, second_l)):
        anchor_foil[q][cell.index] = label
    return packets, damaged, anchor_foil


def trial_record(trial, outcome, omitted):
    arm, p, a, q, b = trial
    return {"arm": arm, "plain": [PANELS[p], a], "companion": [PANELS[q], b],
            "train_erased": outcome[0], "full_erased": outcome[1],
            "max_forecast": outcome[2], "forced_erased": outcome[3], "omitted": omitted}


def execute(started_utc):
    begin, cpu = perf_counter(), process_time()
    freeze_digest = hashlib.sha256(NOTE.read_bytes()).hexdigest()
    raw, coordinates, bodies, physical, starts, replay_starts = load()
    added = tuple(tuple(options) + ((25,) if panel[25].row_pair != panel[26].row_pair else ())
                  for panel, options in zip(raw, starts))
    independent = tuple(tuple(opts) + ((25,) if row[25][0][0]//2 != row[26][0][0]//2 else ())
                        for row, opts in zip(coordinates, replay_starts))
    assert added == independent
    geometry, polygons = csv_geometry(raw), physical_geometry(raw, coordinates)
    assert geometry == polygons
    tiny_graphs()
    controls, results = {}, {}
    for mode_no, mode in enumerate(MODES):
        bijective = mode != "homophones"
        if mode in ("collapse", "marker"):
            invocation, quote = render(runs(INVOCATION), mode), render(runs(QUOTE), mode)
        else:
            invocation, quote = INVOCATION, QUOTE
        choices = bracket_menu(geometry, added, len(invocation), len(quote))[0]
        replay_choices = bracket_menu(polygons, independent, len(invocation), len(quote),
                                     replay=True)[0]
        assert choices == replay_choices
        trials = build_trials(added, choices)
        controls[mode], results[mode] = {}, {}
        for layout_no, layout in enumerate(LAYOUTS):
            examples = []
            for rep in range(8):
                seed = 3792277000 + 100*mode_no + 10*layout_no + rep
                rng = Random(seed)
                trial = rng.choice(trials[layout])
                clean, damaged, foil = plant(rng, trial, invocation, quote, bijective)
                calibration = [compare(packet, packet, trial, invocation, quote, bijective)[0]
                               for packet in (clean, damaged, foil)]
                assert calibration[0] == (0, 0, 4, 0)
                assert calibration[1] == (0, 1, 4, 1)
                assert calibration[2][2:] == (3, None)
                examples.append({"seed": seed, "trial": trial, "bounds": calibration})
            controls[mode][layout] = examples
            strata = {"registered": Counter(), "added": Counter()}
            representatives = {"registered": {}, "added": {}}
            for trial in trials[layout]:
                if process_time() - cpu > 600:
                    raise RuntimeError("damage calculation exceeded 600 CPU seconds")
                group = "added" if 25 in (trial[2], trial[4]) else "registered"
                cost, omitted = compare(bodies, physical, trial, invocation, quote, bijective)
                strata[group][cost] += 1
                representatives[group].setdefault(cost, trial_record(trial, cost, omitted))
            results[mode][layout] = {
                group: [{"cost": key, "count": count, "witness": representatives[group][key]}
                        for key, count in sorted(values.items(),
                                                 key=lambda pair: tuple(-1 if n is None else n
                                                                        for n in pair[0]))]
                for group, values in strata.items()
            }
    payload = {
        "started_utc": started_utc, "note_at_run_sha256": freeze_digest,
        "starts": dict(zip(PANELS, added)), "tiny_graphs": 128, "controls": controls,
        "distribution": results, "wall_seconds": perf_counter() - begin,
        "cpu_seconds": process_time() - cpu,
    }
    (OUT / "damage.json").write_text(json.dumps(payload, separators=(",", ":")) + "\n",
                                  encoding="utf-8")
    for mode, layouts in results.items():
        for layout, strata in layouts.items():
            for kind, values in strata.items():
                if values:
                    print(mode, layout, kind, "n", sum(v["count"] for v in values),
                          "min train/full", min(v["cost"][0] for v in values),
                          min(v["cost"][1] for v in values),
                          "max anchors", max(v["cost"][2] for v in values),
                          "four-anchor minimum", min((v["cost"][3] for v in values
                                                      if v["cost"][3] is not None), default=None))
    print("Wall seconds", payload["wall_seconds"])


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--started-utc", required=True)
    execute(parser.parse_args().started_utc)
