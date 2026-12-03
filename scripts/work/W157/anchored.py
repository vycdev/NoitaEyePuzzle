"""Capacity covers strengthened with exact triples involving a fixed occupant."""

import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import resource
import time

import screen
from subsets import Capped, Projection, SEED, as_mask, members, paired_orbits

CAP_CPU = 250
CELL_CPU = 90
EYE_MENU = ((35, 14), (37, 15))


class AnchoredProjection(Projection):
    def __init__(self, orbit, literal, count, ceiling):
        super().__init__(orbit, literal, count, ceiling, True)
        self.anchors = ()

    def check_time(self):
        if time.process_time() - self.start >= CELL_CPU:
            raise Capped("CPU")

    def search(self, chosen, candidates):
        previous = self.anchors
        self.anchors = chosen
        try:
            return super().search(chosen, candidates)
        finally:
            self.anchors = previous

    def cover(self, candidates):
        if not self.anchors:
            return super().cover(candidates)
        blocks = []
        uncovered = candidates
        # A block is a clique in the graph of incompatibilities given the fixed occupants.
        while uncovered:
            block = 0
            remaining = uncovered
            while remaining:
                bit = remaining & -remaining
                vertex = bit.bit_length() - 1
                block |= bit
                uncovered ^= bit
                remaining ^= bit
                for other in members(remaining & self.adjacency[vertex]):
                    if all(self.orbit.triple_min((x, vertex, other)) <= self.ceiling for x in self.anchors):
                        remaining ^= 1 << other
            blocks.append(block)
        return blocks

    def reason(self, left, right, chosen):
        pair = tuple(sorted((left, right)))
        if self.literal.pair_min[pair] > self.ceiling:
            return "pair"
        if any(not self.literal.triple_fits((a, left, right), self.ceiling) for a in chosen):
            return "anchored_triple"
        raise ValueError("A projected conflict has no independently certified reason")

    def verify(self, chosen, candidates, proof, counts):
        self.check_time()
        blocks, children = proof
        remainder = set(candidates)
        for pivot, child_mask, child in children:
            remainder.remove(pivot)
            kept = set(members(child_mask))
            if not kept <= remainder:
                raise ValueError("Anchored branch introduced outside labels")
            for dropped in remainder - kept:
                counts["drop_" + self.reason(pivot, dropped, chosen)] += 1
            counts["branches"] += 1
            self.verify((*chosen, pivot), kept, child, counts)

        if len(chosen) + len(blocks) >= self.count:
            raise ValueError("Anchored cover allows too many occupants")
        seen = set()
        for block in blocks:
            labels = set(members(block))
            if labels & seen:
                raise ValueError("Anchored cover contains overlap")
            seen.update(labels)
            for a, b in combinations(sorted(labels), 2):
                counts["cover_" + self.reason(a, b, chosen)] += 1
        if seen != remainder:
            raise ValueError("Anchored cover lost an occupant")
        counts["terminal_covers"] += 1


def controls():
    receipt = json.loads((screen.OUTPUT / "subsets_controls.json").read_text())["tiny"]
    optima = {(x["labels"], x["menu"]): x["optima"][1] for x in receipt}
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
            optimum = optima[count, index]
            for ceiling in range(length + 1):
                row = AnchoredProjection(orbit, literal, length, ceiling).solve()
                expected = "FEASIBLE_PROJECTION" if optimum <= ceiling else "INFEASIBLE_PROJECTION"
                if row["status"] != expected:
                    raise ValueError("Anchored proof differs from finite oracle")
            summaries.append({"labels": count, "length": length, "menu": index,
                              "exact_projection_floor": optimum, "ceilings": length + 1})

    orbit, literal = paired_orbits([{0, 1}] * 3, 6)
    branch = AnchoredProjection(orbit, literal, 3, 3)
    branch.anchors = (0,)
    raw_candidates = as_mask((1, 2))
    if len(Projection(orbit, literal, 3, 3, True).cover(raw_candidates)) != 2:
        raise ValueError("Pair cover lost a compatible pair")
    if branch.cover(raw_candidates) != [raw_candidates] or branch.reason(1, 2, (0,)) != "anchored_triple":
        raise ValueError("Strict anchored cover failed to combine a pair")
    return summaries


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (CAP_CPU, CAP_CPU))
    start_cpu, start_wall = time.process_time(), time.monotonic()
    screen.write("anchored_started", {
        "utc": screen.stamp(), "process_cpu_cap_seconds": CAP_CPU, "cell_cpu_cap_seconds": CELL_CPU,
        "menu": EYE_MENU, "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    })
    tiny = controls()
    normalization = json.loads((screen.OUTPUT / "primary.json").read_text())["normalization"]
    frames = {int(label): ticks for label, ticks in normalization["time_sets"].items()}
    labels = sorted(frames)
    times = [frames[x] for x in labels]

    results = []
    for length, ceiling in EYE_MENU:
        orbit, literal = paired_orbits(times, length)
        value = AnchoredProjection(orbit, literal, length, ceiling).solve()
        if "witness" in value:
            value["witness"] = sorted(labels[x] for x in value["witness"])
        results.append({"length": length, **value})
        print(json.dumps(results[-1]), flush=True)
    total = 10 + sum(row["ceiling"] + (row["status"] == "INFEASIBLE_PROJECTION") for row in results)
    screen.write("anchored", {
        "utc": screen.stamp(), "tiny": tiny, "cells": results, "partition_support_floor": total,
        "cpu_seconds": time.process_time() - start_cpu, "wall_seconds": time.monotonic() - start_wall,
    })


if __name__ == "__main__":
    main()
