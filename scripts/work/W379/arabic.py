"""Use the two complete Arabic lines printed in Bauden's example."""

from argparse import ArgumentParser
from collections import Counter
import hashlib
import json
from random import Random
from time import perf_counter, process_time

from core import (LENGTHS, NOTE, OUT, PANELS, equality_clash, evaluate, eye_records, fit,
                  load, replay_evaluate, score)
from homophones import (LAYOUTS, build_trials, fit_decoder, incidence, make_span, predict,
                        replay, stats)
from repeat import clock_shuffle, no_doubles, render, runs
from stacked import bracket_menu, csv_geometry, physical_geometry

HEAD = "بسماللهالرحمنالرحيم"
BELOW = "عبداللهووليه"
MODES = ("collapse", "homophones")
SPLIT = 2


def specifications(first, second):
    return {
        "collapse": (render(first, "collapse"), render(second, "collapse")),
        "homophones": ("".join(first), "".join(second)),
    }


def shuffle(seed):
    rng = Random(seed)
    head, below = runs(HEAD), runs(BELOW)
    for count in range(1, 4097):
        first, second = head[:], below[:]
        rng.shuffle(first)
        rng.shuffle(second)
        if any(len(part) != 1 for part in first[:SPLIT]):
            continue
        variants = specifications(first, second)
        invocation, quote = variants["collapse"]
        left, right = invocation[:SPLIT], invocation[SPLIT:]
        if (all(map(no_doubles, (invocation, invocation + quote, left + quote + right)))
                and len(set(right) & set(left + quote)) == 4):
            assert Counter(head) == Counter(first) and Counter(below) == Counter(second)
            return variants, count
    raise RuntimeError("paired written-run shuffle exceeded cap")


def scan(bodies, physical, trial_keys, invocation, quote, mode):
    if mode == "collapse":
        clash, replay_clash = lambda tape: fit(tape)[0], equality_clash
        evaluate_site, replay_site_result = evaluate, replay_evaluate
    else:
        clash, replay_clash = lambda tape: fit_decoder(tape)[0], incidence
        evaluate_site, replay_site_result = predict, replay

    candidates = {(p, a, "plain") for _, p, a, _, _ in trial_keys}
    candidates.update((q, b, arm) for arm, _, _, q, b in trial_keys)
    local, sites = {}, {}
    for p, a, arm in sorted(candidates):
        observed = make_span(bodies, p, a, arm, invocation, quote, split=SPLIT)
        independent = make_span(physical, p, a, arm, invocation, quote, physical=True,
                                split=SPLIT)
        assert observed == independent
        local[p, a, arm] = clash(observed.tape())
        assert local[p, a, arm] == replay_clash(independent.tape())
        sites[p, a, arm] = observed, independent
    outcomes = {}
    for arm, p, a, q, b in trial_keys:
        plain, physical_plain = sites[p, a, "plain"]
        companion, physical_companion = sites[q, b, arm]
        result = evaluate_site(plain, companion)
        assert result == replay_site_result(physical_plain, physical_companion)
        outcomes[arm, p, a, q, b] = result
    return local, outcomes


def plant(rng, trial, invocation, quote, mode):
    code, p, a, q, b = trial
    template = tuple((0,)*n for n in LENGTHS)
    first = make_span(template, p, a, "plain", invocation, quote, split=SPLIT)
    second = make_span(template, q, b, code, invocation, quote, split=SPLIT)
    alphabet = sorted(set(invocation + quote))
    symbols = rng.sample(range(83), len(alphabet) + 3)
    chart = dict(zip(alphabet, symbols))
    alternatives = dict(zip("لو", symbols[-3:-1]))
    filler = sorted(set(range(83)) - set(symbols))
    positive = []
    for n in LENGTHS:
        row = []
        for _ in range(n):
            row.append(rng.choice([g for g in filler if not row or g != row[-1]]))
        positive.append(row)
    for span in (first, second):
        prior = None
        for cell in span.tape():
            double = (prior is not None and prior.index + 1 == cell.index
                      and prior.letter == cell.letter)
            positive[cell.panel][cell.index] = (
                alternatives[cell.letter] if double else chart[cell.letter]
            )
            prior = cell
    foil = [row[:] for row in positive]
    held = next(cell for cell in second.right if cell.letter in invocation[:SPLIT] + quote)
    assert held.letter == "ا"
    foil[q][held.index] = symbols[-1] if mode == "collapse" else chart["ب"]
    assert all(map(no_doubles, positive)) and all(map(no_doubles, foil))
    return positive, foil


