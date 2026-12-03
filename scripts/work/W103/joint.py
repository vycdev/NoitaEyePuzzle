"""Audit both windows in isolation and construct literal quinary chart witnesses."""

import hashlib
import json
import random
import signal
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from pathlib import Path
from time import perf_counter

import registration
from registration_replay import (MENU, ROOT, SIZE, coordinate_edges, replay_setting, symbolic_words,
                                 wire_by_source_slot)
from scripts.work.W103.replay import connected_components, graph, reencode, shortest_path, stage


TITLE = "### Follow-up 3 — Test whether the two windows are jointly necessary\n"
SEED_START = 2026120343000
STAGES = ("first", "second", "union")


def graph_components(edges):
    return connected_components(graph(edges))


def signatures_for(labels, edges):
    components = graph_components(edges)
    class_ids = {}
    return [tuple(class_ids.setdefault(components[label, axis], len(class_ids))
                  for axis in range(3)) for label in labels]


def capacity_certificate(signatures, levels):
    for shared_axes in combinations(range(3), 2):
        labels_by_projection = defaultdict(list)
        for i, signature in enumerate(signatures):
            labels_by_projection[tuple(signature[axis] for axis in shared_axes)].append(i)
        for labels in labels_by_projection.values():
            if len(labels) > levels:
                return {"axes": shared_axes, "labels": labels[:levels + 1]}
    return None


def solve_chart(signatures, levels, seed, restarts=20, moves=1500):
    if len(set(signatures)) != len(signatures):
        return "collision", None, 0
    capacity = capacity_certificate(signatures, levels)
    if capacity:
        return "capacity", capacity, 0
    rng = random.Random(seed)
    class_count = max(max(s) for s in signatures) + 1
    steps = 0

    def assignments(colors):
        return [tuple(colors[v] for v in signature) for signature in signatures]

    for _ in range(restarts):
        colors = [rng.randrange(levels) for _ in range(class_count)]
        for attempt in range(moves + 1):
            triples = assignments(colors)
            collisions = defaultdict(list)
            for label, triple in enumerate(triples):
                collisions[triple].append(label)
            if len(collisions) == len(signatures):
                return "chart", triples, steps
            if attempt == moves:
                break
            pairs = [pair for labels in collisions.values() for pair in combinations(labels, 2)]
            a, b = rng.choice(pairs)
            candidates = sorted({v for x, y in zip(signatures[a], signatures[b]) if x != y
                                 for v in (x, y)})
            changes = [(v, digit) for v in candidates for digit in range(levels) if colors[v] != digit]
            if rng.random() < 0.1:
                variable, new_value = rng.choice(changes)
            else:
                best_cost = len(signatures)
                best = []
                for variable, digit in changes:
                    old_value = colors[variable]
                    colors[variable] = digit
                    cost = len(signatures) - len(set(assignments(colors)))
                    colors[variable] = old_value
                    if cost < best_cost:
                        best_cost = cost
                        best = []
                    if cost == best_cost:
                        best.append((variable, digit))
                variable, new_value = rng.choice(best)
            colors[variable] = new_value
            steps += 1
    return "UNKNOWN", None, steps


def complete_chart(labels, triples):
    digits = set(product(range(5), repeat=3))
    assert len(labels) == len(triples) == len(set(triples)) and set(triples) <= digits
    filler = iter(sorted(digits - set(triples)))
    used = dict(zip(labels, triples))
    return tuple(used[i] if i in used else next(filler) for i in range(83))


def literal_verify(rows, periods, chart, pair, shift, active):
    assert len(chart) == len(set(chart)) == 83
    assert all(len(triple) == 3 and all(0 <= d < 5 for d in triple) for triple in chart)
    plaintext = []
    for row, period in zip(rows, periods):
        decoded = []
        for start in range(0, SIZE, period):
            size = min(period, SIZE - start)
            raw = [digit for label in row[start:start + size] for digit in chart[label]]
            decoded.extend(zip(raw[:size], raw[size:2 * size], raw[2 * size:]))
        plaintext.append(decoded)
    for window in active:
        a, b, width = pair[window - 1]
        receiver = plaintext[window][b:b + width]
        assert plaintext[0][a:a + width] == receiver[shift:] + receiver[:shift]
    assert tuple(reencode(row, period, chart) for row, period in zip(plaintext, periods)) == rows
    return len(set().union(*map(set, plaintext)))


