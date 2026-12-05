"""Coordinate-level deletion oracle independent of the W410 cost convolution."""

from collections import defaultdict
from functools import lru_cache
from itertools import combinations


def setup(pairs, template):
    links = defaultdict(set)
    obligations = []
    for pair_index, (left, right) in enumerate(pairs):
        for a, b in zip(left.slot, right.slot):
            links[a].add(b)
            links[b].add(a)
        for leg, block, text in ((0, left, template.splash), (1, right, template.reality)):
            obligations.extend((pair_index, leg, glyph, letter) for glyph, letter in zip(block.text, text))
    representation = {}
    pending = set(links)
    while pending:
        label = pending.pop()
        frontier = {label}
        while frontier:
            current = frontier.pop()
            representation[current] = label
            further = links[current] & pending
            pending.difference_update(further)
            frontier.update(further)
    return obligations, representation


def inspect(active, obligations, representation, slot_forbidden, required, n_pairs):
    taught = [set() for _ in range(n_pairs)]
    readers = [[] for _ in range(n_pairs)]
    by_component = {}
    first_conflict = ()
    while active:
        bit = active & -active
        active ^= bit
        pos = bit.bit_length() - 1
        pair, leg, glyph, name = obligations[pos]
        wire = (glyph, name)
        if leg == 0:
            taught[pair].add(wire)
        else:
            readers[pair].append(wire)
        group = representation.get(glyph, glyph)
        if glyph in representation and name == slot_forbidden:
            first_conflict = (pos,)
        prior_name, prior_pos = by_component.setdefault(group, (name, pos))
        if not first_conflict and prior_name != name:
            first_conflict = (prior_pos, pos)
    if any(sum(wire in head for wire in tail) < required for head, tail in zip(taught, readers)):
        return None
    return first_conflict


def possible(pairs, template, budgets, required=8):
    obligations, representation = setup(pairs, template)

    @lru_cache(None)
    def recurse(active, budget):
        conflict = inspect(active, obligations, representation, template.separator, required, len(pairs))
        if conflict is None:
            return False
        if not conflict:
            return True
        for position in conflict:
            pair = obligations[position][0]
            if budget[pair]:
                after = list(budget)
                after[pair] -= 1
                if recurse(active ^ (1 << position), tuple(after)):
                    return True
        return False

    return recurse((1 << len(obligations)) - 1, tuple(budgets))


def least(left, right, template, limit=4, required=8):
    for budget in range(limit + 1):
        if possible([(left, right)], template, (budget,), required):
            return budget
    return None


def exhaustive_subset(left, right, template, limit, required):
    """Enumerate all discarded coordinate sets for tiny oracle checks."""
    obligations, representation = setup([(left, right)], template)
    for count in range(limit + 1):
        for removed in combinations(range(len(obligations)), count):
            active = (1 << len(obligations)) - 1 - sum(1 << i for i in removed)
            if inspect(active, obligations, representation, template.separator, required, 1) == ():
                return count
    return None
