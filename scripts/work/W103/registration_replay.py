"""Verify the independently registered geometry menu and packet results."""

import hashlib
import json
import random
import signal
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.work.W103.replay import (AXES, MENU, PERIODS, ROOT, SIZE, certify_added,
                                     forward_triples, graph, has_direct, reencode,
                                     replay_stages, wire_by_source_slot)


START = 2026120310400
PINNED_SOURCES = ("scripts/work/W018/hidden_trifid.py", "scripts/work/W018/replay_closure.py",
                  "scripts/work/W033/replay.py", "scripts/work/W103/screen.py",
                  "scripts/work/W103/replay.py", "scripts/work/W103/registration.py",
                  "scripts/work/W103/registration_replay.py")


def aligned(window, shift):
    a, b, count = window
    right = list(range(b, b + count))
    return zip(range(a, a + count), right[shift:] + right[:shift])


def coordinate_edges(wires, window, row, shift):
    return {tuple(sorted((wires[0][i, a], wires[row][j, a])))
            for i, j in aligned(window, shift) for a in AXES}


def source_origin(row, pos, pair):
    if row:
        start, receiver, count = pair[row - 1]
        if receiver <= pos < receiver + count:
            return 0, pos - receiver + start
    return row, pos


def symbolic_words(pair):
    outputs = []
    for row, period in enumerate(PERIODS):
        source = [tuple((*source_origin(row, pos, pair), axis) for axis in AXES)
                  for pos in range(SIZE)]
        outputs.extend(forward_triples(source, period))
    names = {word: label for label, word in enumerate(sorted(set(outputs)))}
    return [names[word] for word in outputs]


def verify_census():
    menu = sorted((a, b, n) for n in range(12, 24)
                  for a, b in product(range(min(12, SIZE + 1 - n)), repeat=2))
    labels = [tuple(range(row * SIZE, (row + 1) * SIZE)) for row in range(3)]
    wires = [tuple(wire_by_source_slot(row, period) for row, period in zip(labels, periods))
             for periods, _ in MENU]
    classes = [defaultdict(list), defaultdict(list)]
    clean_edges = {}
    for row, window in product((1, 2), menu):
        surviving = []
        for i, (_, shift) in enumerate(MENU):
            ties = coordinate_edges(wires[i], window, row, shift)
            same_axis = sorted((a, b, 1 << u) for (a, u), (b, v) in ties if u == v)
            if not has_direct(same_axis):
                surviving.append(i)
                clean_edges[row, window, i] = same_axis
        classes[row - 1][frozenset(surviving)].append(window)

    histogram = Counter()
    per_rival = [0] * len(MENU)
    qualifying = {}
    for (a, first), (b, second) in product(classes[0].items(), classes[1].items()):
        shared = sorted(a & b)
        amount = len(first) * len(second)
        histogram[len(shared)] += amount
        for i in shared:
            per_rival[i] += amount
        if len(shared) < 2:
            continue
        for geometry in product(first, second):
            assert geometry not in qualifying
            qualifying[geometry] = shared

    digest = hashlib.sha256()
    winner = None
    for pair, clean in sorted(qualifying.items()):
        aliases = symbolic_words(pair)
        a, b = pair
        guaranteed = [i for i in clean
                      if not has_direct(clean_edges[1, a, i] + clean_edges[2, b, i], aliases)]
        left, right = (set(range(start, start + width)) for start, _, width in pair)
        rank = (-len(guaranteed), -len(clean), len(left) + len(right), -len(left | right), *a, *b)
        record = {"windows": pair, "index_clean": clean, "symbolic_clean": guaranteed, "rank": rank}
        digest.update((json.dumps(record, separators=(",", ":"), sort_keys=True) + "\n").encode())
        if winner is None or rank < winner["rank"]:
            winner = record

    return {"per_window": len(menu), "geometry_pairs": len(menu) ** 2,
            "rival_checks": len(menu) ** 2 * len(MENU),
            "position_clean_histogram": sorted(histogram.items()),
            "position_clean_pairs_per_rival": per_rival, "qualifying_geometries": len(qualifying),
            "qualifying_sha256": digest.hexdigest(), "selected": winner}