def minimize_witness(pair, edges):
    a, b = pair
    full_graph = graph(edges)
    paths = [shortest_path(full_graph, (a, axis), (b, axis)) for axis in range(3)]
    proof = {tuple(sorted((x, y))) for path in paths for x, y in zip(path, path[1:])}

    def connects(subset):
        origins = graph_components([subset])
        return all(origins[a, axis] == origins[b, axis] for axis in range(3))

    for edge in sorted(proof):
        smaller = proof - {edge}
        if connects(smaller):
            proof = smaller
    assert connects(proof) and all(not connects(proof - {edge}) for edge in proof)
    return sorted(proof)


def verify_witness(pair, proof, recorded_edges):
    """Check actual paths and irreducibility using reachability on only cited edges."""
    whole = set().union(*recorded_edges)
    assert set(proof) <= whole
    a, b = pair

    def linked(edges):
        adjacent = defaultdict(set)
        for p, q in edges:
            adjacent[p].add(q)
            adjacent[q].add(p)
        for axis in range(3):
            todo = [(a, axis)]
            seen = set(todo)
            while todo:
                for item in adjacent[todo.pop()] - seen:
                    seen.add(item)
                    todo.append(item)
            if (b, axis) not in seen:
                return False
        return True

    assert linked(proof)
    assert all(not linked(proof[:i] + proof[i + 1:]) for i in range(len(proof)))
    return [{"edge": edge, "windows": [i for i, ties in enumerate(recorded_edges, 1) if edge in ties]}
            for edge in proof]


def positional_collisions(rows, periods, pair, shift, encoded):
    identities = [encoded[i:i + SIZE] for i in range(0, 3 * SIZE, SIZE)]
    maps = [wire_by_source_slot(row, period) for row, period in zip(identities, periods)]
    edges = [coordinate_edges(maps, win, right, shift) for right, win in enumerate(pair, 1)]
    actual = {}
    for identity_row, row in zip(identities, rows):
        for identity, label in zip(identity_row, row):
            assert actual.setdefault(identity, label) == label
    collisions = stage(edges)["colliding_labels"]
    return sorted({tuple(sorted((actual[a], actual[b]))) for a, b in collisions
                   if actual[a] != actual[b]})


def validate_tiny():
    cases = {
        "feasible": [((0, 0), (1, 0)), ((1, 1), (2, 1))],
        "collision": [((0, axis), (1, axis)) for axis in range(3)],
        "capacity": [((0, axis), (label, axis)) for axis in (0, 1) for label in (1, 2)],
    }
    results = {}
    for i, (name, edges) in enumerate(cases.items()):
        signatures = signatures_for([0, 1, 2], [edges])
        state, _, _ = solve_chart(signatures, 2, SEED_START + i)
        legal = sum(all(chart[a][u] == chart[b][v] for (a, u), (b, v) in edges)
                    for chart in permutations(product(range(2), repeat=3), 3))
        assert state == ("chart" if name == "feasible" else name)
        assert (legal > 0) == (state == "chart")
        results[name] = legal
    return results


