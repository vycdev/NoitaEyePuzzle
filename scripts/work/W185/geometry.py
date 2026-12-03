"""Certify conditional tuple reuse and upper-bound available held-out arrows."""

from __future__ import annotations

import itertools
import json
import time
from collections import Counter, defaultdict
from dataclasses import dataclass

import replay
import screen


@dataclass
class ConstraintGraph:
    """Opening components contracted to satisfy a proposed set of reuse edges."""

    law: screen.OpeningNull
    lengths: tuple
    parent: dict
    neighbors: dict
    bans: dict
    contradiction: tuple | None

    @classmethod
    def from_equalities(cls, packet, law, equalities):
        roots = {node: node for node in law.options}

        def root(node):
            while roots[node] != node:
                node = roots[node]
            return node

        for left, right in equalities:
            roots[root(left)] = root(right)
        parent = {node: root(node) for node in roots}
        neighbors = {node: set() for node in set(parent.values())}
        bans = {node: set() for node in neighbors}
        for node in law.options:
            head = parent[node]
            for other in law.neighbors[node]:
                if head == parent[other]:
                    return cls(law, tuple(map(len, packet)), parent, neighbors, bans, (node, other))
                neighbors[head].add(parent[other])
            bans[head].update(packet[panel][24] for panel in law.boundaries[node])
        return cls(law, tuple(map(len, packet)), parent, neighbors, bans, None)

    def label(self, pinned=(), forbidden=()):
        """Either provide a checked coloring or identify an immediate obstruction."""
        if self.contradiction is not None:
            return "impossible", None
        restrictions = {node: labels.copy() for node, labels in self.bans.items()}
        for node, value in forbidden:
            restrictions[node].add(value)
        colors = {}
        for node, value in pinned:
            if value in restrictions[node] or colors.get(node, value) != value:
                return "impossible", None
            if any(colors.get(neighbor) == value for neighbor in self.neighbors[node]):
                return "impossible", None
            colors[node] = value
        order = sorted(restrictions, key=lambda node: (-len(self.neighbors[node]) - len(restrictions[node]), node))
        for node in order:
            if node in colors:
                continue
            blocked = restrictions[node] | {
                colors[other] for other in self.neighbors[node] if other in colors
            }
            candidate = next((value for value in self.law.alphabet if value not in blocked), None)
            if candidate is None:
                return "unknown", None
            colors[node] = candidate
        return "possible", colors

    def opening(self, colors):
        return [
            [colors[self.parent[self.law.nodes[panel, pos]]] for pos in range(24)]
            for panel in range(len(self.lengths))
        ]


def equality_request(law, edges, slot):
    start, width = slot
    return tuple(sorted({
        tuple(sorted((law.nodes[a, index], law.nodes[b, index])))
        for a, b in edges for index in range(start, start + width)
    }))


def legal_requests(law, slot):
    train = screen.fork_eligible(law.depths, screen.TRAIN_PAIRS, slot)
    test = screen.fork_eligible(law.depths, screen.TEST_PAIRS, slot)
    for training in train:
        for a, b in itertools.combinations(test, 2):
            if a[0] != b[0] and a[1] != b[1]:
                edges = (training, a, b)
                yield equality_request(law, edges, slot), edges


def endpoint_options(graph, packet, panel, positions, value):
    by_class = defaultdict(set)
    fixed = set()
    for pos in positions:
        if pos < 24:
            by_class[graph.parent[graph.law.nodes[panel, pos]]].add(pos)
        elif packet[panel][pos] == value:
            fixed.add(pos)
    result = {}
    for pick in (None, *by_class):
        matched = fixed | by_class.get(pick, set())
        if len(matched) >= 2:
            banned = tuple((node, value) for node in by_class if node != pick)
            pinned = () if pick is None else ((pick, value),)
            result[frozenset(matched)] = (pinned, banned)
    return result


def search_arrows(packet, law, graph, slot):
    positions = screen.coordinates(slot)
    witnesses = []
    potential = set()
    unresolved = set()
    options_tried = 0
    for a, b in screen.fork_eligible(law.depths, screen.TEST_PAIRS, slot):
        held_out = {(packet[a][index], packet[b][index]) for index in screen.CHECK}
        for x, y in sorted(held_out):
            left = endpoint_options(graph, packet, a, positions, x)
            right = endpoint_options(graph, packet, b, positions, y)
            for pattern in sorted(left.keys() & right.keys(), key=lambda s: tuple(sorted(s))):
                lp, lx = left[pattern]
                rp, rx = right[pattern]
                options_tried += 1
                status, colors = graph.label((*lp, *rp), (*lx, *rx))
                if status == "unknown":
                    unresolved.add((x, y))
                if status == "possible":
                    potential.add((x, y))
                    witnesses.append({"pair": (a, b), "arrow": (x, y), "training": sorted(pattern),
                                      "opening": graph.opening(colors)})
                    break
    return potential, unresolved - potential, witnesses, options_tried


