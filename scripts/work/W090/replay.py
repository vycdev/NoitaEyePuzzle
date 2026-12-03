"""Independent W090 replay using explicit graphs and the physical eye rows."""

import argparse
import json
import random
import sys
import time
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from quartet_screen import (NAMES, NULL_REPLICATES, NULL_SEED, ROOT, RESULT, TreeBank,
                            digest, protocol_digest, save, utc)


sys.path.insert(0, str(ROOT / "scripts"))
from rl1824_layout import triangulate, unpack_grid


RHO = -1
TAXA = frozenset(range(6))
QUADS = tuple(combinations(sorted(TAXA), 4))
MESSAGES = ROOT / "data/derived/messages.json"


def edges(graph):
    return [(u, v) for u, adjacent in sorted(graph.items()) for v in sorted(adjacent) if u < v]


def link(graph, a, b):
    graph[a].add(b)
    graph[b].add(a)


def unlink(graph, a, b):
    graph[a].remove(b)
    graph[b].remove(a)


def graft_graph(graph, u, v, detached, joint):
    unlink(graph, u, v)
    graph[joint] = set()
    for endpoint in (u, v, detached):
        link(graph, joint, endpoint)


def clone(graph):
    return {node: adjacent.copy() for node, adjacent in graph.items()}


def catalogue():
    current = [{RHO: {0}, 0: {RHO}}]
    for leaf in range(1, 6):
        next_round = []
        for graph in current:
            for u, v in edges(graph):
                candidate = clone(graph)
                candidate[leaf] = set()
                graft_graph(candidate, u, v, leaf, leaf + 5)
                next_round.append(candidate)
        current = next_round
    result = {rooted_name(graph): graph for graph in current}
    assert len(result) == len(current) == 945
    return result


def rooted_name(graph):
    def label(node, parent):
        if node in TAXA:
            return node, str(node)
        left, right = sorted(label(child, node) for child in graph[node] if child != parent)
        return left[0], f"({left[1]},{right[1]})"

    return label(next(iter(graph[RHO])), RHO)[1]


def direction(graph, start, parent):
    stack = [(start, parent)]
    while stack:
        current, previous = stack.pop()
        yield current, previous
        stack.extend((child, current) for child in graph[current] if child != previous)


def code(sets):
    return "|".join("".join(map(str, pair)) for pair in sorted(map(sorted, sets)))


def graph_quartets(graph):
    def measure(x):
        distances = {x: 0}
        for child, parent in direction(graph, x, None):
            if parent is not None:
                distances[child] = 1 + distances[parent]
        return distances

    distances = {x: measure(x) for x in TAXA}
    splits = []
    for x, y, z, w in QUADS:
        ranked = sorted((distances[a][b] + distances[c][d], a, b, c, d)
                        for a, b, c, d in ((x, y, z, w), (x, z, y, w), (x, w, y, z)))
        (d, a, b, c, end), (e, *_), (f, *_) = ranked
        assert d < e == f
        splits.append(code(((a, b), (c, end))))
    return tuple(splits)


def moved_graphs(graph, name):
    result = defaultdict(set)
    for detached, joint in direction(graph, RHO, None):
        if joint is None or joint == RHO:
            continue
        cut = tuple(sorted(node for node, _ in direction(graph, detached, joint) if node in TAXA))
        reduced = clone(graph)
        unlink(reduced, detached, joint)
        a, b = tuple(reduced[joint])
        unlink(reduced, joint, a)
        unlink(reduced, joint, b)
        del reduced[joint]
        link(reduced, a, b)
        main_edges = [(min(node, parent), max(node, parent))
                      for node, parent in direction(reduced, RHO, None) if parent is not None]
        for a, b in main_edges:
            target, other = (a, b) if RHO not in dict(direction(reduced, a, b)) else (b, a)
            gain = tuple(sorted(node for node, _ in direction(reduced, target, other) if node in TAXA))
            candidate = clone(reduced)
            graft_graph(candidate, a, b, detached, joint)
            key = rooted_name(candidate)
            if key != name:
                result[key].add((cut, gain))
    return result