def analyze_pair(packet, i, pair, symbolic, chart, move_seed):
    periods, shift = MENU[i]
    rows = tuple(map(tuple, packet["ciphertext"]))
    labels = sorted(set().union(*map(set, rows)))
    # These edges use the primary inverse-index formula. Replay below uses transposition.
    slots = [registration.inverse_slots(row, period) for row, period in zip(rows, periods)]
    edges = [{tuple(sorted((divmod(a, 3), divmod(b, 3))))
              for a, b in registration.ties(slots, window, row, shift)}
             for row, window in enumerate(pair, 1)]
    _, independent, diagnostics = replay_setting(rows, chart, periods, pair, shift)
    assert edges == independent
    assert not diagnostics["all_direct_pairs"] and all(diagnostics["known_chart_mismatches"])

    chosen = packet["rivals"][i]["stages"]
    report = {}
    for j, (name, active) in enumerate(zip(STAGES, ((1,), (2,), (1, 2)))):
        stage_edges = [edges[n - 1] for n in active]
        closure = stage(stage_edges)
        if name != "second":
            assert closure == chosen["training" if name == "first" else "combined"]
        signatures = signatures_for(labels, stage_edges)
        result, solution, steps = solve_chart(signatures, 5, move_seed + j)
        assert (result == "collision") == closure["rejected"]
        extra = {}
        if result == "chart":
            witness = complete_chart(labels, solution)
            support = literal_verify(rows, periods, witness, pair, shift, active)
            extra = {"chart": witness, "inverse_source_support": support}
        if result == "capacity":
            indexes = solution["labels"]
            axes = solution["axes"]
            assert len(indexes) == 6 and len(set(indexes)) == 6
            assert all(len({signatures[i][axis] for i in indexes}) == 1 for axis in axes)
            assert len({signatures[i][next(axis for axis in range(3) if axis not in axes)]
                        for i in indexes}) == 6
            extra = {"certificate": {"labels": [labels[k] for k in indexes], "axes": axes}}
        report[name] = {"closure": closure, "status": result, "moves": steps, **extra}

    witnesses = []
    provenance = {}
    if report["union"]["status"] == "collision" and report["first"]["status"] != "collision":
        colliding = report["union"]["closure"]["colliding_labels"][0]
        reduced = minimize_witness(colliding, edges)
        witnesses = verify_witness(colliding, reduced, independent)
        assert any(edge["windows"] == [2] for edge in witnesses)
        provenance = {"position_collisions": positional_collisions(rows, periods, pair, shift,
                                                                   list(range(3 * SIZE))),
                      "symbolic_collisions": positional_collisions(rows, periods, pair, shift, symbolic)}
    return {"seed": packet["seed"], "menu_index": i, "stages": report, "minimal_witness": witnesses,
            "provenance": provenance}


def summarize(results):
    status_counts = {stage: Counter(r["stages"][stage]["status"] for r in results) for stage in STAGES}
    stronger = [r for r in results if r["stages"]["first"]["status"] == "chart"
                and r["stages"]["second"]["status"] == "chart"
                and r["stages"]["union"]["status"] == "collision"]
    gained = [r for r in results if r["minimal_witness"]]
    return {"rivals": len(results), "statuses": status_counts, "both_chart_union_collision": len(stronger),
            "stronger_packets": len({r["seed"] for r in stronger}),
            "added_rejections": len(gained),
            "second_alone_collisions": sum(r["stages"]["second"]["status"] == "collision" for r in gained),
            "raw_position_collisions": sum(bool(r["provenance"]["position_collisions"]) for r in gained),
            "symbolic_collisions": sum(bool(r["provenance"]["symbolic_collisions"]) for r in gained),
            "charts_verified": sum(count["chart"] for count in status_counts.values()),
            "chart_search_moves": sum(s["moves"] for r in results for s in r["stages"].values())}


def main():
    signal.alarm(300)
    started = perf_counter()
    note = (ROOT / "notes/work/WORK_W103.md").read_text()
    protocol = note.split(TITLE, 1)[1].split("\n## Results", 1)[0].split("\n### Follow-up", 1)[0].rstrip()
    path = ROOT / "results/work/W103/subwindows.json"
    original = path.read_bytes()
    receipt = json.loads(original)
    frozen = receipt["layout"]["selected"]
    tracks = frozen["tracts"]
    tiny = validate_tiny()
    symbolic = symbolic_words(tracks)
    records = []
    for packet in receipt["packets"]:
        _, chart, generated = registration.make_plant(packet["seed"], tracks)
        assert json.loads(json.dumps(generated)) == packet["ciphertext"]
        for i in packet["selected"]:
            records.append(analyze_pair(packet, i, dict(frozen["menu"])[i],
                                        symbolic, chart, SEED_START + 3 * len(records)))
    result = {"protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "input_sha256": hashlib.sha256(original).hexdigest(),
              "tiny_legal_charts": tiny, "summary": summarize(records), "rivals": records,
              "wall_seconds": perf_counter() - started}
    print(json.dumps(result, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
