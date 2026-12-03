#!/usr/bin/env python3
"""Find exactly how many distinct supplied prefix cells can certify the menu."""

import hashlib
import itertools
import random
import time
from collections import defaultdict

import model
import oracle
from force import members, popcount
from run import BULK, ROOT, file_pin, load, save, verified_menu


CAP = 360
OPTIMIZE_CAP = 10


class Trie:
    def __init__(self, cribs, wire):
        indexes = {}
        self.nodes, self.ancestors, self.paths = [], [], []
        for crib, row in zip(cribs, wire):
            parent = -1
            path = []
            for p, glyph in zip(crib, row):
                key = (parent, p)
                if key not in indexes:
                    node = len(self.nodes)
                    indexes[key] = node
                    inherited = 0 if parent < 0 else self.ancestors[parent]
                    self.ancestors.append(inherited | (1 << node))
                    self.nodes.append((parent, p, glyph))
                node = indexes[key]
                assert self.nodes[node][2] == glyph
                path.append(node)
                parent = node
            self.paths.append(path)
        self.full = (1 << len(self.nodes)) - 1

    def trace(self, size, schedule):
        a, b, depth = schedule
        initial = list(range(size))
        tapes, outputs = [], []
        for parent, p, _ in self.nodes:
            deck = initial.copy() if parent < 0 else tapes[parent].copy()
            slot = deck.pop((a * p + b) % size)
            outputs.append(slot)
            deck.insert(depth, slot)
            tapes.append(deck)
        return outputs

    def lengths(self, selected):
        return [sum(bool(selected & (1 << node)) for node in path) for path in self.paths]

    def uniform(self, width):
        selected = 0
        for path in self.paths:
            if width:
                selected |= self.ancestors[path[min(width, len(path)) - 1]]
        return selected

    def is_closed(self, selected):
        return all(self.ancestors[i] & selected == self.ancestors[i] for i in members(selected))


def rejection_masks(trie, size, menu, began):
    pair_rows = [[0] * i for i in range(len(trie.nodes))]
    for r, schedule in enumerate(menu):
        if r % 256 == 0 and time.process_time() - began >= CAP:
            raise TimeoutError("Minimum-prefix menu budget exhausted")
        previous = [[] for _ in range(size)]
        bit = 1 << r
        for i, slot in enumerate(trie.trace(size, schedule)):
            for j in previous[slot]:
                pair_rows[i][j] |= bit
            previous[slot].append(i)
    all_schedules = (1 << len(menu)) - 1
    glyphs = [glyph for _, _, glyph in trie.nodes]
    closures = defaultdict(int)
    digest = hashlib.sha256()
    nbytes = (len(menu) + 7) // 8
    for i, row in enumerate(pair_rows):
        for j, equal_slots in enumerate(row):
            rejection = all_schedules ^ equal_slots if glyphs[i] == glyphs[j] else equal_slots
            row[j] = rejection
            if rejection:
                closures[trie.ancestors[i] | trie.ancestors[j]] |= rejection
            digest.update(rejection.to_bytes(nbytes, byteorder="little"))
    return pair_rows, list(closures.items()), digest.hexdigest()


def filter_mask(chosen, alive, pairs, previous=0):
    fresh = chosen ^ previous
    for i in members(fresh):
        bit = 1 << i
        for j in members(chosen ^ bit):
            if j < i:
                alive &= ~pairs[i][j]
            elif not fresh & (1 << j):
                alive &= ~pairs[j][i]
    return alive


def lower_levels(closures, wrong):
    """Cost of the smallest two-node witness closure for each rejection."""
    levels = defaultdict(int)
    for closure, rejections in sorted(closures, key=lambda row: popcount(row[0])):
        newly_covered = wrong & rejections
        if newly_covered:
            levels[popcount(closure)] |= newly_covered
            wrong ^= newly_covered
    assert not wrong
    return sorted(levels.items(), reverse=True)


def upper_witness(trie, pairs, target, all_schedules):
    best = trie.full
    for width in range(1, max(map(len, trie.paths)) + 1):
        cut = trie.uniform(width)
        if filter_mask(cut, all_schedules, pairs) == target:
            best = cut
            break
    uniform_size = popcount(best)
    for order in (
        reversed(range(len(trie.nodes))),
        sorted(range(len(trie.nodes)), key=lambda i: (-popcount(trie.ancestors[i]), i)),
        sorted(range(len(trie.nodes)), key=lambda i: (-popcount(trie.ancestors[i]), -i)),
    ):
        reduced = best
        for i in order:
            bit = 1 << i
            if reduced & bit:
                cut = reduced ^ bit
                if trie.is_closed(cut) and filter_mask(cut, all_schedules, pairs) == target:
                    reduced = cut
        if popcount(reduced) < popcount(best):
            best = reduced
    return best, uniform_size


def undominated(closures, selected, budget):
    allowed = {selected | mask for mask in closures if popcount(selected | mask) <= budget}
    minimum = []
    for mask in sorted(allowed, key=lambda value: (popcount(value), value)):
        if not any(old & mask == old for old in minimum):
            minimum.append(mask)
    return minimum