def verify_witness(packet, opening, edges, slot, prediction=None):
    rows = [prefix + list(row[24:]) for prefix, row in zip(opening, packet)]
    replay.verify_margins(rows, packet, True)
    start, width = slot
    for a, b in edges:
        assert all(rows[a][index] == rows[b][index] for index in range(start, start + width))
    if prediction is not None:
        a, b = prediction["pair"]
        x, y = prediction["arrow"]
        sites = replay.locations(slot)
        left = [index for index in sites if rows[a][index] == x]
        right = [index for index in sites if rows[b][index] == y]
        assert left == right == prediction["training"] and len(left) >= 2
        assert any(rows[a][index] == x and rows[b][index] == y for index in range(27, 40))


def verify_impossible(packet, depths, edges, slot):
    """Use cell-level graph reachability rather than contraction of classes."""
    links = defaultdict(set)
    unequal = []

    def join(a, b):
        links[a].add(b)
        links[b].add(a)

    for panel, row in enumerate(packet):
        for i, j in itertools.combinations(range(24), 2):
            if row[i] == row[j]:
                join((panel, i), (panel, j))
            else:
                unequal.append(((panel, i), (panel, j)))
    for (a, b), depth in depths.items():
        for i in range(depth):
            join((a, i), (b, i))
        if depth < 24:
            unequal.append(((a, depth), (b, depth)))
    for a, b in edges:
        for i in range(slot[0], sum(slot)):
            join((a, i), (b, i))
    labels = {}
    for root in links:
        if root in labels:
            continue
        pending = [root]
        labels[root] = root
        while pending:
            node = pending.pop()
            for neighbor in links[node]:
                if neighbor not in labels:
                    labels[neighbor] = root
                    pending.append(neighbor)
    return next(
        (pair for pair in unequal if labels.get(pair[0], pair[0]) == labels.get(pair[1], pair[1])), None
    )


def main():
    started = time.monotonic()
    packet = replay.physical_bodies()
    law = screen.OpeningNull(packet)
    assert set(law.alphabet) == {value for row in packet for value in row[24:]}
    results, bulk = [], []
    for slot in screen.MENU:
        grouped = defaultdict(list)
        for equalities, edges in legal_requests(law, slot):
            grouped[equalities].append(edges)
        counts = Counter()
        requests = []
        slot_arrows, unresolved = set(), set()
        for equalities, equivalent in grouped.items():
            graph = ConstraintGraph.from_equalities(packet, law, equalities)
            status, colors = graph.label()
            counts[status] += len(equivalent)
            row = {"status": status, "raw_requests": len(equivalent),
                   "representative": equivalent[0], "equalities": equalities}
            if status == "impossible":
                obstructed = [verify_impossible(packet, law.depths, edges, slot) for edges in equivalent]
                assert all(obstructed)
                row["independent_conflict"] = obstructed[0]
            elif status == "possible":
                witness = graph.opening(colors)
                for edges in equivalent:
                    verify_witness(packet, witness, edges, slot)
                possible, unknown, arrow_witnesses, attempts = search_arrows(packet, law, graph, slot)
                for arrow in arrow_witnesses:
                    verify_witness(packet, arrow["opening"], equivalent[0], slot, arrow)
                slot_arrows.update(possible)
                unresolved.update(unknown)
                row.update({"potential_arrows": sorted(possible), "unresolved_arrows": sorted(unknown),
                            "arrow_witnesses": len(arrow_witnesses), "arrow_profile_assignments": attempts})
                bulk.append({"slot": slot, "edges": equivalent[0], "tuple_witness": witness,
                             "arrow_witnesses": arrow_witnesses})
            requests.append(row)
        upper = None if counts["unknown"] else len(slot_arrows | unresolved)
        results.append({"slot": slot, "request_counts": dict(counts), "requests": requests,
                        "possible_distinct_arrows": len(slot_arrows), "upper_bound": upper,
                        "unresolved_distinct_arrows": len(unresolved - slot_arrows)})
    bulk_path = screen.BULK / "geometry_witnesses.json"
    bulk_path.write_text(json.dumps(bulk, separators=(",", ":")) + "\n", encoding="utf-8")
    receipt = {"elapsed_seconds": round(time.monotonic() - started, 3), "slots": results,
               "witness_bytes": bulk_path.stat().st_size, "witness_sha256": screen.sha256(bulk_path)}
    screen.as_json(screen.RESULTS / "geometry.json", receipt)
    for row in results:
        print(row["slot"], row["request_counts"], row["possible_distinct_arrows"], row["upper_bound"])
    print("elapsed seconds", receipt["elapsed_seconds"], flush=True)


if __name__ == "__main__":
    main()
