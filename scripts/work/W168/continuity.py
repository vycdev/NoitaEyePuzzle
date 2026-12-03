"""Find a common ordered chart on unaligned holdouts without a text prior."""

import itertools
from collections import defaultdict

from common import LABELS, WIDTHS
from replay import cycle_tags


def all_banks(fixed, unused, width):
    missing = width - len(fixed)
    for extra in itertools.combinations(unused, missing):
        yield from itertools.permutations(fixed + extra)


def bank_prefix(bank, indices, free_start=False):
    """Check a full ordered round robin by occurrence number and physical order."""
    width = len(bank)
    for body in indices:
        columns = [body[glyph] for glyph in bank]
        if free_start:
            start = min((i for i, column in enumerate(columns) if column),
                        key=lambda i: columns[i][0], default=0)
            columns = columns[start:] + columns[:start]
        total = sum(map(len, columns))
        rounds, tail = divmod(total, width)
        if any(len(column) != rounds + (tag < tail) for tag, column in enumerate(columns)):
            return False
        previous = -1
        for row in itertools.zip_longest(*columns):
            for position in row:
                if position is not None:
                    if position <= previous:
                        return False
                    previous = position
    return True


def literal_bank(bank, bodies, free_start=False):
    ordinary = set(bank)
    if free_start:
        for body in bodies:
            projection = [glyph for glyph in body if glyph in ordinary]
            if projection:
                phase = bank.index(projection[0])
                if any(glyph != bank[(index + phase) % len(bank)] for index, glyph in enumerate(projection)):
                    return False
        return True
    return all(all(glyph == expected for glyph, expected in zip(
        (glyph for glyph in body if glyph in ordinary), itertools.cycle(bank)))
        for body in bodies)


def holdout_indices(bodies, labels):
    output = []
    for body in bodies:
        index = {glyph: [] for glyph in labels}
        for position, glyph in enumerate(body):
            index[glyph].append(position)
        output.append(index)
    return output


def bank_mask(bank):
    return sum(1 << glyph for glyph in bank)


def mandatory_clauses(bodies):
    return set(
        itertools.chain(
            (1 << body[i] for body in bodies for i in (0, -1)),
            ((1 << left) | (1 << right) for body in bodies for left, right in zip(body, body[1:])),
        )
    )


def mask_cover(domains, clauses, budget):
    def visit(remaining, used):
        budget.visit()
        if not remaining:
            return {} if all(used & clause for clause in clauses) else None
        pool = {}
        union = used
        for char, entries in remaining.items():
            left = [(mask, bank) for mask, bank in entries if not (mask & used)]
            if not left:
                return None
            for mask, _ in left:
                union |= mask
            pool[char] = left
        if any(not union & clause for clause in clauses):
            return None
        char = min(pool, key=lambda key: len(pool[key]))
        choices = pool.pop(char)
        for mask, bank in choices:
            tail = visit(pool, used | mask)
            if tail is not None:
                return {char: bank, **tail}
        return None

    encoded = {char: [(bank_mask(bank), bank) for bank in values] for char, values in domains.items()}
    return visit(encoded, 0)


def forward_continuity(paths, bodies, budget, widths=WIDTHS, labels=LABELS, free_start=False):
    indices = holdout_indices(bodies, labels)
    clauses = mandatory_clauses(bodies)
    prefix_cache = {}
    checked = 0
    for path in paths:
        budget.visit()
        roles = dict(path["roles"])
        next_label = dict(path["successors"])
        by_char = defaultdict(list)
        for glyph, role in roles.items():
            if role is not None:
                by_char[role].append(glyph)
        unused = tuple(sorted(set(labels) - roles.keys()))
        domains = {}
        for char in sorted(widths, key=lambda char: (widths[char] - len(by_char[char]), char)):
            fixed = tuple(sorted(by_char[char]))
            choices = []
            for bank in all_banks(fixed, unused, widths[char]):
                budget.visit()
                constraint = dict(zip(bank, bank[1:] + bank[:1]))
                if any(constraint[label] != next_label[label] for label in fixed if label in next_label):
                    continue
                if bank not in prefix_cache:
                    prefix_cache[bank] = bank_prefix(bank, indices, free_start)
                if prefix_cache[bank]:
                    choices.append(bank)
            if not choices:
                break
            domains[char] = choices
        else:
            chart = mask_cover(domains, clauses, budget)
            if chart is not None:
                return {"possible": True, "chart": chart, "drops": path["drops"], "paths_checked": checked + 1}
        checked += 1
    return {"possible": False, "chart": None, "drops": None, "paths_checked": checked}


