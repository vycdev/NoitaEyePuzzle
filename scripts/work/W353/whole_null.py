"""Globally uniform exact-bigram null with fixed protected positions."""

import argparse
import json
import math
import random
import time
from collections import Counter, defaultdict
from itertools import product
from statistics import median

import audit
from screen import GENERATED, RESULTS, brief, read_inputs, score, starts_menu, write_json

RETRIES = 30_000
DRAWS = 399


def protected_blocks(length, mask):
    ordered = sorted(mask | {0, length - 1})
    closed = []
    left = right = ordered[0]
    for i in ordered[1:]:
        if i > right + 1:
            closed.append((left, right))
            left = i
        right = i
    return closed + [(left, right)]


class Quotient:
    def __init__(self, tape, mask):
        self.tape = tape
        blocks = protected_blocks(len(tape), mask)
        self.lo = blocks[0][1]
        self.hi = max(self.lo, blocks[-1][0])
        self.mask = mask
        self.markers = {}
        self.adj = defaultdict(list)
        self.normal_edges = Counter()
        self.start = tape[self.lo]
        self.end = tape[self.hi]
        self.edge_count = 0
        self.internal_pins = [a for a, b in blocks[1:-1] if a == b]
        links = {a: b for a, b in blocks[1:-1] if a < b}
        k = self.lo
        while k < self.hi:
            next_k = links.get(k, k + 1)
            u, v = tape[k], tape[next_k]
            self.adj[u].append((v, self.edge_count))
            if k in links:
                self.markers[self.edge_count] = (k, tape[k + 1:next_k + 1])
            else:
                self.normal_edges[u, v] += 1
            self.edge_count += 1
            k = next_k
        self.vertices = sorted(self.adj)

    def arborescence(self, rng):
        """Cycle-pop independently sampled outgoing edge choices to root at end."""
        steps = 0
        tree = {v: rng.choice(self.adj[v]) for v in self.vertices if v != self.end}
        settled = {self.end}
        for vertex in self.vertices:
            path, index = [], {}
            while vertex not in settled:
                steps += 1
                if steps > 200_000:
                    raise RuntimeError("arborescence step limit")
                if vertex in index:
                    j = index[vertex]
                    for v in path[j:]:
                        tree[v] = rng.choice(self.adj[v])
                        del index[v]
                    del path[j:]
                index[vertex] = len(path)
                path.append(vertex)
                vertex = tree[vertex][0]
            settled.update(path)
        return tree

    def draw_edges(self, rng):
        tree = self.arborescence(rng)
        order = {}
        for v in self.vertices:
            edges = self.adj[v][:]
            if v == self.end:
                rng.shuffle(edges)
            else:
                last = tree[v]
                edges.remove(last)
                rng.shuffle(edges)
                edges.insert(0, last)
            order[v] = edges
        trail = []
        current = self.start
        while order.get(current):
            edge = order[current].pop()
            trail.append(edge)
            current = edge[0]
        assert len(trail) == self.edge_count and current == self.end
        return trail

    def expand(self, trail):
        if not trail:
            assert self.edge_count == 0
            return self.tape[:]
        values = self.tape[:self.lo + 1]
        for v, edge in trail:
            if edge in self.markers:
                start, blocked = self.markers[edge]
                if len(values) - 1 != start:
                    return None
                values.extend(blocked)
            else:
                values.append(v)
        assert len(values) == self.hi + 1
        if any(values[i] != self.tape[i] for i in self.internal_pins):
            return None
        return values + self.tape[self.hi + 1:]

    def draw(self, rng):
        for trial in range(1, RETRIES + 1):
            values = self.expand(self.draw_edges(rng))
            if values is not None:
                return trial, values
        return RETRIES, None

    def exhaustive_edges(self):
        def walk(v, trail, used):
            if len(trail) == self.edge_count:
                if v == self.end:
                    yield trail
                return
            for w, eid in self.adj.get(v, ()):
                if eid not in used:
                    yield from walk(w, trail + [(w, eid)], used | {eid})
        return walk(self.start, [], set())


def vertex_walks(tape, mask):
    arcs = Counter(zip(tape, tape[1:]))
    indices = sorted(arcs)
    expected = {i: tape[i] for i in mask | {0, len(tape) - 1}}
    out = set()

    def extend(path):
        i = len(path)
        if i == len(tape):
            out.add(path)
            return
        for a, b in indices:
            if path[-1] == a and arcs[a, b] and expected.get(i, b) == b:
                arcs[a, b] -= 1
                extend(path + (b,))
                arcs[a, b] += 1

    extend((tape[0],))
    return out


