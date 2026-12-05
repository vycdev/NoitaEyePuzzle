"""Independent W408 replay of the small-support census, atlas and two failures."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
from itertools import combinations
import json
import time

from core import ROOT, RESULTS, replay_word
from corpus import NAMES, triangles
from run import write

Q = 83
NODE_CAP = 1_000_000


def shifted_orders(move):
    n = len(move)

    def generate(order, unused):
        i = len(order)
        if i == n:
            yield order
            return
        for j in sorted(unused - {i, move[i]}):
            yield from generate(order + (j,), unused - {j})

    return generate((), set(range(n)))


def eliminate(row, basis, q):
    for i, vector in sorted(basis.items()):
        if row[i]:
            factor = row[i]
            row = [(x - factor * y) % q for x, y in zip(row, vector)]
    return row


def independent_short_census():
    started = time.monotonic()
    ancestry = json.loads((RESULTS / "sharpness.json").read_text())
    recount = []
    partitions = [(2,), (3,), (2, 2), (4,), (2, 3), (5,), (2, 4), (3, 3), (6,), (7,)]
    expected = {tuple(row["partition"]): row for row in ancestry["census"]}
    for partition in partitions:
        move = {}
        size = 0
        for extent in partition:
            orbit = list(range(size, size + extent))
            move.update(zip(orbit, orbit[1:] + orbit[:1]))
            size += extent
        units = [[int(j == i) for j in range(1, size)] for i in range(size)]
        normal = units[1]
        diffs = [[(u - v) % Q for u, v in zip(x, y)] for x, y in combinations(units, 2)]
        systems = consistent = feasible = deficient = 0
        for shift in shifted_orders(move):
            for a in range(1, Q - 1):
                basis = {}
                for i in range(size):
                    row = [(x + a * y - (1 + a) * z) % Q
                           for x, y, z in zip(units[i], units[move[i]], units[shift[i]])]
                    reduced = eliminate(row, basis, Q)
                    pivot = next((j for j, v in enumerate(reduced) if v), None)
                    if pivot is not None:
                        scale = pow(reduced[pivot], -1, Q)
                        basis[pivot] = [v * scale % Q for v in reduced]
                systems += 1
                if any(eliminate(normal, basis, Q)):
                    consistent += 1
                    deficient += len(basis) < size - 2
                    feasible += all(any(eliminate(diff, basis, Q)) for diff in diffs)
        receipt = {"partition": partition, "systems": systems, "consistent": consistent,
                   "rank_deficient_consistent": deficient, "feasible": feasible}
        assert all(expected[partition][k] == v for k, v in receipt.items() if k != "partition")
        recount.append(receipt)
    for witness in ancestry["witnesses"]:
        arcs = dict(witness["arcs"])
        a = witness["slope"]
        f = tuple(a * arcs.get(x, x) % Q for x in range(Q))
        assert sorted(f) == list(range(Q))
        assert sorted((x + y) % Q for x, y in enumerate(f)) == list(range(Q))
        assert len(arcs) + cycle_count(arcs) == witness["rank"]
        assert max(max(Counter((y - k * x) % Q for x, y in enumerate(f)).values())
                   for k in range(1, Q)) == witness["best_affine"]
        assert replay_word(Q, witness["finite_word"]) == f
    return {"recount": recount, "witnesses_read_and_replayed": len(ancestry["witnesses"]),
            "seconds": time.monotonic() - started}


def cycle_count(edges):
    count = 0
    left = set(edges)
    while left:
        origin = x = min(left)
        while x in left:
            left.remove(x)
            x = edges[x]
        assert x == origin
        count += 1
    return count


def provenance():
    started = time.monotonic()
    json_path = ROOT / "data/derived/messages.json"
    csv_path = ROOT / "data/derived/trigrams.csv"
    atlas_path = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
    inputs = {path: path.read_bytes() for path in (json_path, csv_path, atlas_path)}
    corpus = json.loads(inputs[json_path])["messages"]
    csv_rows = defaultdict(list)
    for row in csv.DictReader(inputs[csv_path].decode("utf-8").splitlines()):
        csv_rows[row["message"]].append(row)
    assert list(corpus) == NAMES == list(csv_rows)
    names = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]
    bodies = {}
    for short, name in zip(names, NAMES):
        rebuilt = triangles(corpus[name]["rows"])
        assert rebuilt == corpus[name]["trigrams"]
        assert [x["value"] for x in rebuilt] == corpus[name]["values"]
        assert len(csv_rows[name]) == len(rebuilt)
        for a, b in zip(rebuilt, csv_rows[name]):
            assert all(str(a[key]) == b[key] for key in ("index", "row_pair", "type", "value"))
            assert int(b["digits_base5"], 5) == a["value"]
        bodies[short] = tuple(x["value"] for x in rebuilt[1:])
    assert all(v[0] == 66 for v in bodies.values())
    summary = []
    for row in json.loads(inputs[atlas_path])["rows"]:
        pieces = [bodies[name][start:end] for name, (start, end) in zip(row["bodies"], row["coordinates"])]
        assert len(pieces[0]) == len(pieces[1]) == row["length"]
        placed = list(zip(*pieces))
        edges = sorted(set(placed))
        assert len({x for x, _ in edges}) == len({y for _, y in edges}) == len(edges)
        assert edges == list(map(tuple, row["forward_map"]))
        summary.append({"id": row["id"], "distinct": len(edges), "aligned_positions": len(placed)})
    return {"input_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(raw).hexdigest()
                             for path, raw in inputs.items()},
            "rows": summary, "framed_symbols": sum(map(len, bodies.values())),
            "seconds": time.monotonic() - started}


def enumerate_shifted(q, support, initial, a, node_cap=NODE_CAP):
    """Direct unassigned-input recursion with full cycle counts only at leaves."""
    inv = pow(a + 1, -1, q)
    nodes = 0
    counts = Counter()
    h = dict(initial)
    initial_sums = {(x + a * y) * inv % q for x, y in initial.items()}

    def visit(unknown, images, sums):
        nonlocal nodes
        if nodes == node_cap:
            raise OverflowError("independent node cap")
        nodes += 1
        if not unknown:
            counts[cycle_count(h)] += 1
            return
        lists = [(x, [(y, (x + a * y) * inv % q) for y in sorted(images - {x})
                      if (x + a * y) * inv % q in sums]) for x in sorted(unknown)]
        x, options = min(lists, key=lambda row: len(row[1]))
        for y, z in options:
            h[x] = y
            visit(unknown - {x}, images - {y}, sums - {z})
            del h[x]

    try:
        visit(support - initial.keys(), support - set(initial.values()), support - initial_sums)
    except OverflowError:
        return dict(counts), nodes, True
    return dict(counts), nodes, False


def exhaust_branches(observed, rank_cap, support_cap=None):
    checked = []
    for a in range(1, Q - 1):
        inverses = pow(a, -1, Q), pow(a + 1, -1, Q)
        for b in range(Q):
            h = {x: (y - b) * inverses[0] % Q for x, y in observed}
            moved = {x: y for x, y in h.items() if x != y}
            required = set(moved) | set(moved.values()) | {(x + a * y) * inverses[1] % Q for x, y in moved.items()}
            if len(required) >= rank_cap:
                continue
            optional = sorted(set(range(Q)) - required - {x for x, y in h.items() if x == y})
            for n in range(rank_cap - len(required)):
                for extra in combinations(optional, n):
                    if support_cap is not None and len(checked) == support_cap:
                        return checked, "UNKNOWN"
                    s = required | set(extra)
                    histogram, nodes, capped = enumerate_shifted(Q, s, moved, a)
                    assert not any(len(s) + c <= rank_cap for c in histogram)
                    checked.append({"affine": [a, b], "support_size": len(s), "extra": extra,
                                    "nodes": nodes, "complete_cycle_counts": histogram,
                                    "capped": capped})
    return checked, "UNKNOWN" if any(r["capped"] for r in checked) else "UNSAT"


def independent_boundary():
    started = time.monotonic()
    previous = json.loads((RESULTS / "complete_boundary.json").read_text())
    original = json.loads((RESULTS / "exposure.json").read_text())
    results = []
    for label, sequence in original["witnesses"].items():
        first = min((r for r in previous["targets"] if r["order"] == label and r["status"] == "UNSAT"),
                    key=lambda r: r["exposure"])
        observed = sequence["arrows"][:first["exposure"]]
        checked, status = exhaust_branches(observed, 40)
        results.append({"order": label, "exposure": first["exposure"], "charts": Q * (Q - 2),
                        "branches": checked, "status": status})
    return {"runs": results, "seconds": time.monotonic() - started}


def closed_cycles(pairs):
    seen = set()
    count = 0
    for start in sorted(pairs):
        x = start
        trail = set()
        while x in pairs and x not in seen and x not in trail:
            trail.add(x)
            x = pairs[x]
        count += x in trail
        seen.update(trail)
    return count


def static_short_search(observed, rank_cap):
    support_cap, node_cap = 150_000, 2_000_000
    supports = nodes = charts = 0
    costs = Counter()

    def receipt(status):
        return {"status": status, "charts": charts, "support_sets": supports,
                "nodes": nodes, "complete_rank_histogram": costs}

    for a in range(1, Q - 1):
        ia, isum = pow(a, -1, Q), pow(a + 1, -1, Q)
        for b in range(Q):
            h = {x: (y - b) * ia % Q for x, y in observed}
            moved = {x: z for x, z in h.items() if x != z}
            forced = set(moved) | set(moved.values()) | {(x + a * z) * isum % Q for x, z in moved.items()}
            size = len(forced)
            cycles = closed_cycles(moved)
            if size + cycles + (size > len(moved)) > rank_cap:
                continue
            charts += 1
            free = sorted(set(range(Q)) - forced - {x for x in h if x == h[x]})
            for k in range(min(len(free), rank_cap - size) + 1):
                extent = size + k
                if extent + cycles + (extent > len(moved)) > rank_cap:
                    break
                for extra in combinations(free, k):
                    if supports == support_cap or nodes == node_cap:
                        return receipt("UNKNOWN")
                    counts, visits, capped = enumerate_shifted(Q, forced | set(extra), moved, a, node_cap - nodes)
                    supports += 1
                    nodes += visits
                    for count, frequency in counts.items():
                        costs[extent + count] += frequency
                    assert not any(extent + c <= rank_cap for c in counts)
                    if capped:
                        return receipt("UNKNOWN")
    return receipt("UNSAT")


def replay_short_frontier():
    start = time.monotonic()
    grow = json.loads((RESULTS / "grow_cover.json").read_text())
    exposure = json.loads((RESULTS / "exposure.json").read_text())
    out = []
    for row in grow["frontier"]:
        name, length = row["order"], row["length"]
        pairs = exposure["witnesses"][name]["arrows"]
        for check in row["checks"]:
            if check["status"] == "UNSAT":
                d = check["exposure"]
                result = static_short_search(pairs[:d], 2 * length)
                out.append({"order": name, "length": length, "exposure": d, **result})
    write("frontier_replay.json", {"rows": out, "seconds": time.monotonic() - start})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--short-frontier", action="store_true", help="Audit only synthetic growth exclusions")
    if parser.parse_args().short_frontier:
        replay_short_frontier()
        return
    write("independent_replay.json", {"census": independent_short_census(), "provenance": provenance(),
                                    "joint_boundary": independent_boundary()})


if __name__ == "__main__":
    main()