def reproduce_plant(seed, pair, ciphertext):
    rng = random.Random(seed)
    cube = [(a, b, c) for a in range(5) for b in range(5) for c in range(5)]
    bank = rng.sample(cube, 27)
    independent = {(row, pos): bank[rng.randrange(27)] for row, pos in product(range(3), range(SIZE))}
    source = [tuple(independent[source_origin(row, pos, pair)] for pos in range(SIZE))
              for row in range(3)]
    raw = [forward_triples(row, period) for row, period in zip(source, PERIODS)]
    distinct = set().union(*map(set, raw))
    chart = sorted(distinct) + rng.sample(sorted(set(cube) - distinct), 83 - len(distinct))
    rng.shuffle(chart)
    assert len(chart) == len(set(chart)) == 83 and set(chart) <= set(cube)
    assert tuple(reencode(row, period, chart) for row, period in zip(source, PERIODS)) == ciphertext
    assert [list(map(chart.__getitem__, row)) for row in ciphertext] == raw
    for row, (a, b, width) in enumerate(pair, 1):
        assert source[0][a:a + width] == source[row][b:b + width]
    return source, chart


def replay_setting(ciphertext, chart, periods, pair, shift):
    wires = [wire_by_source_slot(row, period) for row, period in zip(ciphertext, periods)]
    decoded = []
    for wire in wires:
        values = {slot: chart[label][axis] for slot, (label, axis) in wire.items()}
        decoded.append(tuple(tuple(values[pos, axis] for axis in AXES) for pos in range(SIZE)))
    edges = [coordinate_edges(wires, window, row, shift) for row, window in enumerate(pair, 1)]
    mismatches = [sum(decoded[0][i] != decoded[row][j] for i, j in aligned(window, shift))
                  for row, window in enumerate(pair, 1)]
    neighbors = graph(edges)
    direct = sorted([a, b] for a in range(83) for b, axis in neighbors[a, 0]
                    if a < b and axis == 0 and all((b, u) in neighbors[a, u] for u in (1, 2)))
    return decoded, edges, {"known_chart_mismatches": mismatches, "all_direct_pairs": direct}


def replay_packet(packet, winner):
    pair = winner["windows"]
    seed = packet["seed"]
    ciphertext = tuple(map(tuple, packet["ciphertext"]))
    assert tuple(map(len, ciphertext)) == (SIZE,) * 3
    assert len(set().union(*map(set, ciphertext))) == packet["occupied_labels"]
    source, chart = reproduce_plant(seed, pair, ciphertext)
    decoded, edges, diagnostics = replay_setting(ciphertext, chart, PERIODS, pair, 0)
    assert source == decoded and packet["true"]["known_chart_matches_source"]
    assert diagnostics == {"known_chart_mismatches": [0, 0], "all_direct_pairs": []}
    assert all(packet["true"][k] == v for k, v in diagnostics.items())
    assert all(chart[a][u] == chart[b][v] for span in edges for (a, u), (b, v) in span)
    truth = not any(s["rejected"] for s in replay_stages(edges, packet["true"]["stages"]))

    eligible = []
    prepared = []
    reasons = Counter()
    assert len(packet["rivals"]) == len(MENU)
    for i, ((periods, shift), record) in enumerate(zip(MENU, packet["rivals"])):
        if i not in winner["index_clean"]:
            assert record == {"ineligible_reasons": ["position_direct"]}
            reasons["position_direct"] += 1
            continue
        _, edges, diagnostics = replay_setting(ciphertext, chart, periods, pair, shift)
        assert all(record[k] == v for k, v in diagnostics.items())
        excluded = [f"known_chart_window_{n}_fits"
                    for n, count in enumerate(diagnostics["known_chart_mismatches"], 1) if not count]
        if diagnostics["all_direct_pairs"]:
            excluded.append("label_direct")
        assert record["ineligible_reasons"] == excluded
        if not excluded:
            eligible.append(i)
        reasons.update(excluded)
        prepared.append((i, edges, record))
    selected = eligible[:2] if len(eligible) >= 2 else []
    assert eligible == packet["eligible"] and selected == packet["selected"]
    scored = []
    witnesses = []
    for i, edges, record in prepared:
        assert ("stages" in record) == (i in selected)
        if i in selected:
            first, union = replay_stages(edges, record["stages"])
            scored.append((first["rejected"], union["rejected"]))
            if union["rejected"] and not first["rejected"]:
                witnesses.append(certify_added(seed, i, edges, union["colliding_labels"]))
    return truth, len(eligible), reasons, scored, witnesses


