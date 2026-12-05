"""Find a shared strict order or produce original-comparison cycle proofs."""

import argparse
import csv
import json
import random
import resource
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from time import process_time

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W381"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)


@dataclass(frozen=True)
class Comparison:
    segment: int
    parity: int
    left: int
    right: int


def load_rows():
    sys.path.insert(0, str(ROOT / "scripts"))
    from corpus import NAMES as CORPUS_NAMES, load, triangles

    assert tuple(CORPUS_NAMES) == NAMES
    records = load()
    csv_rows = defaultdict(list)
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        for cell in csv.DictReader(handle):
            name = cell["message"]
            csv_rows[name].append((int(cell["index"]), int(cell["row_pair"]), int(cell["value"])))
    assert set(csv_rows) == set(records) == set(NAMES)
    panels = []
    for name in NAMES:
        record = records[name]
        physical = triangles(record["rows"])
        assert record["trigrams"] == physical
        assert record["values"] == [cell["value"] for cell in physical]
        assert csv_rows[name] == [(cell["index"], cell["row_pair"], cell["value"]) for cell in physical]
        assert physical[1]["value"] == 66
        rows = [[] for _ in range(len(record["rows"]) // 2)]
        for cell in physical[1:]:
            rows[cell["row_pair"]].append(cell["value"])
        panels.append(tuple(tuple(row) for row in rows if row))
    bodies = tuple(flatten(rows) for rows in panels)
    assert tuple(map(len, bodies)) == LENGTHS
    assert len(set(flatten(bodies))) == 83
    assert all(map(no_doubles, bodies))
    return tuple(panels)


def flatten(parts):
    return tuple(glyph for part in parts for glyph in part)


def no_doubles(word):
    return all(a != b for a, b in zip(word, word[1:]))


def frame(panels, restart):
    return flatten(panels) if restart else tuple(flatten(rows) for rows in panels)


def compile_edges(segments):
    return tuple(Comparison(segment, i % 2, left, right)
                 for segment, word in enumerate(segments)
                 for i, (left, right) in enumerate(zip(word, word[1:])))


def orient(edge, mask):
    up = ((mask >> edge.segment) & 1) ^ edge.parity
    return (edge.left, edge.right) if up else (edge.right, edge.left)


def graph_decision(edges, labels, mask):
    adjacency = {glyph: {} for glyph in labels}
    indegree = dict.fromkeys(labels, 0)
    for index, edge in enumerate(edges):
        source, dest = orient(edge, mask)
        if source == dest:
            return None, [index]
        reverse = adjacency[dest].get(source)
        if reverse is not None:
            return None, [reverse, index]
        if dest not in adjacency[source]:
            adjacency[source][dest] = index
            indegree[dest] += 1

    order = [glyph for glyph in labels if indegree[glyph] == 0]
    for source in order:
        for dest in adjacency[source]:
            indegree[dest] -= 1
            if indegree[dest] == 0:
                order.append(dest)
    if len(order) == len(labels):
        return order, None

    state = dict.fromkeys(labels, 0)
    path_nodes = []
    path_edges = []

    def find_cycle(source):
        state[source] = 1
        path_nodes.append(source)
        for dest, edge_id in adjacency[source].items():
            if state[dest] == 1:
                return path_edges[path_nodes.index(dest):] + [edge_id]
            if state[dest] == 0:
                path_edges.append(edge_id)
                cycle = find_cycle(dest)
                if cycle is not None:
                    return cycle
                path_edges.pop()
        path_nodes.pop()
        state[source] = 2
        return None

    for glyph in labels:
        if state[glyph] == 0:
            cycle = find_cycle(glyph)
            if cycle is not None:
                return None, cycle
    raise AssertionError("Kahn and DFS disagree")


def assign_or_prove(clauses):
    """Return a satisfying mask, or a full split tree with clause-index leaves."""

    def visit(known, values):
        best = None
        for index, (support, prohibited) in enumerate(clauses):
            if (values ^ prohibited) & known & support:
                continue
            free = support & ~known
            if free == 0:
                return None, index
            if best is None or bin(free).count("1") < bin(best).count("1"):
                best = free
        if best is None:
            return values, None
        bit = best & -best
        mask, low = visit(known | bit, values)
        if mask is not None:
            return mask, None
        mask, high = visit(known | bit, values | bit)
        if mask is not None:
            return mask, None
        return None, [bit.bit_length() - 1, low, high]

    return visit(0, 0)


def lazy(edges, labels):
    learned = []
    clauses = []
    while True:
        mask, proof = assign_or_prove(clauses)
        if mask is None:
            return {"status": "excluded", "cycles": learned, "proof": proof}
        order, cycle = graph_decision(edges, labels, mask)
        if order is not None:
            return {"status": "feasible", "cycles": learned, "mask": mask, "order": order}
        variables = {edges[edge_id].segment for edge_id in cycle}
        support = sum(1 << variable for variable in variables)
        banned = mask & support
        assert (support, banned) not in clauses
        clauses.append((support, banned))
        learned.append({"edges": cycle, "support": support, "prohibited": banned})


def uninterrupted(segments, labels, certificates=False):
    edges = compile_edges(segments)
    decisions = []
    count = 0
    for mask in range(1 << len(segments)):
        order, cycle = graph_decision(edges, labels, mask)
        count += order is not None
        if certificates:
            decisions.append({"order": order} if cycle is None else {"cycle": cycle})
    return {"feasible": count, "decisions": decisions} if certificates else count


def fixed(segments):
    rows = []
    for word in segments:
        slopes = [(b > a) - (b < a) for a, b in zip(word, word[1:])]
        rows.append({
            "ascents": slopes.count(1), "descents": slopes.count(-1), "ties": slopes.count(0),
            "triples": max(0, len(slopes) - 1),
            "failed_triples": sum(a * b != -1 for a, b in zip(slopes, slopes[1:])),
            "first_failed_triple": next((i for i, (a, b) in enumerate(zip(slopes, slopes[1:]))
                                         if a * b != -1), None),
            "best_edge_errors": min(sum(slope != start * (-1) ** i for i, slope in enumerate(slopes))
                                    for start in [-1, 1]),
        })
    return rows


def plant(panels, labels, restart, number):
    rng = random.Random(f"W381|{'row' if restart else 'continuous'}-plant|{number}")
    order = list(labels)
    rng.shuffle(order)
    pools = (order[:41], order[41:])
    anchors = (pools[0][0], pools[1][0])
    output = []
    for panel_index, panel in enumerate(panels):
        panel_start = rng.getrandbits(1)
        starts = []
        offset = 0
        for row in panel:
            starts.append(rng.getrandbits(1) if restart else panel_start ^ (offset % 2))
            offset += len(row)
        pins = {}
        if restart and panel_index == 0:
            first, second = [i for i, row in enumerate(panel) if len(row) >= 3][:2]
            body_offsets = [sum(map(len, panel[:row])) for row in (first, second)]
            second_edge = 1 ^ (body_offsets[0] % 2) ^ (body_offsets[1] % 2)
            starts[first] = 1
            starts[second] = 1 ^ second_edge
            pins = {first: 0, second: second_edge}
        for _ in range(100_000):
            rows = []
            for i, row in enumerate(panel):
                word = [rng.choice(pools[(1 ^ starts[i]) ^ (j % 2)]) for j in range(len(row))]
                if i in pins:
                    word[pins[i]:pins[i] + 2] = anchors
                rows.append(tuple(word))
            if no_doubles(flatten(rows)):
                output.append(tuple(rows))
                break
        else:
            raise RuntimeError("plant redraw cap")
    return tuple(output), order


def shuffle(bodies, number):
    rng = random.Random(f"W381|body-null|{number}")
    output, attempts = [], []
    for body in bodies:
        for attempt in range(1, 100_001):
            proposed = list(body)
            rng.shuffle(proposed)
            if no_doubles(proposed):
                assert Counter(proposed) == Counter(body)
                output.append(tuple(proposed))
                attempts.append(attempt)
                break
        else:
            raise RuntimeError("null redraw cap")
    return tuple(output), attempts


def tiny():
    labels = tuple(range(5))
    output = []
    for length in range(1, 7):
        counts = {"length": length, "continuous_cases": 0, "continuous_sat": 0,
                  "restart_cases": 0, "restart_sat": 0, "restart_rescues": 0}
        for word in product(labels, repeat=length):
            legal = graph_decision(compile_edges((word,)), labels, 1)[0] is not None
            counts["continuous_cases"] += 1
            counts["continuous_sat"] += legal
            for split in range(1, length):
                edges = compile_edges((word[:split], word[split:]))
                result = lazy(edges, labels)
                passes = result["status"] == "feasible"
                counts["restart_cases"] += 1
                counts["restart_sat"] += passes
                counts["restart_rescues"] += passes and not legal
                yield (word, split), result
        output.append(counts)
    yield None, output


def save(name, value):
    path = OUT / name
    path.write_text(json.dumps(value, separators=(",", ":")) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("sorted", "search", "tiny"))
    parser.add_argument("--cpu-cap", type=int, required=True)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (args.cpu_cap, args.cpu_cap))
    started = process_time()
    if args.stage == "tiny":
        for _, output in tiny():
            pass
        save("tiny.json", {"rows": output, "cpu_seconds": process_time() - started})
        print(output)
        return

    panels = load_rows()
    bodies = frame(panels, False)
    native = frame(panels, True)
    labels = sorted(set(flatten(bodies)))
    if args.stage == "sorted":
        output = {"row_lengths": [list(map(len, panel)) for panel in panels],
                  "body": fixed(bodies), "row": fixed(native), "cpu_seconds": process_time() - started}
        save("sorted.json", output)
        print(output["row_lengths"], output["body"])
        return

    plants = []
    for restart, number in product((False, True), range(8)):
        planted, order = plant(panels, labels, restart, number)
        uninterrupted_result = uninterrupted(frame(planted, False), labels, certificates=True)
        row_result = lazy(compile_edges(frame(planted, True)), labels)
        assert bool(uninterrupted_result["feasible"]) == (not restart)
        assert row_result["status"] == "feasible"
        plants.append({"restart": restart, "number": number, "planted_order": order,
                       "uninterrupted": uninterrupted_result, "row": row_result})
    odd_word = (0, 1, 3, 4, 1, 2, 3, 4, 2, 0)
    odd = uninterrupted((odd_word,), tuple(range(5)), certificates=True)
    assert not odd["feasible"] and all(len(row["cycle"]) >= 3 for row in odd["decisions"])
    eye = {
        "uninterrupted": uninterrupted(bodies, labels, certificates=True),
        "row": lazy(compile_edges(native), labels),
    }
    nulls = []
    for number in range(199):
        shuffled, attempts = shuffle(bodies, number)
        nulls.append({"number": number, "attempts": attempts, "feasible": uninterrupted(shuffled, labels)})
    save("certificates.json", {"eye": eye, "odd": odd, "plants": plants})
    save("nulls.json", {"draws": nulls, "cpu_seconds": process_time() - started})
    print({"eye_body_feasible": eye["uninterrupted"]["feasible"],
           "eye_row_status": eye["row"]["status"], "eye_row_clauses": len(eye["row"]["cycles"]),
           "null_feasible_counts": Counter(row["feasible"] for row in nulls),
           "cpu_seconds": process_time() - started})


if __name__ == "__main__":
    main()