def check_controls(mode_index, mode, invocation, quote, by_layout, all_trials):
    controls = {}
    for arm_index, (layout, legal) in enumerate(by_layout.items()):
        cases = []
        for i in range(16):
            seed = 3792277600 + 100*mode_index + 10*arm_index + i
            rng = Random(seed)
            trial = rng.choice(legal)
            positive, foil = plant(rng, trial, invocation, quote, mode)
            records = {"seed": seed, "selected": trial}
            for label, packet in (("positive", positive), ("foil", foil)):
                _, outcomes = scan(packet, packet, all_trials, invocation, quote, mode)
                selected = outcomes[trial]
                assert selected.qualifies == (label == "positive")
                assert selected.training_clash is None
                if label == "foil":
                    assert selected.full_clash is not None
                    assert sum(f.training.glyph != f.target.glyph if mode == "collapse"
                               else f.training.letter != f.target.letter
                               for f in selected.forecasts) == 1
                records[label] = [key for key, result in outcomes.items() if result.qualifies]
            cases.append(records)
        controls[layout] = cases
    return controls


def execute(started_utc):
    begin, cpu = perf_counter(), process_time()
    freeze_digest = hashlib.sha256(NOTE.read_bytes()).hexdigest()
    raw, coordinates, bodies, physical, starts, replay_starts = load()
    geometries = csv_geometry(raw), physical_geometry(raw, coordinates)
    assert geometries[0] == geometries[1]
    starts = tuple(list(s) + ([25] if panel[25].row_pair != panel[26].row_pair else [])
                   for s, panel in zip(starts, raw))
    replay_starts = tuple(list(s) + ([25] if row[25][0][0]//2 != row[26][0][0]//2 else [])
                          for s, row in zip(replay_starts, coordinates))
    assert starts == replay_starts
    formulas = specifications(runs(HEAD), runs(BELOW))
    last, eyes, trials, menus, controls, counts = 0, {}, {}, {}, {}, {}
    eye = 0
    for index, mode in enumerate(MODES):
        invocation, quote = formulas[mode]
        assert set(invocation[SPLIT:]) & set(invocation[:SPLIT] + quote) == set("الهي")
        geometry = bracket_menu(geometries[0], starts, len(invocation), len(quote), split=SPLIT)
        assert geometry == bracket_menu(geometries[1], replay_starts, len(invocation), len(quote),
                                        replay=True, split=SPLIT)
        choices = geometry[0]
        menus[mode] = build_trials(starts, choices)
        trials[mode] = sum(menus[mode].values(), [])
        counts[mode] = {key: len(rows) for key, rows in menus[mode].items()}
        controls[mode] = check_controls(index, mode, invocation, quote, menus[mode], trials[mode])
        local, outcomes = scan(bodies, physical, trials[mode], invocation, quote, mode)
        eyes[mode] = {"aggregate": {arm: stats(local, outcomes, arm)
                                    for arm in ("plain",) + LAYOUTS},
                      "records": eye_records(local, outcomes, coordinates)}
        eye += score(outcomes)
        last = max(last, max(max(options) for options in starts) + len(invocation) + len(quote) - 1,
                   max(i for indices in choices.values() for i in indices) + len(quote) - 1)
    nulls = {"quote": [], "clock": []}
    proposals = {"quote": [], "clock": []}
    for i in range(999):
        shuffled, count = shuffle(3792277900 + i)
        proposals["quote"].append(count)
        shifted, count = clock_shuffle(bodies, 3792279000 + i, last)
        proposals["clock"].append(count)
        for label, variant, packet, reread in (
            ("quote", shuffled, bodies, physical), ("clock", formulas, shifted, shifted)
        ):
            distribution = []
            for mode in MODES:
                assert tuple(map(len, variant[mode])) == tuple(map(len, formulas[mode]))
                local, outcomes = scan(packet, reread, trials[mode], *variant[mode], mode)
                distribution.append([stats(local, outcomes, layout) for layout in LAYOUTS])
            nulls[label].append(distribution)
    tails = {label: [1 + sum(sum(arm[0] for mode in sample for arm in mode) >= eye
                            for sample in draws), len(draws) + 1]
             for label, draws in nulls.items()}
    result = {
        "started_utc": started_utc, "note_at_run_sha256": freeze_digest,
        "clock_last": last, "formulas": formulas, "counts": counts, "eye": eyes,
        "score": eye, "controls": controls, "nulls": nulls, "tails": tails,
        "max_proposals": {label: max(rows) for label, rows in proposals.items()},
        "wall_seconds": perf_counter() - begin, "cpu_seconds": process_time() - cpu,
    }
    text = json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n"
    if len(text.encode("utf-8")) >= 1024**2:
        for mode, entries in eyes.items():
            (OUT / f"arabic_{mode}.json").write_text(json.dumps(entries.pop("records"), ensure_ascii=False,
                                                                 separators=(",", ":")) + "\n")
        text = json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n"
    assert len(text.encode("utf-8")) < 1024**2
    (OUT / "arabic.json").write_text(text, encoding="utf-8")
    print("Eye summaries", counts, {k: v["aggregate"] for k, v in eyes.items()}, flush=True)
    print("Null tails", tails, "max attempts", result["max_proposals"], flush=True)
    print("Wall seconds", result["wall_seconds"], flush=True)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--started-utc", required=True)
    execute(parser.parse_args().started_utc)
