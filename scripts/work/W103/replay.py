"""Replay the Trifid geometry census and all scored packets independently."""

import hashlib
import json
import random
import signal
import sys
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W033"))
from replay import connected_components, graph, reencode, shortest_path, wire_by_source_slot


ROOT = Path(__file__).resolve().parents[3]
RECEIPT = ROOT / "results/work/W103/screen.json"
SOURCES = ("scripts/work/W018/hidden_trifid.py", "scripts/work/W018/replay_closure.py",
           "scripts/work/W033/screen.py", "scripts/work/W033/replay.py",
           "scripts/work/W103/screen.py", "scripts/work/W103/replay.py")
SIZE = 26
PERIODS = (3, 5, 7)
AXES = range(3)
MENU = [(periods, 0) for periods in sorted(set(permutations(PERIODS)) - {PERIODS})]
MENU += [(PERIODS, shift) for shift in range(1, 12)]
START_SEED = 2026120310300
STAGES = ("training", "combined")


def forward_triples(row, period):
    """Reassemble woven triples one output cell at a time."""
    outputs = []
    for block in range(0, SIZE, period):
        length = min(period, SIZE - block)
        digits = [row[block + offset][axis]
                  for axis, offset in (divmod(i, length) for i in range(3 * length))]
        outputs.extend(tuple(digits[i:i + 3]) for i in range(0, len(digits), 3))
    return outputs


def symbolic_words(spans):
    outputs = []
    for row, period in enumerate(PERIODS):
        start, stop = spans[row - 1] if row else (0, 0)
        plaintext = [tuple((0 if start <= i < stop else row, i, axis) for axis in AXES)
                     for i in range(SIZE)]
        outputs.extend(forward_triples(plaintext, period))
    names = {word: label for label, word in enumerate(sorted(set(outputs)))}
    return [names[word] for word in outputs]


def alignments(span, shift):
    start, stop = span
    right = list(range(start, stop))
    return zip(range(start, stop), right[shift:] + right[:shift])


def has_direct(same_axis, aliases=None):
    masks = {}
    for a, b, bit in same_axis:
        if aliases is not None:
            a, b = aliases[a], aliases[b]
        if a == b:
            continue
        key = (a, b) if a < b else (b, a)
        mask = masks.get(key, 0) | bit
        if mask == 7:
            return True
        masks[key] = mask
    return False


def coordinate_edges(wires, span, right, shift):
    return {tuple(sorted((wires[0][i, a], wires[right][j, a])))
            for i, j in alignments(span, shift) for a in AXES}


def geometry_census():
    intervals = [(start, stop) for start in range(12) for stop in range(start + 12, SIZE + 1)
                 if stop - start <= 23]
    unique_rows = [list(range(panel * SIZE, (panel + 1) * SIZE)) for panel in range(3)]
    wires = [[wire_by_source_slot(row, period) for row, period in zip(unique_rows, periods)]
             for periods, _ in MENU]
    words = {}
    for right, span, i in product((1, 2), intervals, range(len(MENU))):
        ties = coordinate_edges(wires[i], span, right, MENU[i][1])
        same_axis = sorted((a, b, 1 << u) for (a, u), (b, v) in ties if u == v)
        words[right, span, i] = (same_axis, has_direct(same_axis))
    histogram = Counter()
    digest = hashlib.sha256()
    selected = None
    for left, right in product(intervals, repeat=2):
        spans = (left, right)
        aliases = symbolic_words(spans)
        clean = []
        guaranteed_clean = []
        for i in range(len(MENU)):
            first, direct_first = words[1, left, i]
            second, direct_second = words[2, right, i]
            # Raw position pairs from different windows have different receiving rows.
            if direct_first or direct_second:
                continue
            clean.append(i)
            if not has_direct(first + second, aliases):
                guaranteed_clean.append(i)
        histogram[len(clean), len(guaranteed_clean)] += 1
        digest.update((json.dumps([spans, clean, guaranteed_clean], separators=(",", ":"))
                       + "\n").encode())
        first_source, second_source = (set(range(*span)) for span in spans)
        rank = (-len(guaranteed_clean), -len(clean), len(first_source) + len(second_source),
                -len(first_source | second_source), left[0], len(first_source),
                right[0], len(second_source))
        if len(clean) >= 2 and (selected is None or rank < selected["rank"]):
            selected = {"spans": spans, "rank": rank, "index_clean": clean,
                        "symbolic_clean": guaranteed_clean}
    return {"geometries": len(intervals) ** 2, "rival_checks": len(intervals) ** 2 * len(MENU),
            "clean_count_histogram": [[a, b, n] for (a, b), n in sorted(histogram.items())],
            "geometry_menu_sha256": digest.hexdigest(), "selected": selected}


