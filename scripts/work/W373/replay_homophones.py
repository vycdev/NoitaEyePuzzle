"""Replay stationary-alias fits via physical equality classes and set joins."""

import hashlib
from itertools import permutations
import json
from time import perf_counter
from collections import defaultdict
import random

from framing import ROOT
from replay import literal_positions, physical, read_source


OUT = ROOT / "results/work/W373/homophones_replay.json"


def groups(tape):
    gathered = defaultdict(list)
    for index, value in enumerate(tape):
        gathered[value].append(index)
    return gathered


def constraints(tape, split):
    classes = groups(tape)
    repeated = [(offsets[0], index) for offsets in classes.values() for index in offsets[1:]]
    repeated.sort(key=lambda pair: pair[1])
    forecasted = sorted(index for offsets in classes.values() if offsets[0] < split
                       for index in offsets if index >= split)
    return classes, repeated, forecasted


def read_candidate(plain, repeated):
    return next((pair for pair in repeated if plain[pair[0]] != plain[pair[1]]), None)


def index_placements(bodies, seams, units):
    windows = []
    for pair, lines in units.items():
        split = len(lines[0])
        for coords in literal_positions(bodies, seams, lines):
            panel, _, _, start, stop = coords
            tape = bodies[panel][start:stop]
            classes, arcs, forecasted = constraints(tape, split)
            windows.append((pair, coords, tape, classes, arcs, forecasted))
    indexed_edges = []
    for (i, origin), (j, target) in permutations(enumerate(windows), 2):
        pair_a, a, _, origin_classes, _, local_a = origin
        pair_b, b, _, target_classes, _, local_b = target
        if a[0] == b[0]:
            continue
        shared = origin_classes.keys() & target_classes.keys()
        cross = sorted(pos for glyph in shared for pos in target_classes[glyph] if pos >= len(units[pair_b][0]))
        joins = tuple((origin_classes[glyph][0], target_classes[glyph][0]) for glyph in shared)
        floor = min(len(local_a), len(local_b), len(cross))
        indexed_edges.append((i, j, pair_a == pair_b, cross, floor, joins))
    return windows, indexed_edges


def replay_menu(indexed, units, recorded=None):
    local = {pair: dict(eligible=0, train_ok=0, compatible=0, structural_five=0, qualified=0, structural_max=0)
             for pair in units}
    transfers = {kind: dict(eligible=0, structural_five=0, joint=0, qualified=0, max_structural=0)
                 for kind in ("same", "different")}
    windows, edges = indexed
    viable = []
    verified = []
    coord_keys = ("panel", "arm", "seam", "start", "stop")
    spellings = {pair: lines[0] + lines[1] for pair, lines in units.items()}
    for pair, coords, tape, classes, arcs, forecasted in windows:
        plain = spellings[pair]
        split = len(units[pair][0])
        bad = read_candidate(plain, arcs)
        viable.append(bad is None)
        counts = local[pair]
        if recorded is not None:
            row = recorded["rows"][pair][counts["eligible"]]
            assert coords == tuple(row["position"][key] for key in coord_keys)
            assert tape == tuple(row["tape"])
            assert forecasted == row["forecast_positions"]
            assert row["distinct_forecast_glyphs"] == len({tape[index] for index in forecasted})
            assert row["conflict"] == (list(bad) if bad else None)
            assert row["train_ok"] == (bad is None or bad[1] >= split)
            assert row["conflict_witness"] == (None if bad is None else [
                dict(body=coords[3] + i, raw=coords[3] + i + 1, glyph=tape[i], source=plain[i]) for i in bad])
            expected_chart = {} if bad else {str(glyph): plain[offsets[0]] for glyph, offsets in classes.items()}
            assert row["chart"] == expected_chart
        counts["eligible"] += 1
        counts["train_ok"] += bad is None or bad[1] >= split
        counts["compatible"] += bad is None
        counts["structural_five"] += len(forecasted) >= 5
        counts["qualified"] += bad is None and len(forecasted) >= 5
        counts["structural_max"] = max(counts["structural_max"], len(forecasted))
    for i, j, same, cross, floor, joins in edges:
        a, b = windows[i], windows[j]
        plain_a, plain_b = spellings[a[0]], spellings[b[0]]
        joint = viable[i] and viable[j] and all(plain_a[x] == plain_b[y] for x, y in joins)
        counts = transfers["same" if same else "different"]
        counts["eligible"] += 1
        counts["structural_five"] += floor >= 5
        counts["joint"] += joint
        counts["qualified"] += joint and floor >= 5
        counts["max_structural"] = max(counts["max_structural"], floor)
        if joint and recorded is not None:
            verified.append(dict(origin_pair=a[0], target_pair=b[0], origin=dict(zip(coord_keys, a[1])),
                                 target=dict(zip(coord_keys, b[1])), cross_positions=cross,
                                 cross_distinct_glyphs=len({b[2][index] for index in cross}), qualified=floor >= 5))
    if recorded is not None:
        assert recorded["local"] == local
        assert recorded["transfer"] == transfers
        assert verified == recorded["joint_witnesses"]
    return [local[pair][metric] for pair in "AB" for metric in ("compatible", "qualified")] + [
        transfers[kind][metric] for kind in ("same", "different") for metric in ("joint", "qualified")]