def main():
    signal.alarm(300)
    started = perf_counter()
    receipt = json.loads((ROOT / "results/work/W103/registration.json").read_text())
    protocol = (ROOT / "notes/work/WORK_W103.md").read_text()
    protocol = protocol.split("### Follow-up 1 — Independent receiving-row starts\n", 1)[1]
    protocol = protocol.split("\n## Results", 1)[0].split("\n### Follow-up", 1)[0]
    assert receipt["protocol_sha256"] == hashlib.sha256(protocol.encode()).hexdigest()
    assert receipt["source_sha256"] == {
        p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in PINNED_SOURCES}
    assert receipt["menu"] == json.loads(json.dumps(MENU))
    assert receipt["seeds"] == [START, START + 63]
    census = verify_census()
    assert json.loads(json.dumps(census)) == receipt["geometry"]
    after_census = perf_counter()
    winner = census["selected"]
    counts = Counter()
    eligibility = Counter()
    reasons = Counter()
    witnesses = []
    for seed, packet in enumerate(receipt["packets"], START):
        assert seed == packet["seed"] < START + 64 and counts["retained"] < 12
        truth, eligible, excluded, scored, added = replay_packet(packet, winner)
        counts["drawn"] += 1
        counts["true_survived"] += truth
        counts["retained"] += bool(scored)
        counts["selected_rivals"] += len(scored)
        counts["training_rejections"] += sum(first for first, _ in scored)
        counts["union_rejections"] += sum(union for _, union in scored)
        counts["added_rejection_packets"] += bool(added)
        eligibility[eligible] += 1
        reasons.update(excluded)
        witnesses.extend(added)
    if winner:
        assert counts["retained"] == 12 or counts["drawn"] == 64
    else:
        assert not receipt["packets"]
    for key in ("drawn", "true_survived", "retained", "selected_rivals",
                "training_rejections", "union_rejections", "added_rejection_packets"):
        assert counts[key] == receipt["summary"][key]
    assert receipt["summary"]["eligible_count_histogram"] == list(
        map(list, sorted(eligibility.items())))
    assert reasons == receipt["summary"]["ineligible_reason_counts"]
    verdict = "UNCLEAR"
    if counts["retained"] == 12 and counts["true_survived"] == counts["drawn"]:
        added = counts["added_rejection_packets"]
        if added >= 6:
            verdict = "TOOL"
        elif added == 0:
            verdict = "NOTHING"
    assert verdict == receipt["summary"]["outcome_pending_replay"]
    print(json.dumps({"verdict": verdict, "counts": dict(counts),
                      "geometry_rival_checks": census["rival_checks"],
                      "packet_rival_checks": counts["drawn"] * len(MENU),
                      "stages_replayed": 2 * (counts["drawn"] + counts["selected_rivals"]),
                      "plant_positions_replayed": counts["drawn"] * 3 * SIZE,
                      "added_rejection_witnesses": witnesses,
                      "geometry_seconds": after_census - started,
                      "wall_seconds": perf_counter() - started},
                     separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