class Reference:
    def __init__(self):
        graphs = catalogue()
        self.names = graphs.keys()
        self.signatures = {name: graph_quartets(tree) for name, tree in graphs.items()}
        self.moves = {name: moved_graphs(tree, name) for name, tree in graphs.items()}
        self.support = defaultdict(set)
        for name, signature in self.signatures.items():
            for split in signature:
                self.support[split].add(name)

    def compare_tree_bank(self, bank):
        assert set(self.names) == set(bank.names)
        certificates = 0
        for i, name in enumerate(bank.names):
            assert self.signatures[name] == bank.signatures[i]
            assert {bank.names[j] for j in bank.moves[i]} == set(self.moves[name])
            for j, move in bank.moves[i].items():
                assert name in self.moves[bank.names[j]]
                assert move in self.moves[name][bank.names[j]]
                certificates += 1
        return certificates

    def candidates(self, splits):
        candidates = set(self.names)
        for split in splits:
            candidates.intersection_update(self.support[split])
        return candidates

    def verify_decision(self, sites, result):
        candidates = [self.candidates(side) for side in sites]
        split_counts = list(map(len, sites))
        shared = len(candidates[0] & candidates[1])
        adequate = all(n >= 4 for n in split_counts)
        exists = adequate and not shared and any(self.moves[a].keys() & candidates[1]
                                                 for a in candidates[0])
        assert result["splits"] == split_counts
        assert result["supporting_trees"] == list(map(len, candidates))
        assert result["combined_trees"] == shared
        assert result["adequate"] == adequate
        assert result["score"] == (min(split_counts) if exists else 0)
        assert bool(result["witness"]) == exists
        if exists:
            item = result["witness"]
            a, b = item["left"], item["right"]
            assert a in candidates[0] and b in candidates[1]
            assert (tuple(item["cut"]), tuple(item["graft_into"])) in self.moves[a][b]


def incidences(bodies, cuts, window=None):
    output = defaultdict(list), defaultdict(list)
    for t in range(max(map(len, bodies))):
        for side in range(2):
            labels = defaultdict(list)
            for i, body in enumerate(bodies):
                if t >= len(body) or (t >= cuts[i]) != side:
                    continue
                if window is None or cuts[i] - window <= t < cuts[i] + window:
                    labels[body[t]].append(i)
            for u, v in combinations(labels.values(), 2):
                for a in combinations(u, 2):
                    for b in combinations(v, 2):
                        output[side][code((a, b))].append(t)
    return [dict(side) for side in output]


def verify_synthetic(reference):
    target = RESULT / "qualification.json"
    payload = json.loads(target.read_text())
    counts = {}
    for arm, packets in payload["packets"].items():
        counts[arm] = 0
        assert len(packets) == 8
        for packet in packets:
            a, b = packet["truth"]
            assert (b in reference.moves[a], a == b) == (arm == "one_move", arm == "fixed")
            rows = packet["rows"]
            assert len(rows) == 120
            bodies = tuple(zip(*rows))
            assert all(all(x != y for x, y in zip(body, body[1:])) for body in bodies)
            sites = incidences(bodies, (60,) * 6)
            for t, (row, split) in enumerate(zip(rows, packet["sampled_splits"])):
                assert sorted(Counter(row).values()) == [1, 1, 2, 2]
                side = t // 60
                assert split in reference.signatures[(a, b)[side]] and t in sites[side][split]
            reference.verify_decision(sites, packet["result"])
            counts[arm] += bool(packet["result"]["score"])
    passed = counts["one_move"] >= 6 and counts["fixed"] <= 1 and counts["distant"] <= 1
    assert counts == payload["positive_counts"] and passed == payload["qualified"]
    return dict(packets=24, sampled_sites=2880, positive_counts=counts, qualified=passed,
                qualification_sha256=digest(target))