def solve(trie, pairs, closures, target, n, cap=OPTIMIZE_CAP):
    began = time.process_time()
    all_schedules = (1 << n) - 1
    if target == all_schedules:
        return 0, 0, 0, 0, 0
    levels = lower_levels(closures, all_schedules ^ target)
    lower = levels[0][0]
    best, uniform_size = upper_witness(trie, pairs, target, all_schedules)
    assert lower <= popcount(best)
    known_lower, calls = lower, 0
    obstructions = {}

    def obstruct(index):
        if index not in obstructions:
            bit = 1 << index
            obstructions[index] = [mask for mask, rejections in closures if rejections & bit]
        return obstructions[index]

    def search(selected, alive, budget, seen):
        nonlocal calls
        calls += 1
        if time.process_time() - began >= cap:
            raise TimeoutError
        if alive == target:
            return selected
        if selected in seen:
            return None
        seen.add(selected)
        viable = alive ^ target
        priority = itertools.chain.from_iterable(members(mask & viable) for _, mask in levels)
        choices = None
        for candidate in itertools.islice(priority, 4):
            options = undominated(obstruct(candidate), selected, budget)
            if not options:
                return None
            if choices is None or len(options) < len(choices):
                choices = options
        assert choices is not None
        for mask in choices:
            assert mask != selected
            remaining = filter_mask(mask, alive, pairs, selected)
            witness = search(mask, remaining, budget, seen)
            if witness is not None:
                return witness
        return None

    for budget in range(lower, popcount(best)):
        try:
            witness = search(0, all_schedules, budget, set())
        except TimeoutError:
            break
        if witness is not None:
            best = witness
            break
        known_lower += 1
    return best, lower, known_lower, uniform_size, calls


def literal_survivors(cribs, wire, menu, size, lengths):
    selected_cribs = [row[:used] for row, used in zip(cribs, lengths)]
    selected_wire = [row[:used] for row, used in zip(wire, lengths)]
    return [
        i for i, schedule in enumerate(menu)
        if oracle.scan(selected_cribs, selected_wire, schedule, size)[0] is None
    ]


def toy_audit(began):
    size, n = 5, 3
    menu = oracle.menu(size, n)
    enumerated = 0
    for seed in range(122900, 122924):
        rng = random.Random(seed)
        deck = rng.sample(range(size), size)
        true_action = rng.choice(menu)
        head = [rng.randrange(n) for _ in range(2)]
        cribs = [head + [p, rng.randrange(n)] for p in range(n)]
        wire = [oracle.trace(crib, deck, true_action)[0] for crib in cribs]
        trie = Trie(cribs, wire)
        pair_rows, closures, _ = rejection_masks(trie, size, menu, began)
        ground = literal_survivors(cribs, wire, menu, size, [4, 4, 4])
        target = sum(1 << i for i in ground)
        best, _, lower, _, _ = solve(trie, pair_rows, closures, target, len(menu))
        brute = trie.full
        for mask in range(trie.full + 1):
            if not trie.is_closed(mask):
                continue
            found = literal_survivors(cribs, wire, menu, size, trie.lengths(mask))
            stored = filter_mask(mask, (1 << len(menu)) - 1, pair_rows)
            assert set(members(stored)) == set(found)
            if found == ground and popcount(mask) < popcount(brute):
                brute = mask
            enumerated += 1
        assert popcount(best) == lower == popcount(brute)
    return enumerated


def main():
    began, wall = time.process_time(), time.monotonic()
    parents = load(BULK / "forcing/prefix.sealed.json.gz")
    menus = {inventory: verified_menu(inventory) for inventory in model.SEEDS}
    records = []
    for packet in parents:
        if time.process_time() - began >= CAP:
            raise TimeoutError("Minimum-prefix aggregate budget exhausted")
        menu = menus[packet["inventory"]]
        cribs, wire = packet["cribs"], packet["prefix_cipher"]
        trie = Trie(cribs, wire)
        pairs, closures, digest = rejection_masks(trie, model.SIZE, menu, began)
        goal = sorted(menu.index(tuple(candidate["schedule"])) for candidate in packet["candidates"])
        target = sum(1 << i for i in goal)
        assert filter_mask(trie.full, (1 << len(menu)) - 1, pairs) == target
        opt_time = time.process_time()
        witness, pair_lower, lower, uniform, attempts = solve(trie, pairs, closures, target, len(menu))
        opt_time = time.process_time() - opt_time
        lengths = trie.lengths(witness)
        assert trie.is_closed(witness)
        assert literal_survivors(cribs, wire, menu, model.SIZE, lengths) == goal
        assert popcount(witness) >= lower >= pair_lower
        record = {
            "seed": packet["seed"], "cohort": packet["cohort"], "whole_crib_distinct": len(trie.nodes),
            "uniform_upper": uniform, "pair_lower": pair_lower, "lower": lower, "upper": popcount(witness),
            "exact": lower == popcount(witness), "prefix_lengths": lengths,
            "optimization_cpu_seconds": opt_time, "search_calls": attempts,
            "comparison_pairs": sum(map(len, pairs)), "closure_groups": len(closures), "pair_sha256": digest,
        }
        records.append(record)
        print(packet["seed"], lower, popcount(witness), lengths, f"{opt_time:.3f}s optimize", flush=True)
    toys = toy_audit(began)
    save(ROOT / "results/work/W122/minimum_prefix.json", {
        "packets": records, "toy_ancestor_closed_subsets": toys,
        "cpu_seconds": time.process_time() - began, "wall_seconds": time.monotonic() - wall,
        "code": file_pin(ROOT / "scripts/work/W122/minimum_prefix.py"),
    })


if __name__ == "__main__":
    main()