def exhaustive_law():
    cases, trails, possible = 0, 0, 0
    maximum = 0
    for length in range(4, 7):
        for word in product(range(3), repeat=length):
            for pattern in range(1 << (length - 2)):
                mask = {i + 1 for i in range(length - 2) if pattern >> i & 1}
                tape = list(word)
                conditional = vertex_walks(tape, mask)
                quotient = Quotient(tape, mask)
                compressed = Counter()
                for sample in quotient.exhaustive_edges():
                    result = quotient.expand(sample)
                    if result is not None:
                        compressed[tuple(result)] += 1
                assert set(compressed) == conditional
                multiplicity = math.prod(math.factorial(m) for m in quotient.normal_edges.values())
                assert all(n == multiplicity for n in compressed.values())
                cases += 1
                trails += sum(compressed.values())
                possible += len(conditional)
                maximum = max(maximum, len(conditional))
    return {"masked_tapes": cases, "accepted_labelled_trails": trails,
            "unique_valid_realisations": possible, "largest_exact_support": maximum}


def gap_inventories(tape, protected):
    bounds = sorted(protected | {0, len(tape) - 1})
    return [Counter(zip(tape[lo:hi], tape[lo + 1:hi + 1])) for lo, hi in zip(bounds, bounds[1:])]


def replay_reference(tapes, cuts, masks, draws, summaries):
    lengths = list(map(len, tapes))
    inventories = [Counter(zip(t, t[1:])) for t in tapes]
    starts = {w: audit.allowed(masks, lengths, w) for w in audit.WIDTHS}
    for draw, expected in zip(draws, summaries):
        for tape, control, inventory, protected in zip(tapes, draw, inventories, masks):
            assert len(tape) == len(control) and tape[0] == control[0] and tape[-1] == control[-1]
            assert all(tape[i] == control[i] for i in protected)
            assert inventory == Counter(zip(control, control[1:]))
        audit.inspect_packet(draw, cuts, starts, expected)


def run():
    begin = time.perf_counter()
    tapes, cuts, masks = read_inputs()
    rng = random.Random(3534399)
    starts = starts_menu(list(map(len, tapes)), masks)
    observed = json.loads((RESULTS / "eye.json").read_text())["eye"]["calls"]
    samplers = [Quotient(t, m) for t, m in zip(tapes, masks)]
    previous_inventories = [gap_inventories(t, m) for t, m in zip(tapes, masks)]
    expected = [Counter(zip(t, t[1:])) for t in tapes]
    hamming, draws, summaries = [], [], []
    unique_by_panel = [set() for _ in tapes]
    changed_inventories = [0] * len(tapes)
    attempts_by_panel = [[] for _ in tapes]
    capped = None
    packet_reallocations = 0
    for trial in range(DRAWS):
        packet = []
        for p, sampler in enumerate(samplers):
            tries, sample = sampler.draw(rng)
            attempts_by_panel[p].append(tries)
            if sample is None:
                capped = [trial, p]
                break
            assert Counter(zip(sample, sample[1:])) == expected[p]
            assert all(sample[i] == tapes[p][i] for i in masks[p])
            packet.append(sample)
        if capped is not None:
            break
        rows, _, groups, evaluated = score(packet, cuts, starts)
        draws.append(packet)
        summaries.append(brief(rows, groups, evaluated))
        changed = False
        for p, (seen, body) in enumerate(zip(unique_by_panel, packet)):
            seen.add(tuple(body))
            if gap_inventories(body, masks[p]) != previous_inventories[p]:
                changed = True
                changed_inventories[p] += 1
        packet_reallocations += changed
        hamming.append(sum(a != b for orig, repl in zip(tapes, packet) for a, b in zip(orig, repl)))
    path = GENERATED / "whole_null_tapes.json"
    digest = write_json(path, draws)
    results = {"draws": len(draws), "requested": DRAWS, "cap": capped, "sha256": digest,
               "bytes": path.stat().st_size, "seconds_draw": time.perf_counter() - begin, "null": summaries,
               "tail": None if capped is not None else (1 + sum(len(x["calls"]) >= len(observed)
                                                               for x in summaries)) / (DRAWS + 1),
               "unique_packets": len({tuple(map(tuple, packet)) for packet in draws}),
               "unique_bodies": list(map(len, unique_by_panel)), "changed_gap_inventories": changed_inventories,
               "packets_with_reallocated_edges": packet_reallocations,
               "attempts": [{"total": sum(v), "max": max(v, default=0)} for v in attempts_by_panel],
               "hamming": [min(hamming), median(hamming), max(hamming)] if hamming else []}
    replay_reference(tapes, cuts, masks, draws, summaries)
    results["exhaustive_law"] = exhaustive_law()
    results["seconds"] = time.perf_counter() - begin
    write_json(RESULTS / "whole_null.json", results)
    print(json.dumps({k: v for k, v in results.items() if k != "null"}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--law-only", action="store_true")
    args = parser.parse_args()
    if args.law_only:
        print(json.dumps(exhaustive_law()))
    else:
        run()
