"""Replay the source's stacked arrangement with right-to-left row pairs."""

from argparse import ArgumentParser
import hashlib
from itertools import groupby
import json
from random import Random
from time import perf_counter, process_time

from arabic import BELOW, HEAD, MODES, SPLIT, plant, scan, shuffle, specifications
from core import NOTE, OUT, PANELS, eye_records, load, score
from homophones import build_trials, make_span, stats
from repeat import clock_shuffle, no_doubles, runs
from stacked import bracket_menu, csv_geometry, physical_geometry


def permutation(raw):
    return tuple(tuple(i for _, group in groupby(enumerate(panel[1:]), key=lambda item: item[1].row_pair)
                       for i, _ in reversed(tuple(group))) for panel in raw)


def physical_permutation(geometry):
    return tuple(tuple(index for row in sorted(panel)
                       for index, _ in sorted(panel[row], key=lambda pair: -pair[1]))
                 for panel in geometry)


def reorder(packet, order):
    return tuple(tuple(row[i] for i in indices) for row, indices in zip(packet, order))


def oriented_geometry(physical, order):
    oriented = []
    for panel, indices in zip(physical, order):
        locations = {i: (row, x) for row, pairs in panel.items() for i, x in pairs}
        transformed = {}
        for oriented_index, original in enumerate(indices):
            row, center = locations[original]
            transformed.setdefault(row, []).append((oriented_index, -center))
        oriented.append({key: tuple(pairs) for key, pairs in transformed.items()})
    return tuple(oriented)


def layouts(schedules, starts, invocation, quote, other=None):
    rows_by_cell = [{i: row for row, pairs in panel.items() for i, _ in pairs}
                    for panel in schedules]
    options = tuple(tuple(a for a in positions if row[a] == row[a + len(invocation) - 1])
                    for positions, row in zip(starts, rows_by_cell))
    choices = bracket_menu(schedules, options, len(invocation), len(quote), split=SPLIT)[0]
    if other is not None:
        assert choices == bracket_menu(other, options, len(invocation), len(quote),
                                       replay=True, split=SPLIT)[0]
    return build_trials(options, choices)["stacked"]


def check_controls(index, mode, invocation, quote, rtl, ltr, order):
    cases = []
    for rep in range(16):
        seed = 3792280200 + 100*index + rep
        rng = Random(seed)
        target, opposite = rng.choice(rtl), rng.choice(ltr)
        positive, foil = plant(rng, target, invocation, quote, mode)
        ltr_packet, _ = plant(rng, opposite, invocation, quote, mode)
        assert scan(ltr_packet, ltr_packet, ltr, invocation, quote, mode)[1][opposite].qualifies
        trials = {}
        for label, packet in (("positive", positive), ("corrupted", foil),
                              ("opposite", reorder(ltr_packet, order))):
            outcome = scan(packet, packet, rtl, invocation, quote, mode)[1]
            if label == "corrupted":
                assert outcome[target].training_clash is None and not outcome[target].exact
            if label == "positive":
                assert outcome[target].qualifies
            trials[label] = [key for key, result in outcome.items() if result.qualifies]
        cases.append({"seed": seed, "selected": target, "opposite": opposite, **trials})
    return cases


def execute(started_utc):
    begin, cpu = perf_counter(), process_time()
    freeze_digest = hashlib.sha256(NOTE.read_bytes()).hexdigest()
    raw, coordinates, bodies, physical, starts, replay_starts = load()
    canonical, actual = csv_geometry(raw), physical_geometry(raw, coordinates)
    order = permutation(raw)
    replay_order = physical_permutation(actual)
    assert order == replay_order and starts == replay_starts
    reversed_geometry = oriented_geometry(canonical, order)
    mirrored = oriented_geometry(actual, replay_order)
    assert reversed_geometry == mirrored
    for p, panel in enumerate(order):
        assert tuple(panel[i] for i in panel) == tuple(range(len(panel)))
        assert all(no_doubles(tuple(bodies[p][panel[i]] for i, _ in pairs))
                   for pairs in reversed_geometry[p].values())
    starts = tuple(s + ((25,) if panel[25].row_pair != panel[26].row_pair else ())
                   for s, panel in zip(starts, raw))
    assert starts == tuple(s + ((25,) if row[25][0][0]//2 != row[26][0][0]//2 else ())
                           for s, row in zip(replay_starts, coordinates))
    eye, reread = reorder(bodies, order), reorder(physical, replay_order)
    reversed_coordinates = tuple((coords[0],) + tuple(coords[i + 1] for i in indices)
                                 for coords, indices in zip(coordinates, order))
    formulas = specifications(runs(HEAD), runs(BELOW))
    registered, observations, controls = {}, {}, {}
    total = 0
    end = 0
    for index, mode in enumerate(MODES):
        invocation, quote = formulas[mode]
        rtl = layouts(reversed_geometry, starts, invocation, quote, mirrored)
        ltr = layouts(canonical, starts, invocation, quote, actual)
        registered[mode] = rtl
        controls[mode] = check_controls(index, mode, invocation, quote, rtl, ltr, order)
        local, outcomes = scan(eye, reread, rtl, invocation, quote, mode)
        observations[mode] = {
            "tested": len(rtl), "summary": {name: stats(local, outcomes, name)
                                          for name in ("plain", "stacked")},
            "records": eye_records(local, outcomes, reversed_coordinates),
        }
        total += score(outcomes)
        for arm, p, a, q, b in rtl:
            for site in (make_span(eye, p, a, "plain", invocation, quote, split=SPLIT),
                         make_span(eye, q, b, arm, invocation, quote, split=SPLIT)):
                end = max(end, *(order[cell.panel][cell.index] for cell in site.tape()))
    nulls = {"quote": [], "clock": []}
    attempts = {"quote": [], "clock": []}
    for i in range(999):
        shuffled, count = shuffle(3792280500 + i)
        attempts["quote"].append(count)
        packet, count = clock_shuffle(bodies, 3792281600 + i, end)
        attempts["clock"].append(count)
        shifted = reorder(packet, order)
        for label, variant, tested, other in (
            ("quote", shuffled, eye, reread), ("clock", formulas, shifted, reorder(packet, replay_order))
        ):
            nulls[label].append([
                stats(*scan(tested, other, registered[mode], *variant[mode], mode), "stacked")
                for mode in MODES
            ])
    tails = {label: [1 + sum(sum(row[0] for row in draw) >= total for draw in draws), len(draws) + 1]
             for label, draws in nulls.items()}
    result = {
        "started_utc": started_utc, "note_at_run_sha256": freeze_digest,
        "clock_last_forward": end, "starts": dict(zip(PANELS, starts)),
        "original_body_cells": dict(zip(PANELS, order)), "eye": observations, "controls": controls,
        "nulls": nulls, "tails": tails, "max_attempts": {k: max(a) for k, a in attempts.items()},
        "wall_seconds": perf_counter() - begin, "cpu_seconds": process_time() - cpu,
    }
    (OUT / "rtl.json").write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n",
                                  encoding="utf-8")
    print("RTL summaries", {k: (v["tested"], v["summary"]) for k, v in observations.items()},
          flush=True)
    print("Null tails", tails, "max attempts", result["max_attempts"], flush=True)
    print("Wall seconds", result["wall_seconds"], flush=True)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--started-utc", required=True)
    execute(parser.parse_args().started_utc)