def literal_geometry(ordinary, bodies):
    for body in bodies:
        if body[0] not in ordinary or body[-1] not in ordinary:
            return False
        if any(left not in ordinary and right not in ordinary for left, right in zip(body, body[1:])):
            return False
    return True


def literal_cover(domains, bodies, budget):
    def choose(unassigned, occupied):
        budget.visit()
        if not unassigned:
            return {} if literal_geometry(occupied, bodies) else None
        char = min(unassigned, key=lambda letter: len(unassigned[letter]))
        candidates = unassigned[char]
        remaining = {other: banks for other, banks in unassigned.items() if other != char}
        for bank in candidates:
            occupied_bank = set(bank)
            if occupied & occupied_bank:
                continue
            advance = {other: [value for value in options if occupied_bank.isdisjoint(value)]
                       for other, options in remaining.items()}
            if all(advance.values()):
                witness = choose(advance, occupied | occupied_bank)
                if witness is not None:
                    witness[char] = bank
                    return witness
        return None

    return choose(domains, set())


def reverse_continuity(paths, bodies, budget, widths=WIDTHS, labels=LABELS, free_start=False):
    bank_cache = {}
    checked = 0
    for path in paths:
        budget.visit()
        roles = dict(path["ordinary"])
        by_char = defaultdict(list)
        for glyph, char in roles.items():
            by_char[char].append(glyph)
        unused = sorted(set(labels).difference(roles, path["reserved"]))
        domains = {}
        for char in sorted(widths, key=lambda char: (widths[char] - len(by_char[char]), char)):
            width = widths[char]
            known = sorted(by_char[char])
            clusters = [dict(cluster) for cluster in path["history"].get(char, [])]
            choices = []
            for fill in itertools.combinations(unused, width - len(known)):
                for bank in itertools.permutations(list(fill) + known):
                    budget.visit()
                    slots = {glyph: rank for rank, glyph in enumerate(bank)}
                    if any(len({(slots[glyph] - phase) % width for glyph, phase in cluster.items()}) != 1
                           for cluster in clusters):
                        continue
                    if bank not in bank_cache:
                        bank_cache[bank] = literal_bank(bank, bodies, free_start)
                    if bank_cache[bank]:
                        choices.append(bank)
            if not choices:
                break
            domains[char] = choices
        else:
            chart = literal_cover(domains, bodies, budget)
            if chart is not None:
                return {"possible": True, "chart": chart, "drops": path["drops"], "paths_checked": checked + 1}
        checked += 1
    return {"possible": False, "chart": None, "drops": None, "paths_checked": checked}


def replay_chart(chart, drops, cribs, bodies, widths=WIDTHS, labels=LABELS, free_start=False):
    assert {char: len(bank) for char, bank in chart.items()} == widths
    by_glyph = {glyph: (char, slot) for char, bank in chart.items() for slot, glyph in enumerate(bank)}
    assert len(by_glyph) == sum(widths.values()) and set(by_glyph) <= set(labels)
    for crib, skipped in zip(cribs, drops):
        glyphs = crib["glyphs"]
        mute_positions = [index for index, glyph in enumerate(glyphs) if glyph not in by_glyph]
        assert mute_positions == skipped
        assert literal_geometry(set(by_glyph), [glyphs])
        phases = defaultdict(set)
        for (char, relative), glyph in zip(cycle_tags(crib["text"], widths),
                                           (glyph for glyph in glyphs if glyph in by_glyph)):
            assigned_char, rank = by_glyph[glyph]
            assert char == assigned_char
            phases[char].add((rank - relative) % widths[char])
        assert all(len(options) == 1 for options in phases.values())
    output = []
    for body in bodies:
        assert literal_geometry(set(by_glyph), [body])
        masks = {index: glyph for index, glyph in enumerate(body) if glyph not in by_glyph}
        text = [by_glyph[glyph][0] for glyph in body if glyph in by_glyph]
        rings = {letter: itertools.cycle(bank) for letter, bank in chart.items()}
        if free_start:
            starting_slot = {}
            for glyph in body:
                if glyph in by_glyph:
                    char, slot = by_glyph[glyph]
                    starting_slot.setdefault(char, slot)
            for char, slot in starting_slot.items():
                for _ in range(slot):
                    next(rings[char])
        ordinary = iter(next(rings[char]) for char in text)
        encoded = [masks[index] if index in masks else next(ordinary) for index in range(len(body))]
        assert encoded == body
        assert next(ordinary, None) is None
        output.append("".join(text))
    return output