def replay_plant(plan, packet, units, wrong):
    pair = plan["target_pair"]
    banks = packet["banks"]
    for bank in banks.values():
        assert all(len(aliases) == plan["aliases"] for aliases in bank.values())
        assert len({glyph for aliases in bank.values() for glyph in aliases}) == len(bank) * plan["aliases"]
    for arm, bodies in packet["arms"].items():
        assert all(all(a != b for a, b in zip(tape, tape[1:])) for tape in bodies.values())
        origin, target = plan["origin"], plan["target"]
        assert origin["panel"] != target["panel"]
        a = bodies[origin["panel"]][origin["start"]:origin["stop"]]
        b = bodies[target["panel"]][target["start"]:target["stop"]]
        first = units["A"][0] + units["A"][1]
        text = (wrong if arm == "wrong" else units)[pair]
        expected = text[0] + text[1]
        right = units[pair][0] + units[pair][1]
        assert len(a) == len(first) and len(b) == len(expected) == len(right)
        assert all(glyph in banks["shared"][char] for char, glyph in zip(first, a))
        assert all(glyph in banks["independent" if arm == "independent" else "shared"][char]
                   for char, glyph in zip(expected, b))
        split_a, split_b = len(units["A"][0]), len(units[pair][0])
        local_a = sum(glyph in a[:split_a] for glyph in a[split_a:])
        local_b = sum(glyph in b[:split_b] for glyph in b[split_b:])
        cross = sum(glyph in a for glyph in b[split_b:])
        answers = defaultdict(set)
        for glyph, char in zip(a + b, first + right):
            answers[glyph].add(char)
        joint = all(len(chars) == 1 for chars in answers.values())
        assert plan["arms"][arm] == dict(origin_forecasts=local_a, target_forecasts=local_b,
                                         cross_forecasts=cross, joint=joint,
                                         qualified=joint and min(local_a, local_b, cross) >= 5)


def run():
    start = perf_counter()
    saved = json.loads((ROOT / "results/work/W373/homophones.json").read_text(encoding="utf-8"))
    bulk = (ROOT / "generated/work_W373/homophone_plants.json").read_bytes()
    packets = json.loads(bulk)
    units = read_source()["letter"]
    wrong = {pair: (units[pair][0], units[other][1]) for pair, other in ("AB", "BA")}
    bodies, seams = physical()
    indexed = index_placements(bodies, seams, units)
    changed = index_placements(bodies, seams, wrong)
    replay_menu(indexed, units, saved["observed"])
    replay_menu(changed, wrong, saved["wrong"])
    assert len(packets) == len(saved["plants"])
    for plan, packet in zip(saved["plants"], packets):
        replay_plant(plan, packet, units, wrong)
    rng = random.Random(saved["null"]["seed"])
    for expected in saved["null"]["draw_counts"]:
        shuffled = {}
        for pair in "AB":
            new = []
            for line in units[pair]:
                tokens = list(line)
                rng.shuffle(tokens)
                new.append(tuple(tokens))
            shuffled[pair] = tuple(new)
        assert replay_menu(indexed, shuffled) == expected
    receipt = {"eye_windows_with_switched": len(indexed[0]) + len(changed[0]),
               "eye_ordered_edges_with_switched": len(indexed[1]) + len(changed[1]),
               "plants": len(packets), "plant_arms": 3 * len(packets), "plant_bulk_sha256": hashlib.sha256(bulk).hexdigest(),
               "plant_bulk_bytes": len(bulk), "null_draws": len(saved["null"]["draw_counts"]),
               "runtime_seconds": perf_counter() - start}
    OUT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt))


if __name__ == "__main__":
    run()
