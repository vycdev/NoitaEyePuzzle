"""Close bounded Hall searches on previously unresolved profile graphs."""

import json
import random
from collections import Counter
from itertools import permutations
from time import perf_counter

import chart_capacity as proof
import replay
import trial


SEED = 20261203290
CAP = 2_000_000
MAX_SIZE = 24


def popcount(value):
    return bin(value).count("1")


class VisitCap(Exception):
    pass


def hunt(allowed):
    count = len(allowed)
    visits = 0
    tries = []

    def find_size(domains, size):
        order = sorted(range(count), key=lambda index: (popcount(domains[index]), index))
        candidates = tuple(index for index in order if popcount(domains[index]) < size)

        def find(start, left, group, union):
            nonlocal visits
            if left == 0:
                return group, union
            for step in range(start, len(candidates) - left + 1):
                if visits >= CAP:
                    raise VisitCap
                visits += 1
                vertex = candidates[step]
                extended = union | domains[vertex]
                if popcount(extended) >= size:
                    continue
                result = find(step + 1, left - 1, group + (vertex,), extended)
                if result is not None:
                    return result
            return None

        tries.append([size, len(candidates)])
        return find(0, size, (), 0)

    try:
        for side, domains in (("rank", proof.transpose(allowed)), ("glyph", allowed)):
            for size in range(4, min(MAX_SIZE, count) + 1):
                found = find_size(domains, size)
                if found is not None:
                    vertices, union = found
                    return {"verdict": "impossible", "side": side, "vertices": sorted(vertices),
                            "eligible": list(proof.indices(union, count)), "deficit": len(vertices) - popcount(union),
                            "visited": visits, "eligible_groups": tries}
    except VisitCap:
        return {"verdict": "unknown", "cap": True, "visited": visits, "eligible_groups": tries}
    return {"verdict": "unknown", "cap": False, "visited": visits, "eligible_groups": tries}


def independently_verify(witness, graph):
    if witness["verdict"] == "unknown":
        return
    group = witness["vertices"]
    if witness["side"] == "rank":
        neighbours = [glyph for glyph, ranks in enumerate(graph) if any(ranks & (1 << rank) for rank in group)]
    else:
        neighbours = [rank for rank in range(len(graph)) if any(graph[glyph] & (1 << rank) for glyph in group)]
    assert neighbours == witness["eligible"]
    assert len(group) - len(neighbours) == witness["deficit"] > 0


def calibrate():
    rng = random.Random(SEED)
    sizes = Counter()
    orders = tuple(permutations(range(8)))
    for i in range(64):
        matrix = [[rng.randrange(4) != 0 for _ in range(8)] for _ in range(8)]
        if i % 2 == 0:
            for row, col in enumerate(rng.sample(range(8), 8)):
                matrix[row][col] = True
        else:
            columns = set(rng.sample(range(8), 4))
            rows = set(rng.sample(range(8), 3))
            for col in columns:
                for row in range(8):
                    matrix[row][col] = row in rows
        possible = any(all(matrix[row][rank] for row, rank in enumerate(choice)) for choice in orders)
        assert possible == (i % 2 == 0)
        graph = tuple(sum(1 << col for col, allowed in enumerate(row) if allowed) for row in matrix)
        witness = hunt(graph)
        assert possible == (witness["verdict"] != "impossible")
        independently_verify(witness, graph)
        if witness["verdict"] == "impossible":
            sizes[len(witness["vertices"])] += 1
    return {"exhaustive_tiny_cases": 64, "shortage_witness_sizes": dict(sorted(sizes.items()))}


def main():
    start_utc, start = trial.now(), perf_counter()
    controls = calibrate()
    panels = trial.load_panels()
    glyphs = tuple(panel[1] for panel in panels)
    order = sorted({glyph for body in glyphs for glyph in body})
    bodies = tuple(tuple(order.index(glyph) for glyph in body) for body in glyphs)
    physical = tuple(
        tuple(order.index(int(digits, 5)) for _, _, digits in replay.read_physical(rows, layout)[1:])
        for _, _, rows, layout, _ in panels
    )
    input_path = trial.RESULT / "body_frontier.json"
    parent = json.loads(input_path.read_text(encoding="utf-8"))
    all_findings, upper_sizes = [], []
    for setting, original in zip(trial.PRIMARY, parent["findings"]):
        assert setting.label == original["setting"]
        events = proof.occurrences(bodies, setting, proof.site_stamps)
        independent_events = proof.occurrences(physical, setting, proof.physical_stamps)
        lower = original["lower_compatible_size"]
        upper = lower
        for layer in original["layers"]:
            for subset, status, _ in layer["subsets"]:
                if status != "unknown":
                    continue
                scope = proof.indices(subset, len(bodies))
                graph, check = proof.check_allowances(proof.merged_stamps(events, scope),
                                                       proof.merged_stamps(independent_events, scope))
                witness = hunt(graph)
                independently_verify(witness, check)
                if witness["verdict"] == "unknown":
                    upper = max(upper, len(scope))
                all_findings.append({"setting": setting.label, "bodies": [trial.NAMES[index] for index in scope],
                                     **witness})
        upper_sizes.append({"setting": setting.label, "size_interval": [lower, upper]})
    assert len(all_findings) == 24
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 8 — Seek larger Hall obstructions on the unresolved body subsets\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n#### ", 1)[0]
    receipt = {"start_utc": start_utc, "end_utc": trial.now(), "seconds": round(perf_counter() - start, 6),
               "protocol_sha256": trial.digest(protocol.encode("utf-8")),
               "code": [trial.pin(trial.HERE / name) for name in
                        ("larger_hall.py", "chart_capacity.py", "body_frontier.py", "trial.py", "replay.py")],
               "inputs": [trial.pin(trial.SOURCE), trial.pin(trial.CSV), trial.pin(input_path)], "seed": SEED,
               "controls": controls, "findings": all_findings, "upper_sizes": upper_sizes}
    trial.dump(trial.RESULT / "larger_hall.json", receipt)
    print(json.dumps({"seconds": receipt["seconds"], "controls": controls, "cases": len(all_findings),
                      "verdicts": dict(Counter(case["verdict"] for case in all_findings)), "upper_sizes": upper_sizes}))


if __name__ == "__main__":
    main()
