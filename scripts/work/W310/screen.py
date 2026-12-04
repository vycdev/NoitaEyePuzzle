"""Run the frozen W310 companion marker test and exact-placement controls."""

import argparse
from collections import Counter
from itertools import product
import json
import random
import sys
import time

from controls import fixture
from inputs import HERE, NOTE, OUT, ROOT, digest, make_runs, read_inputs, utc, write
from replay import compare, from_runs, inventory, native, score, selected_table, tail_first
from scan import GAPS, HELD, NAMES, TRAIN, Run, arm, counts, exposure, inventory_heads

sys.path.insert(0, str(ROOT / "scripts/work/W060"))
from gate import euler_draw


N_NULL = 399
WIDTHS = (2, 1)
N_CONTROL = 24
FREEZE = OUT / "freeze.json"


def frozen_sources():
    peers = [HERE / name for name in ("screen.py", "controls.py", "inputs.py", "replay.py", "scan.py")]
    peers += [ROOT / f"scripts/work/W060/{name}.py" for name in ("gate", "replay", "solver")]
    note = NOTE.read_bytes().split(b"## Test as fixed before running\n", 1)[1].split(b"\n## What was run\n", 1)[0]
    return {"protocol_sha256": digest(note), "sources": {str(path.relative_to(ROOT)): digest(path.read_bytes())
                                                           for path in peers}}


def verified_arm(runs, width, slots, join_rows=False):
    result = arm(runs, width)
    training, held, pair, n_candidates, result_score = result
    train_replay = tail_first(slots, width, TRAIN, join_rows)
    held_replay = tail_first(slots, width, HELD, join_rows)
    compare(training, train_replay)
    compare(held, held_replay)
    assert (pair, n_candidates, result_score) == score(train_replay, held_replay)
    return result


def local_edges(word):
    return Counter(zip(word, word[1:]))


def test_implementations():
    for bits in product(range(2), repeat=8):
        runs = [run for panel in (0, 1, 3, 5)
                for run in (Run(panel, 0, 0, bits), Run(panel, 1, 8, bits[::-1]))]
        for width in WIDTHS:
            verified_arm(runs, width, from_runs(runs))
    cases = ((0, 1, 0, 2, 0, 3), (0, 1, 0, 1, 0, 2, 0), (0, 1, 2, 0, 2, 1, 0, 3))
    support_sizes = []
    for i, original in enumerate(cases):
        expected = {trail for trail in product(sorted(set(original)), repeat=len(original))
                    if trail[0] == original[0] and trail[-1] == original[-1]
                    and local_edges(trail) == local_edges(original)}
        randomizer = random.Random(f"W310|sampler-preflight|{i + 1}")
        sampled = {tuple(euler_draw(original, randomizer)) for _ in range(256)}
        assert expected == sampled
        support_sizes.append(len(expected))
    return {"tiny_scan_width_packets": 512, "tiny_euler_support": support_sizes,
            "tiny_euler_draws_per_case": 256}


def control_census():
    by_width = {}
    for width in WIDTHS:
        rows = []
        for index in range(1, N_CONTROL + 1):
            positive, negative, target, decoy, negative_call, odds = fixture(index, width)
            pos = verified_arm(positive, width, from_runs(positive))
            neg = verified_arm(negative, width, from_runs(negative))
            assert pos[0] == neg[0] and pos[2] == neg[2]
            assert decoy in pos[0].hits and pos[3] >= 2
            if pos[2] == target:
                assert bool(neg[-1]["score"]) == negative_call
            rows.append(dict(index=index, target=target, selected=pos[2], candidate_count=pos[3],
                             positive=pos[-1], negative=neg[-1], positive_call=pos[2] == target
                             and pos[-1]["score"] > 0, negative_call=neg[-1]["score"] > 0,
                             exact_target_null_calls=odds[0], exact_target_null_total=odds[1]))
        positives = sum(row["positive_call"] for row in rows)
        false_calls = sum(row["negative_call"] for row in rows)
        by_width[width] = dict(positive_calls=positives, false_calls=false_calls,
                               passes=positives >= 18 and false_calls <= 2, cases=rows)
    return by_width


def null_reruns(runs):
    cards = {width: [] for width in WIDTHS}
    packets = set()
    changes = []
    varying_coordinates = set()
    for case in range(1, N_NULL + 1):
        rng = random.Random(f"W310|euler|{case}")
        draw = []
        different = 0
        for run in runs:
            got = tuple(euler_draw(run.word, rng))
            assert len(got) == len(run.word) and (got[0], got[-1]) == (run.word[0], run.word[-1])
            assert Counter(got) == Counter(run.word) and local_edges(got) == local_edges(run.word)
            if got != run.word:
                varying_coordinates.add((NAMES[run.panel], run.row, run.start))
                different += sum(a != b for a, b in zip(run.word, got))
            draw.append(Run(run.panel, run.row, run.start, got))
        packets.add(tuple(row.word for row in draw))
        changes.append(different)
        slots = from_runs(draw)
        for width in WIDTHS:
            _, held, pair, n, outcome = verified_arm(draw, width, slots)
            ceiling = exposure(held.heads)
            cards[width].append(dict(pair=pair, training_candidates=n, all_head_max=ceiling["all_max"],
                                     all_head_across_max=ceiling["across_panels_max"],
                                     heads_reaching_floor=len(ceiling["reaching_floor"]), **outcome))
    summary = dict(changed_cells_histogram=dict(sorted(Counter(changes).items())),
                   changed_runs=sorted(varying_coordinates), distinct_packets=len(packets),
                   run_inventories_checked=N_NULL * len(runs))
    return cards, summary


