"""Exhaust one optional source-cell omission per registered Trifid window."""

import hashlib
import json
import random
import signal
from collections import Counter
from itertools import product
from pathlib import Path
from time import perf_counter

import registration as reg
from joint import minimize_witness, verify_witness
from registration_replay import replay_setting, wire_by_source_slot
from scripts.work.W103.replay import forward_triples, reencode, stage
from hidden_trifid import Closure


START = 2026120311000
TITLE = "### Follow-up 9 — Allow one exceptional aligned cell in each window\n"
SOURCE = reg.ROOT / "results/work/W103/subwindows.json"


def primary_relations(rows, periods, pair, shift):
    maps = [reg.inverse_slots(row, period) for row, period in zip(rows, periods)]
    return [tuple(tuple(zip(maps[0][i], maps[n][j])) for i, j in reg.aligned(window, shift))
            for n, window in enumerate(pair, 1)]


def replay_relations(rows, periods, pair, shift):
    maps = [wire_by_source_slot(row, period) for row, period in zip(rows, periods)]
    windows = []
    for row, (a, b, width) in enumerate(pair, 1):
        right = list(range(b, b + width))
        rotated = right[shift:] + right[:shift]
        windows.append([frozenset(tuple(sorted((maps[0][i, axis], maps[row][j, axis])))
                                  for axis in range(3)) for i, j in zip(range(a, a + width), rotated)])
    return windows


def remaining_cells(relations, drop):
    return [cell for i, cell in enumerate(relations) if i != drop]


def primary_result(windows, omissions):
    closure = Closure(reg.LABEL_COUNT)
    for window, drop in zip(windows, omissions):
        for cell in remaining_cells(window, drop):
            for a, b in cell:
                closure.parents[closure.root(a)] = closure.root(b)
    return closure.summarize()["colliding_labels"]


def remaining_edges(windows, omissions):
    return [set().union(*remaining_cells(window, drop)) for window, drop in zip(windows, omissions)]


def exact_erasures(rows, periods, pair, shift):
    direct = primary_relations(rows, periods, pair, shift)
    replay = replay_relations(rows, periods, pair, shift)
    options = tuple((None, *range(width)) for _, _, width in pair)
    counts = Counter()
    checked = 0
    kept = None
    digest = hashlib.sha256()
    for omissions in product(*options):
        result = primary_result(direct, omissions)
        independent = stage(remaining_edges(replay, omissions))["colliding_labels"]
        assert [list(pair) for pair in result] == independent
        checked += 1
        digest.update((json.dumps([omissions, independent], separators=(",", ":")) + "\n").encode())
        if not result:
            count = sum(x is not None for x in omissions)
            counts[count] += 1
            if kept is None or count < kept[0]:
                kept = (count, omissions)
    certificate = None
    if kept is None:
        # A representative proof after omitting the first cell in both windows.
        omissions = (0, 0)
        edges = remaining_edges(replay, omissions)
        collision = stage(edges)["colliding_labels"][0]
        proof = minimize_witness(collision, edges)
        certificate = {"omissions": omissions, "labels": collision,
                       "edges": verify_witness(collision, proof, edges)}
    return {"patterns_checked": checked, "surviving_patterns_by_omissions": sorted(counts.items()),
            "first_minimum_retained": kept, "patterns_sha256": digest.hexdigest(),
            "representative_proof": certificate}


def altered_control(seed, source, menu):
    cube = list(product(range(5), repeat=3))
    bank = random.Random(seed).sample(cube, 27)
    edits = random.Random(seed + 10000)
    chart_rng = random.Random(seed + 20000)
    edited = list(map(list, source))
    positions = []
    for row in (1, 2):
        spans = [set(range(pair[row - 1][1], pair[row - 1][1] + pair[row - 1][2]))
                 for _, pair in menu]
        pos = edits.choice(sorted(set.intersection(*spans)))
        choices = [cell for cell in bank if cell != source[row][pos]]
        edited[row][pos] = edits.choice(choices)
        positions.append(pos)
    woven = [reg.weave(row, period) for row, period in zip(edited, reg.PERIODS)]
    used = set().union(*map(set, woven))
    chart = sorted(used) + chart_rng.sample(sorted(set(cube) - used), 83 - len(used))
    chart_rng.shuffle(chart)
    labels = {word: label for label, word in enumerate(chart)}
    rows = tuple(tuple(labels[word] for word in row) for row in woven)
    assert len(chart) == len(set(chart)) == 83 and set(chart) <= set(cube)
    assert set().union(*map(set, edited)) <= set(bank)
    assert tuple(reencode(row, period, chart) for row, period in zip(edited, reg.PERIODS)) == rows
    assert [forward_triples(row, period) for row, period in zip(edited, reg.PERIODS)] == list(map(list, woven))
    return list(map(tuple, edited)), chart, rows, positions