def reproduce_plant(seed, spans, ciphertext):
    rng = random.Random(seed)
    cube = [(a, b, c) for a in range(5) for b in range(5) for c in range(5)]
    bank = rng.sample(cube, 27)
    independent = [[bank[rng.randrange(27)] for _ in range(SIZE)] for _ in PERIODS]
    source = [tuple(independent[0])]
    for row, (start, stop) in enumerate(spans, 1):
        source.append(tuple(independent[0 if start <= pos < stop else row][pos]
                            for pos in range(SIZE)))
    raw = [forward_triples(row, period) for row, period in zip(source, PERIODS)]
    distinct = set().union(*map(set, raw))
    chart = sorted(distinct) + rng.sample(sorted(set(cube) - distinct), 83 - len(distinct))
    rng.shuffle(chart)
    assert len(chart) == len(set(chart)) == 83 and set(chart) <= set(cube)
    assert tuple(reencode(row, period, chart) for row, period in zip(source, PERIODS)) == ciphertext
    assert [list(map(chart.__getitem__, row)) for row in ciphertext] == raw
    for row, span in enumerate(spans, 1):
        start, stop = span
        assert source[0][start:stop] == source[row][start:stop]
    return source, chart


def replay_setting(ciphertext, chart, periods, spans, shift):
    wires = [wire_by_source_slot(row, period) for row, period in zip(ciphertext, periods)]
    decoded = [tuple(tuple(chart[label][axis] for label, axis in
                           (wire[pos, a] for a in AXES)) for pos in range(SIZE))
               for wire in wires]
    edge_sets = [coordinate_edges(wires, span, right, shift)
                 for right, span in enumerate(spans, 1)]
    mismatches = [sum(decoded[0][i] != decoded[right][j]
                      for i, j in alignments(span, shift))
                  for right, span in enumerate(spans, 1)]
    neighbors = graph(edge_sets)
    direct = sorted([a, b] for a in range(83) for b, axis in neighbors[a, 0]
                    if a < b and axis == 0 and all((b, u) in neighbors[a, u] for u in (1, 2)))
    return decoded, edge_sets, {"known_chart_mismatches": mismatches, "all_direct_pairs": direct}


def stage(edge_sets):
    components = connected_components(graph(edge_sets))
    by_triple = defaultdict(list)
    for label in range(83):
        by_triple[tuple(components[label, axis] for axis in AXES)].append(label)
    collisions = sorted(list(pair) for labels in by_triple.values()
                        for pair in combinations(labels, 2))
    return {"classes": len(set(components.values())), "colliding_labels": collisions,
            "rejected": bool(collisions)}


def replay_stages(edge_sets, recorded):
    calculated = [stage(edge_sets[:end]) for end in (1, 2)]
    assert recorded == dict(zip(STAGES, calculated))
    return calculated


def certify_added(seed, i, edge_sets, collisions):
    left, right = collisions[0]
    neighbors = graph(edge_sets)
    paths = []
    for axis in AXES:
        path = shortest_path(neighbors, (left, axis), (right, axis))
        edges = [tuple(sorted((a, b))) for a, b in zip(path, path[1:])]
        windows = [[n for n, span in enumerate(edge_sets, 1) if edge in span] for edge in edges]
        assert all(windows)
        paths.append({"path": path, "edge_windows": windows})
    assert any(len(p["path"]) >= 3 for p in paths)
    assert any([2] in p["edge_windows"] for p in paths)
    return {"seed": seed, "menu_index": i, "pair": [left, right], "paths": paths}