def describe_arm(runs, physical_slots, geometry, width, rows):
    training, held, pair, n_candidates, eye = verified_arm(runs, width, physical_slots)
    independent_inventory = inventory(physical_slots, width, HELD)
    marker_inventory = inventory_heads(runs, width, HELD)
    assert marker_inventory == independent_inventory
    floor_upper = exposure(marker_inventory)
    floor_actual = exposure(held.heads)
    bound_witness = {" ".join(map(str, head)): [[NAMES[p], at] for p, at in marker_inventory[head]]
                     for head in floor_upper["tied_max_heads"]}
    floor_actual["max_witnesses"] = {" ".join(map(str, head)): [[NAMES[p], at] for p, at in held.heads[head]]
                                    for head in floor_actual["tied_max_heads"]}
    null_tail = 1 + sum(row["score"] >= eye["score"] for row in rows)
    assert all(row["all_head_across_max"] <= floor_upper["across_panels_max"] for row in rows)
    return dict(training=counts(training), held=counts(held), selected_pair=pair, training_candidates=n_candidates,
                eye=eye, held_eligible_exposure=floor_actual,
                held_marker_inventory_upper={**floor_upper, "max_witnesses": bound_witness},
                training_replay=selected_table(training, pair, width, geometry),
                held_replay=selected_table(held, pair, width, geometry),
                null_summary=dict(tail_numerator=null_tail, tail_denominator=len(rows) + 1,
                                  score_histogram=dict(sorted(Counter(row["score"] for row in rows).items())),
                                  nulls_with_selection=sum(row["pair"] is not None for row in rows),
                                  nulls_with_selected_exposure=sum(row["exposed"] for row in rows),
                                  nulls_with_any_head_exposure=sum(row["heads_reaching_floor"] > 0 for row in rows),
                                  max_any_head_across=max(row["all_head_across_max"] for row in rows)),
                null_rows=rows)


def run():
    started, start_wall, start_cpu = utc(), time.perf_counter(), time.process_time()
    freeze = json.loads(FREEZE.read_text())
    assert {key: freeze[key] for key in frozen_sources()} == frozen_sources()
    preflight = test_implementations()
    controls = control_census()
    controls_done = utc()
    opened = utc()
    bodies, masks, by_panel, physical, atlas, intervals, pins = read_inputs()
    slots, geometry = native(physical, by_panel, atlas, intervals, masks)
    runs = make_runs(bodies, masks)
    assert from_runs(runs) == slots
    cards, null_summary = null_reruns(runs)
    arms = {width: describe_arm(runs, slots, geometry, width, cards[width]) for width in WIDTHS}
    receipt = dict(started_utc=started, controls_done_utc=controls_done, opened_utc=opened, completed_utc=utc(),
                   elapsed_seconds=time.perf_counter() - start_wall, cpu_seconds=time.process_time() - start_cpu,
                   freeze_sha256=digest(FREEZE.read_bytes()), input_sha256=pins,
                   widths=WIDTHS, gaps=list(GAPS), train=[NAMES[i] for i in sorted(TRAIN)],
                   held=[NAMES[i] for i in sorted(HELD)], atlas_passages=intervals,
                   geometry={name: dict(body=len(bodies[p]), masked=len(masks[p]), accessible=len(slots[p]),
                                        runs=[[row, lo, lo + len(word)] for panel, row, lo, word in runs if panel == p])
                             for p, name in enumerate(NAMES)},
                   preflight=preflight, control_census=controls, arms=arms, euler_packets=null_summary)
    write(OUT / "screen.json", receipt)
    for width in WIDTHS:
        rec = arms[width]
        print(json.dumps({"width": width, "eye": rec["eye"], "pair": rec["selected_pair"],
                          "training_candidates": rec["training_candidates"], "controls": {
                              name: controls[width][name] for name in ("positive_calls", "false_calls", "passes")},
                          "eligible_ceiling": rec["held_eligible_exposure"]["across_panels_max"],
                          "inventory_ceiling": rec["held_marker_inventory_upper"]["across_panels_max"],
                          "null": rec["null_summary"]}, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "run"))
    options = parser.parse_args()
    if options.action == "freeze":
        assert not FREEZE.exists()
        write(FREEZE, {"utc": utc(), "control_count_per_width": N_CONTROL, "null_draws": N_NULL,
                       "python": sys.version, **frozen_sources()})
    else:
        run()
