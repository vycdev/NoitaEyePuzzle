"""Certify forecast support for the registered written Arabic placements."""

from argparse import ArgumentParser
from collections import Counter
import hashlib
import json
from random import Random
from time import perf_counter, process_time

from arabic import BELOW, HEAD, MODES, SPLIT, plant, specifications
from core import NOTE, OUT, PANELS, load
from damage import bounds, force_options
from homophones import LAYOUTS, build_trials, make_span
from repeat import runs
from rtl import layouts, oriented_geometry, permutation, physical_permutation, reorder
from stacked import bracket_menu, csv_geometry, physical_geometry

ANCHORS = "الهي"


def equations(packet, trial, invocation, quote, physical):
    arm, p, a, q, b = trial
    first = make_span(packet, p, a, "plain", invocation, quote, physical=physical, split=SPLIT)
    companion = make_span(packet, q, b, arm, invocation, quote, physical=physical, split=SPLIT)
    return first.left + companion.left + companion.quote, first.right, companion.right


def check(packet, physical, trial, invocation, quote, bijective):
    observed = equations(packet, trial, invocation, quote, False)
    independent = equations(physical, trial, invocation, quote, True)

    def bindings(cells):
        return tuple((cell.letter, cell.glyph) for cell in cells)

    train, _, held = map(bindings, observed)
    train_check, _, held_check = map(bindings, independent)
    options = force_options(train, held, train_check, held_check, ANCHORS, bijective)
    max_names = max(map(len, options))
    if max_names < 4:
        return (max_names, None), None
    outcome, kept = bounds(*observed, independent, ANCHORS, bijective)
    assert outcome[2] == 4 and outcome[3] is not None
    omitted = [[PANELS[c.panel], c.index, c.letter, c.glyph] for cells in observed for c in cells
               if (c.letter, c.glyph) not in kept]
    return (outcome[2], outcome[3]), omitted


def controls(index, layout_no, mode, menu, invocation, quote):
    output = []
    for rep in range(8):
        seed = 3792282800 + 100*index + 10*layout_no + rep
        rng = Random(seed)
        trial = rng.choice(menu)
        good, bad = plant(rng, trial, invocation, quote, mode)
        _, _, held = equations(good, trial, invocation, quote, True)
        foil = [row[:] for row in good]
        region = equations(good, trial, invocation, quote, False)
        available = set(range(83)) - {c.glyph for field in region for c in field}
        for cell in held:
            if cell.letter == "ي":
                foil[cell.panel][cell.index] = min(available)
        profiles = [check(packet, packet, trial, invocation, quote, mode == "collapse")[0]
                    for packet in (good, bad, foil)]
        assert profiles == [(4, 0), (4, 1), (3, None)]
        output.append({"seed": seed, "selected": trial, "profiles": profiles})
    return output


def execute(started_utc):
    begin, cpu = perf_counter(), process_time()
    freeze_digest = hashlib.sha256(NOTE.read_bytes()).hexdigest()
    raw, coordinates, bodies, physical, starts, replay_starts = load()
    starts = tuple(s + ((25,) if panel[25].row_pair != panel[26].row_pair else ())
                   for s, panel in zip(starts, raw))
    assert starts == tuple(s + ((25,) if row[25][0][0]//2 != row[26][0][0]//2 else ())
                           for s, row in zip(replay_starts, coordinates))
    canonical, actual = csv_geometry(raw), physical_geometry(raw, coordinates)
    order = permutation(raw)
    other_order = physical_permutation(actual)
    assert canonical == actual and order == other_order
    reverse_geo, other_reverse = oriented_geometry(canonical, order), oriented_geometry(actual, other_order)
    rtl, rtl_physical = reorder(bodies, order), reorder(physical, other_order)
    result = {}
    for index, (mode, (invocation, quote)) in enumerate(specifications(runs(HEAD), runs(BELOW)).items()):
        split = bracket_menu(canonical, starts, len(invocation), len(quote), split=SPLIT)
        assert split == bracket_menu(actual, starts, len(invocation), len(quote), replay=True,
                                     split=SPLIT)
        choices = build_trials(starts, split[0])
        choices["right-to-left"] = layouts(reverse_geo, starts, invocation, quote, other_reverse)
        records = {}
        for layout_no, layout in enumerate(LAYOUTS + ("right-to-left",)):
            trials = choices[layout]
            calibrated = controls(index, layout_no, mode, trials, invocation, quote)
            packet, independent = (rtl, rtl_physical) if layout == "right-to-left" else (bodies, physical)
            histogram, witnesses = Counter(), []
            for trial in trials:
                result_row, omitted = check(packet, independent, trial, invocation, quote,
                                            mode == "collapse")
                histogram[result_row] += 1
                if omitted is not None:
                    witnesses.append({"trial": trial, "erased": result_row[1], "omitted": omitted})
            records[layout] = {
                "trials": len(trials), "histogram": [[*key, value] for key, value in histogram.items()],
                "witnesses": witnesses, "controls": calibrated,
            }
            print(mode, layout, len(trials), dict(histogram), flush=True)
        result[mode] = records
    data = {"started_utc": started_utc, "note_at_run_sha256": freeze_digest,
            "result": result, "wall_seconds": perf_counter() - begin, "cpu_seconds": process_time() - cpu}
    (OUT / "arabic_bounds.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"))
                                         + "\n", encoding="utf-8")
    print("Wall seconds", data["wall_seconds"], flush=True)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--started-utc", required=True)
    execute(parser.parse_args().started_utc)