def run_controls(frozen):
    controls = []
    for seed in range(START, START + 16):
        source, chart, clean = reg.make_plant(seed, frozen["tracts"])
        assert len(chart) == len(set(chart)) == 83
        assert tuple(reencode(row, period, chart) for row, period in zip(source, reg.PERIODS)) == clean
        edited, edited_chart, rows, positions = altered_control(seed, source, frozen["menu"])
        reports = []
        for i, pair in frozen["menu"]:
            decoded, clean_edges, diagnostics = replay_setting(clean, chart, reg.PERIODS, pair, 0)
            assert tuple(decoded) == source and diagnostics["known_chart_mismatches"] == [0, 0]
            assert not stage(clean_edges)["rejected"]
            decoded, edited_edges, diagnostics = replay_setting(rows, edited_chart, reg.PERIODS, pair, 0)
            assert decoded == edited and diagnostics["known_chart_mismatches"] == [1, 1]
            drops = []
            for row, (a, b, width) in enumerate(pair, 1):
                mismatches = [k for k in range(width) if decoded[0][a + k] != decoded[row][b + k]]
                assert mismatches == [positions[row - 1] - b]
                drops.append(mismatches[0])
            relations = replay_relations(rows, reg.PERIODS, pair, 0)
            edges = remaining_edges(relations, drops)
            assert all(edited_chart[a][u] == edited_chart[b][v] for span in edges
                       for (a, u), (b, v) in span)
            report = exact_erasures(rows, reg.PERIODS, pair, 0)
            assert report["first_minimum_retained"] is not None
            reports.append({"menu_index": i, "clean_retained": True, "edited_exact_rejected": (
                stage(edited_edges)["rejected"]), "planted_omissions": drops, **report})
        controls.append({"seed": seed, "clean": clean, "edited": rows, "positions": positions,
                         "clean_chart": chart, "edited_chart": edited_chart, "registrations": reports})
    return controls


def main():
    signal.alarm(300)
    started = perf_counter()
    protocol = reg.NOTE.read_text().split(TITLE, 1)[1]
    protocol = protocol.split("\n## Results", 1)[0].split("\n### Follow-up", 1)[0].rstrip()
    original = SOURCE.read_bytes()
    source = json.loads(original)
    frozen = source["layout"]["selected"]
    rivals = []
    for packet in source["packets"]:
        rows = tuple(map(tuple, packet["ciphertext"]))
        for i in packet["selected"]:
            periods, shift = reg.MENU[i]
            pair = dict(frozen["menu"])[i]
            report = exact_erasures(rows, periods, pair, shift)
            exact = packet["rivals"][i]["stages"]["combined"]["rejected"]
            kept = report["first_minimum_retained"]
            assert (kept is None or kept[0] > 0) == exact
            rivals.append({"seed": packet["seed"], "menu_index": i, "exact_rejected": exact, **report})
    controls = run_controls(frozen)
    edited = [r for ctrl in controls for r in ctrl["registrations"]]
    tolerant = [record for record in rivals if record["first_minimum_retained"] is None]
    packet_count = len({r["seed"] for r in tolerant})
    summary = {"rivals": len(rivals), "exact_rejections": sum(r["exact_rejected"] for r in rivals),
               "tolerant_rejections": len(tolerant), "packets_with_tolerant_rejection": packet_count,
               "rival_patterns_checked": sum(r["patterns_checked"] for r in rivals),
               "minimum_omission_counts": sorted(Counter(
                   r["first_minimum_retained"][0] if r["first_minimum_retained"] else 3
                   for r in rivals).items()),
               "edited_registrations": len(edited),
               "edited_exact_rejections": sum(r["edited_exact_rejected"] for r in edited),
               "edited_tolerant_rejections": sum(r["first_minimum_retained"] is None for r in edited),
               "edited_patterns_checked": sum(r["patterns_checked"] for r in edited),
               "robustness_demonstrated": packet_count >= 6}
    print(json.dumps({"protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
                      "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                      "input_sha256": hashlib.sha256(original).hexdigest(),
                      "summary": summary, "rivals": rivals, "controls": controls,
                      "wall_seconds": perf_counter() - started},
                     separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