def replay_packet(packet, spans, index_clean):
    seed = packet["seed"]
    ciphertext = tuple(map(tuple, packet["ciphertext"]))
    assert tuple(map(len, ciphertext)) == (SIZE,) * 3
    assert len(set().union(*map(set, ciphertext))) == packet["occupied_labels"]
    source, chart = reproduce_plant(seed, spans, ciphertext)
    decoded, edge_sets, diagnostics = replay_setting(ciphertext, chart, PERIODS, spans, 0)
    assert decoded == source and packet["true"]["known_chart_matches_source"]
    assert diagnostics == {"known_chart_mismatches": [0, 0], "all_direct_pairs": []}
    assert all(packet["true"][k] == v for k, v in diagnostics.items())
    assert all(chart[a][u] == chart[b][v] for span in edge_sets for (a, u), (b, v) in span)
    true = not any(s["rejected"] for s in replay_stages(edge_sets, packet["true"]["stages"]))

    collected = []
    eligibility = []
    reason_counts = Counter()
    for i, ((periods, shift), record) in enumerate(zip(MENU, packet["rivals"])):
        if i not in index_clean:
            assert record == {"ineligible_reasons": ["position_direct"]}
            reason_counts["position_direct"] += 1
            continue
        _, edges, diagnostics = replay_setting(ciphertext, chart, periods, spans, shift)
        assert all(record[k] == v for k, v in diagnostics.items())
        reasons = [f"known_chart_window_{n}_fits"
                   for n, count in enumerate(diagnostics["known_chart_mismatches"], 1) if not count]
        if diagnostics["all_direct_pairs"]:
            reasons.append("label_direct")
        assert reasons == record["ineligible_reasons"]
        reason_counts.update(reasons)
        if not reasons:
            eligibility.append(i)
        collected.append((i, edges, record))
    assert len(packet["rivals"]) == len(MENU)
    assert eligibility == packet["eligible"]
    selected = eligibility[:2] if len(eligibility) >= 2 else []
    assert selected == packet["selected"]
    scored = []
    witnesses = []
    for i, edges, record in collected:
        assert ("stages" in record) == (i in selected)
        if i not in selected:
            continue
        first, union = replay_stages(edges, record["stages"])
        scored.append((first["rejected"], union["rejected"]))
        if union["rejected"] and not first["rejected"]:
            witnesses.append(certify_added(seed, i, edges, union["colliding_labels"]))
    return true, len(eligibility), reason_counts, scored, witnesses


def main():
    signal.alarm(300)
    started = perf_counter()
    receipt = json.loads(RECEIPT.read_text())
    protocol = (ROOT / "notes/work/WORK_W103.md").read_text()
    protocol = protocol.split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## What was run", 1)[0]
    assert receipt["protocol_sha256"] == hashlib.sha256(protocol.encode()).hexdigest()
    assert receipt["source_sha256"] == {
        p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in SOURCES}
    assert receipt["menu"] == json.loads(json.dumps(MENU))
    assert receipt["seeds"] == [START_SEED, START_SEED + 63]
    geometry = geometry_census()
    assert receipt["geometry"] == json.loads(json.dumps(geometry))
    after_geometry = perf_counter()
    winner = geometry["selected"]
    counts = Counter()
    histogram = Counter()
    reason_counts = Counter()
    witnesses = []
    packets = receipt["packets"]
    for seed, packet in enumerate(packets, START_SEED):
        assert seed == packet["seed"] < START_SEED + 64
        assert counts["retained"] < 12
        true, eligible, reasons, scored, added = replay_packet(
            packet, winner["spans"], set(winner["index_clean"]))
        counts["drawn"] += 1
        counts["true_survived"] += true
        counts["retained"] += bool(scored)
        counts["added_rejection_packets"] += bool(added)
        counts["selected_rivals"] += len(scored)
        counts["training_rejections"] += sum(first for first, _ in scored)
        counts["union_rejections"] += sum(union for _, union in scored)
        histogram[eligible] += 1
        reason_counts.update(reasons)
        witnesses.extend(added)
    if winner:
        assert counts["retained"] == 12 or counts["drawn"] == 64
    else:
        assert not packets
    for key in ("drawn", "true_survived", "retained", "added_rejection_packets",
                "selected_rivals", "training_rejections", "union_rejections"):
        assert counts[key] == receipt["summary"][key]
    assert receipt["summary"]["eligible_count_histogram"] == list(
        map(list, sorted(histogram.items())))
    assert reason_counts == receipt["summary"]["ineligible_reason_counts"]
    verdict = "UNCLEAR"
    if counts["retained"] == 12 and counts["true_survived"] == counts["drawn"]:
        if counts["added_rejection_packets"] >= 6:
            verdict = "TOOL"
        elif counts["added_rejection_packets"] == 0:
            verdict = "NOTHING"
    assert verdict == receipt["summary"]["outcome_pending_replay"]
    print(json.dumps({"verdict": verdict, "counts": dict(counts),
                      "geometry_rival_checks": geometry["rival_checks"],
                      "packet_rival_checks": len(packets) * len(MENU),
                      "stages_replayed": 2 * (len(packets) + counts["selected_rivals"]),
                      "plant_positions_replayed": len(packets) * 3 * SIZE,
                      "added_rejection_witnesses": witnesses,
                      "geometry_seconds": after_geometry - started,
                      "wall_seconds": perf_counter() - started},
                     separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
