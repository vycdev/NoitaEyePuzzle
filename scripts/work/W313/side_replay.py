"""Independent Python relaxation for side-only full-suffix exclusions."""

import argparse
import itertools
from collections import Counter
from pathlib import Path

from fixtures313 import BULK, READERS, RESULT, SIZE, menu, stream
from proofs import census, cpu, force, oracle, take, try_key
from run import file_pin, load, save

PRIMARY = BULK / "primary"


class Recheck:
    def __init__(self, crib, wire, setting, deadline, size=SIZE, readers=READERS):
        self.crib, self.wire = crib, wire
        self.width = len(crib[0])
        self.deadline, self.size = deadline, size
        self.depth = setting[2]
        self.outer = [(1 << s) - 1 if s < self.depth else ((1 << size) - 1) ^ ((1 << (s + 1)) - 1)
                      for s in range(size)]
        self.left = (1 << self.depth) - 1
        self.right = ((1 << size) - 1) ^ ((1 << (self.depth + 1)) - 1)
        self.sides = (self.left, self.right)
        a, b, _ = setting
        self.reads = tuple((a * p + b) % size for p in range(readers))
        self.palette = sum(1 << r for r in self.reads)
        self.observed = sorted(set(itertools.chain.from_iterable(wire)))
        self.panels = sorted(range(len(wire)), key=lambda p: (min(p, len(wire) - p - 1), -p))
        assert len({head[0] for head in crib}) == len({row[0] for row in wire}) == 1
        contradiction, bindings = oracle.scan(crib, take(wire, self.width), setting, size)
        assert contradiction is None
        anchored_deck = oracle.trace(crib[0][:1], range(size), setting)[1]
        self.anchored = {label: anchored_deck.index(slot) for slot, label, _ in bindings}
        free = ((1 << size) - 1) ^ sum(1 << slot for slot in self.anchored.values())
        self.free_outer = [self.popcount(m & free) for m in self.outer]
        self.free_inner = [self.popcount(free & self.sides[s > self.depth]) - self.free_outer[s] for s in range(size)]
        self.domains = [1 << self.anchored[g] if g in self.anchored else free for g in range(size)]
        self.counts = Counter()

    @staticmethod
    def popcount(bits):
        return bin(bits).count("1")

    def first_use(self, candidates, fixed, unnamed, glyph, required):
        allowed = 0
        for s in force.members(candidates):
            if s == self.depth:
                continue
            side = s > self.depth
            known_outward = self.popcount(fixed & self.outer[s])
            other_inward = self.free_inner[s] - (glyph not in self.anchored)
            min_outward = known_outward + max(0, unnamed[side] - other_inward)
            max_outward = known_outward + min(unnamed[side], self.free_outer[s])
            if side:
                lo, hi = s + min_outward, s + max_outward
            else:
                lo, hi = s - max_outward, s - min_outward
            if 0 <= lo <= hi < self.size and required & (((1 << (hi + 1)) - 1) ^ ((1 << lo) - 1)):
                allowed |= 1 << s
        return allowed

    def explore(self, domains, cursors):
        self.counts["states"] += 1
        if self.counts["states"] % 32 == 1 and cpu() >= self.deadline:
            return "UNKNOWN"
        active = set()
        for i in self.panels:
            at, left, pivot, right, fixed, unbound_left, unbound_right = cursors[i]
            row, head = self.wire[i], self.crib[i]
            while at < len(row):
                g = row[at]
                required = 1 << self.reads[head[at]] if at < self.width else self.palette
                if g == pivot:
                    return "empty"
                if g in left:
                    index = left.index(g)
                    if not (required & (1 << (self.depth - 1 - index))):
                        return "empty"
                    left = (pivot,) + left[:index] + left[index + 1:]
                elif g in right:
                    index = right.index(g)
                    if not (required & (1 << (self.depth + 1 + index))):
                        return "empty"
                    right = (pivot,) + right[:index] + right[index + 1:]
                else:
                    choices = self.first_use(domains[g], fixed, (unbound_left, unbound_right), g, required)
                    if not choices:
                        return "empty"
                    domains[g] = choices
                    if choices & self.left and choices & self.right:
                        active.add(g)
                        break
                    if g in self.anchored:
                        fixed |= 1 << self.anchored[g]
                    if choices & self.left:
                        left = (pivot,) + left
                        unbound_left += g not in self.anchored
                    else:
                        right = (pivot,) + right
                        unbound_right += g not in self.anchored
                pivot = g
                at += 1
            cursors[i] = (at, left, pivot, right, fixed, unbound_left, unbound_right)
        if not force.has_cover({g: domains[g] for g in self.observed}):
            self.counts["matching_rejections"] += 1
            return "empty"
        if not active:
            return "abstract path"
        glyph = min(active, key=lambda g: (self.popcount(domains[g]), -g))
        for mask in (self.right, self.left):
            subset = domains[glyph] & mask
            if subset:
                child = domains.copy()
                child[glyph] = subset
                result = self.explore(child, cursors.copy())
                if result != "empty":
                    return result
        return "empty"

    def run(self):
        root = [(1, (), row[0], (), 0, 0, 0) for row in self.wire]
        return self.explore(self.domains.copy(), root)


def tiny():
    counts = Counter()
    settings = oracle.menu(5, 3)
    decks = list(itertools.permutations(range(5)))
    for seed in range(313900, 313912):
        rng = stream(seed, "side-replay-toy")
        root = rng.randrange(3)
        bodies = [[root] + [rng.randrange(3) for _ in range(7 + i)] for i in range(3)]
        key, setting = rng.choice(decks), rng.choice(settings)
        wire = [oracle.trace(body, key, setting)[0] for body in bodies]
        cribs = list(itertools.product(*[[(root, p) for p in range(3)] for _ in bodies]))
        found = set()
        for i, setting in enumerate(settings):
            for deck in decks:
                decoded = try_key(((), (), ()), wire, deck, setting, 3)
                if decoded is not None:
                    found.add((i, tuple(tuple(row[:2]) for row in decoded)))
        for crib, options in zip(cribs, census(cribs, take(wire, 2), settings, 5, 3)):
            for i in options:
                result = Recheck(crib, wire, settings[i], float("inf"), 5, 3).run()
                assert result != "UNKNOWN"
                physical = (i, crib) in found
                assert not physical or result == "abstract path"
                counts["questions"] += 1
                counts["physical_positives"] += physical
                counts["checked_exclusions"] += result == "empty"
                counts["relaxation_survivors_without_deck"] += not physical and result == "abstract path"
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    start = cpu()
    toy = tiny()
    receipt = RESULT / "bridge.json"
    shots = [row for row in load(receipt)["rows"] if row["bridge"] == "infeasible"]
    out = []
    for row in shots:
        began = cpu()
        packet = load(PRIMARY / f'{row["stem"]}.input.json.gz')
        proof = Recheck(packet["bank"][row["member"]], packet["wire"], menu()[row["schedule"]], began + 60)
        result = proof.run()
        out.append({"stem": row["stem"], "schedule": row["schedule"], "result": result,
                    "counts": proof.counts, "cpu_seconds": cpu() - began})
    save(RESULT / "side_replay.json", {"rows": out, "toys": toy, "original": file_pin(receipt),
                                      "code": file_pin(Path(__file__)),
                                      "cpu_seconds": cpu() - start})


if __name__ == "__main__":
    main()