def physical():
    messages = json.loads(MESSAGES.read_text())["messages"]
    bodies, body_cuts = [], []
    for name in NAMES:
        panel = messages[name]
        rows = unpack_grid(panel["rendered_stream"])
        assert rows == panel["rows"]
        groups = triangulate(rows)
        values = [glyph["value"] for group in groups for glyph in group]
        assert values == panel["values"] and values[0] == 66
        bodies.append(tuple(values[1:]))
        body_cuts.append(tuple(sum(map(len, groups[:k + 1])) - 1 for k in range(3)))
    return tuple(bodies), tuple(zip(*body_cuts))


def legal_rotations(body, prefix=25):
    tail = body[prefix:]
    valid = {}
    for index in range(len(tail)):
        rotated = body[:prefix] + tuple(tail[(i + index) % len(tail)] for i in range(len(tail)))
        if all(x != y for x, y in zip(rotated, rotated[1:])):
            assert Counter(rotated) == Counter(body)
            valid[index] = rotated
    return valid


def verify_eye(reference):
    target = RESULT / "eye.json"
    payload = json.loads(target.read_text())
    assert tuple(payload["names"]) == NAMES
    bodies, cuts = physical()
    assert [list(cut) for cut in cuts] == payload["physical_cuts"]
    assert list(map(len, bodies)) == payload["body_lengths"]
    for i, cut in enumerate(cuts):
        sites = incidences(bodies, cut)
        assert sites == payload["sites"][i]
        reference.verify_decision(sites, payload["observed"][i])

    rng = random.Random(NULL_SEED)
    rotations = [legal_rotations(body) for body in bodies]
    assert list(map(len, rotations)) == payload["valid_shift_counts"]
    assert len(payload["nulls"]) == NULL_REPLICATES
    null_maxima = []
    for trial in payload["nulls"]:
        selected = [rng.choice(list(permitted)) for permitted in rotations]
        assert selected == trial["shifts"]
        control = tuple(options[key] for options, key in zip(rotations, selected))
        for i, cut in enumerate(cuts):
            left, right = incidences(control, cut)
            adequate = min(len(left), len(right)) >= 4
            assert adequate == trial["adequate"][i]
            a, b = reference.candidates(left), reference.candidates(right)
            meets = adequate and a.isdisjoint(b) and any(reference.moves[name].keys() & b for name in a)
            assert trial["scores"][i] == (min(len(left), len(right)) if meets else 0)
        null_maxima.append(max(trial["scores"]))
    assert {str(k): v for k, v in Counter(null_maxima).items()} == payload["null_max_histogram"]
    maximum = max(row["score"] for row in payload["observed"])
    inclusive = [1 + sum(value >= maximum for value in null_maxima), NULL_REPLICATES + 1]
    assert maximum == payload["observed_maximum"] and inclusive == payload["inclusive_tail"]
    lead = bool(maximum) and inclusive[0] * 20 <= inclusive[1]
    assert lead == payload["lead_before_witness_replay"]
    return dict(messages_sha256=digest(MESSAGES), eye_sha256=digest(target), physical_body_cells=sum(
        map(len, bodies)), observed_seams=len(cuts), null_seams=len(cuts) * NULL_REPLICATES,
        inclusive_tail=inclusive, lead=lead)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("synthetic", "eye"))
    stage = parser.parse_args().stage
    started = utc()
    clock = time.perf_counter()
    reference = Reference()
    certificates = reference.compare_tree_bank(TreeBank())
    payload = verify_synthetic(reference) if stage == "synthetic" else verify_eye(reference)
    payload.update(rooted_trees=len(reference.names), unrooted_signatures=len(set(
        reference.signatures.values())), move_certificates=certificates, started_utc=started,
        ended_utc=utc(), wall_seconds=time.perf_counter() - clock,
        protocol_sha256=protocol_digest("Test as fixed before running"), replay_sha256=digest(Path(__file__)))
    save("qualification_replay.json" if stage == "synthetic" else "eye_replay.json", payload)
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
