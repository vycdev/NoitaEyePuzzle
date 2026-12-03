"""Certified subset capacity for the two fixed long cycles."""

from collections import Counter
import hashlib
from itertools import combinations, permutations
import json
from pathlib import Path
import random
import resource
import time

import screen

CPU_CAP = 900
CELL_CPU = 45
NODE_CAP = 30_000
SEED = 15720261205


def members(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def as_mask(labels):
    return sum(1 << x for x in labels)


class Orbit:
    def __init__(self, times, length):
        self.length = length
        bits = [as_mask(set(t % length for t in values)) for values in times]
        self.bits = bits
        self.sizes = [mask.bit_count() for mask in bits]
        full = (1 << length) - 1
        self.rotated = [
            [((mask << s) | (mask >> (length - s))) & full for s in range(length)]
            for mask in bits
        ]
        self.pair_min = {
            (a, b): min((bits[a] | translated).bit_count() for translated in self.rotated[b][1:])
            for a, b in combinations(range(len(bits)), 2)
        }
        self.triples = {}

    def triple_min(self, items):
        a, b, c = sorted(items)
        key = a, b, c
        known = self.triples.get(key)
        if known is not None:
            return known
        bit = self.bits[a]
        best = self.length
        lower = max(self.pair_min[a, b], self.pair_min[a, c], self.pair_min[b, c])
        for s in range(1, self.length):
            ab = bit | self.rotated[b][s]
            if ab.bit_count() >= best:
                continue
            for t, rotated_c in enumerate(self.rotated[c][1:], start=1):
                if s != t:
                    best = min(best, (ab | rotated_c).bit_count())
                    if best == lower:
                        self.triples[key] = best
                        return best
        self.triples[key] = best
        return best


class LiteralOrbit:
    def __init__(self, times, length):
        self.length = length
        self.sets = [frozenset(t % length for t in values) for values in times]
        # Rotate in the opposite direction. Opposite shifts enumerate the same set of placements.
        self.rotations = [
            [frozenset((r - s) % length for r in residues) for s in range(length)]
            for residues in self.sets
        ]
        self.pair_min = {
            (a, b): len(self.sets[a]) + len(self.sets[b]) - max(
                len(self.sets[a] & placed) for placed in self.rotations[b][1:]
            )
            for a, b in combinations(range(len(times)), 2)
        }
        self.triple_cache = {}

    def triple_fits(self, items, ceiling):
        a, b, c = sorted(items)
        key = a, b, c, ceiling
        if key in self.triple_cache:
            return self.triple_cache[key]
        for s in range(1, self.length):
            fixed = self.sets[a] | self.rotations[b][s]
            slack = ceiling - len(fixed)
            if slack < 0:
                continue
            for t in range(1, self.length):
                if s != t and len(self.rotations[c][t] - fixed) <= slack:
                    self.triple_cache[key] = True
                    return True
        self.triple_cache[key] = False
        return False

    def verify_witness(self, chosen, count, ceiling, triples):
        if len(set(chosen)) != count or any(len(self.sets[x]) > ceiling for x in chosen):
            raise ValueError("Subset witness violates size or individual capacity")
        if any(self.pair_min[tuple(sorted(pair))] > ceiling for pair in combinations(chosen, 2)):
            raise ValueError("Subset witness violates pair capacity")
        if triples and any(not self.triple_fits(triple, ceiling) for triple in combinations(chosen, 3)):
            raise ValueError("Subset witness violates triple capacity")


class Capped(Exception):
    pass


class Projection:
    def __init__(self, orbit, literal, count, ceiling, triples):
        self.orbit = orbit
        self.literal = literal
        self.count = count
        self.ceiling = ceiling
        self.triples = triples
        self.start = time.process_time()
        self.candidates = as_mask(x for x, size in enumerate(orbit.sizes) if size <= ceiling)
        self.adjacency = [0] * len(orbit.bits)
        for (x, y), size in orbit.pair_min.items():
            if size <= ceiling:
                self.adjacency[x] |= 1 << y
                self.adjacency[y] |= 1 << x
        self.nodes = 0

    def check_time(self):
        if time.process_time() - self.start >= CELL_CPU:
            raise Capped("CPU")

    def cover(self, candidates):
        """Partition into classes of mutually pair-incompatible labels."""
        classes = []
        uncovered = candidates
        while uncovered:
            colors = 0
            remaining = uncovered
            while remaining:
                bit = remaining & -remaining
                vertex = bit.bit_length() - 1
                colors |= bit
                uncovered ^= bit
                remaining &= ~bit & ~self.adjacency[vertex]
            classes.append(colors)
        return classes

    def search(self, chosen, candidates):
        self.nodes += 1
        if self.nodes > NODE_CAP:
            raise Capped("nodes")
        self.check_time()
        need = self.count - len(chosen)
        if need == 0:
            return chosen, None
        if candidates.bit_count() < need:
            return None, (tuple(1 << x for x in members(candidates)), ())
        colors = self.cover(candidates)
        branches = []
        for i in range(len(colors) - 1, -1, -1):
            if i + 1 < need:
                return None, (tuple(group & candidates for group in colors[:i + 1]), tuple(branches))
            for vertex in reversed(tuple(members(colors[i]))):
                candidates ^= 1 << vertex
                later = candidates & self.adjacency[vertex]
                if self.triples and chosen:
                    for other in members(later):
                        for anchor in chosen:
                            if self.orbit.triple_min((vertex, other, anchor)) > self.ceiling:
                                later ^= 1 << other
                                break
                witness, child = self.search((*chosen, vertex), later)
                if witness is not None:
                    return witness, None
                branches.append((vertex, later, child))
        return None, ((), tuple(branches))

    def verify(self, chosen, candidates, proof, counts):
        """Replay the branch partition and literal pair and triple reasons."""
        self.check_time()
        cover, children = proof
        remaining = set(candidates)
        for pivot, child_mask, child in children:
            if pivot not in remaining:
                raise ValueError("Proof reused a branch pivot")
            remaining.remove(pivot)
            kept = set(members(child_mask))
            if not kept.issubset(remaining):
                raise ValueError("Proof introduced outside candidates into a child")
            for dropped in remaining - kept:
                pair = tuple(sorted((pivot, dropped)))
                if self.literal.pair_min[pair] > self.ceiling:
                    counts["pair_drops"] += 1
                    continue
                if self.triples and any(not self.literal.triple_fits(
                        (pivot, dropped, anchor), self.ceiling) for anchor in chosen):
                    counts["triple_drops"] += 1
                    continue
                raise ValueError("Proof dropped a potentially compatible label")
            counts["branches"] += 1
            self.verify((*chosen, pivot), kept, child, counts)

        if len(chosen) + len(cover) >= self.count:
            raise ValueError("Terminal color cover does not prove a capacity deficiency")
        covered = set()
        for block in cover:
            labels = set(members(block))
            if covered & labels or not labels.issubset(remaining):
                raise ValueError("Color cover is not a partition")
            for pair in combinations(sorted(labels), 2):
                counts["color_pairs"] += 1
                if self.literal.pair_min[pair] <= self.ceiling:
                    raise ValueError("Color cover merged a compatible pair")
            covered.update(labels)
        if covered != remaining:
            raise ValueError("Color cover omitted remaining labels")
        counts["terminal_covers"] += 1

    def solve(self):
        if set(members(self.candidates)) != {
            x for x, residues in enumerate(self.literal.sets) if len(residues) <= self.ceiling
        }:
            raise ValueError("Independent individual gates differ")
        counts = Counter()
        out = {"ceiling": self.ceiling, "eligible": self.candidates.bit_count()}
        try:
            witness, proof = self.search((), self.candidates)
            if witness is not None:
                self.literal.verify_witness(witness, self.count, self.ceiling, self.triples)
                self.check_time()
                out.update(status="FEASIBLE_PROJECTION", witness=sorted(witness))
            else:
                self.verify((), set(members(self.candidates)), proof, counts)
                if counts["terminal_covers"] != self.nodes:
                    raise ValueError("Independent proof replay missed a search node")
                digest = hashlib.sha256(json.dumps(proof, separators=(",", ":")).encode()).hexdigest()
                out.update(status="INFEASIBLE_PROJECTION", proof_sha256=digest, independent_checks=dict(counts))
        except Capped as error:
            out.update(status="UNKNOWN", cap=str(error))
        return {**out, "nodes": self.nodes, "cpu_seconds": time.process_time() - self.start}


def paired_orbits(times, length):
    producer, independent = Orbit(times, length), LiteralOrbit(times, length)
    if producer.pair_min != independent.pair_min:
        raise ValueError("Independent pair union minima disagree")
    return producer, independent


def exhaustive_tiny():
    rng = random.Random(SEED + 99)
    summaries = []
    for count, length in ((6, 4), (8, 5)):
        menus = [
            [{x % length, (x + 1) % length} for x in range(count)],
            [{0, 1} if x < 3 else {x} for x in range(count)],
            [{t for t in range(11) if rng.randrange(3) == 0} for _ in range(count)],
        ]
        for index, times in enumerate(menus):
            orbit, literal = paired_orbits(times, length)
            pair = {}
            triple = {}
            for arity, table in ((2, pair), (3, triple)):
                for subset in combinations(range(count), arity):
                    table[subset] = min(
                        len({(t + shift) % length for label, shift in zip(subset, (0, *shifts)) for t in times[label]})
                        for shifts in permutations(range(1, length), arity - 1)
                    )
            if pair != orbit.pair_min or any(value != orbit.triple_min(key) for key, value in triple.items()):
                raise ValueError("Tiny literal minima mismatch")
            floors = []
            for triples in (False, True):
                requirements = []
                for subset in combinations(range(count), length):
                    costs = [len(set(t % length for t in times[label])) for label in subset]
                    costs.extend(pair[x] for x in combinations(subset, 2))
                    if triples:
                        costs.extend(triple[x] for x in combinations(subset, 3))
                    requirements.append(max(costs))
                optimum = min(requirements)
                floors.append(optimum)
                for ceiling in range(length + 1):
                    result = Projection(orbit, literal, length, ceiling, triples).solve()
                    expect = "FEASIBLE_PROJECTION" if optimum <= ceiling else "INFEASIBLE_PROJECTION"
                    if result["status"] != expect:
                        raise ValueError("Exhaustive tiny projection disagrees")
            summaries.append({"labels": count, "length": length, "menu": index, "optima": floors,
                              "pair_cells": len(pair), "triple_cells": len(triple),
                              "budget_cells": 2 * (length + 1)})
    orbit, _ = paired_orbits([{0, 1}] * 3, 6)
    if max(orbit.pair_min.values()) != 3 or orbit.triple_min((0, 1, 2)) != 4:
        raise ValueError("Strict triple union control did not separate the arms")
    return summaries


def legal_controls():
    rng = random.Random(SEED)
    controls = []
    for index in range(8):
        arms = []
        for length in (35, 37):
            group = rng.sample(range(82), length)
            support = set(rng.sample(range(length), 8))
            times = [set(rng.sample(range(136), 10)) for _ in range(82)]
            for origin, label in enumerate(group):
                times[label] = {(r - origin) % length for r in support}
            orbit, literal = paired_orbits(times, length)
            if any(orbit.pair_min[tuple(sorted(pair))] > 8 for pair in combinations(group, 2)):
                raise ValueError("Pair projection pruned a legal planted group")
            if any(orbit.triple_min(triple) > 8 for triple in combinations(group, 3)):
                raise ValueError("Triple projection pruned a legal planted group")
            for origin, label in enumerate(group):
                if {(r + origin) % length for r in literal.sets[label]} != support:
                    raise ValueError("Planted witness does not fit supplied support")
            arms.append({"length": length, "pair_checks": length * (length - 1) // 2,
                         "triple_checks": length * (length - 1) * (length - 2) // 6})
        controls.append({"case": index, "groups": arms})
    return controls


def scan(orbit, literal, length, triples, start):
    rows = []
    for ceiling in range(start, length + 1):
        row = Projection(orbit, literal, length, ceiling, triples).solve()
        rows.append(row)
        if row["status"] == "FEASIBLE_PROJECTION":
            break
    lower = max((r["ceiling"] + 1 for r in rows if r["status"] == "INFEASIBLE_PROJECTION"), default=start)
    upper = next((r["ceiling"] for r in rows if r["status"] == "FEASIBLE_PROJECTION"), None)
    if upper is not None and lower > upper:
        raise ValueError("Nonmonotone projected certificates")
    return {"lower": lower, "upper": upper, "rows": rows}


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_CAP, CPU_CAP))
    start_cpu, start_wall = time.process_time(), time.monotonic()
    screen.write("subsets_started", {
        "utc": screen.stamp(), "process_cpu_cap_seconds": CPU_CAP, "cell_cpu_cap_seconds": CELL_CPU,
        "nodes_per_cell": NODE_CAP, "seed": SEED, "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    })
    tiny = exhaustive_tiny()
    legal = legal_controls()
    screen.write("subsets_controls", {"utc": screen.stamp(), "tiny": tiny, "legal": legal})
    # W157's two readers already rebuilt these time sets; no new Eye framing occurs here.
    normal = json.loads((screen.OUTPUT / "primary.json").read_text())["normalization"]
    frame = {int(label): ticks for label, ticks in normal["time_sets"].items()}
    labels = sorted(frame)
    times = [frame[x] for x in labels]
    groups = {}
    for length in (35, 37):
        orbit, literal = paired_orbits(times, length)
        pair = scan(orbit, literal, length, False, 0)
        triples = scan(orbit, literal, length, True, pair["lower"])
        for arm in (pair, triples):
            for row in arm["rows"]:
                if "witness" in row:
                    row["witness"] = sorted(labels[x] for x in row["witness"])
        groups[length] = {
            "pair": pair, "pair_and_triple": triples, "cached_triple_minima": len(orbit.triples),
            "independent_pair_minima": len(orbit.pair_min),
        }
        print(json.dumps({"length": length, "pair": [pair["lower"], pair["upper"]],
                          "pair_and_triple": [triples["lower"], triples["upper"]]}), flush=True)
    total = {arm: 10 + sum(group[arm]["lower"] for group in groups.values()) for arm in ("pair", "pair_and_triple")}
    screen.write("subsets", {"utc": screen.stamp(), "groups": groups, "partition_support_floor": total,
                             "cpu_seconds": time.process_time() - start_cpu,
                             "wall_seconds": time.monotonic() - start_wall})


if __name__ == "__main__":
    main()
