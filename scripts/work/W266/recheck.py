"""Recheck edit exclusions with graph walks and explicit mod-three rows."""

import time
from collections import Counter, defaultdict
from itertools import combinations

from literal import witness
from setup_w266 import (BOUNDARY, CAPS, RANK, RESULTS, SITES, SOURCE_WIDTH, WORK,
                        crib_offsets, load, no_doubles, record, save, utc)


def coordinates(length, center, script):
    order = [(i, None) for i in range(length)]
    for site, kind in reversed(script):
        cell = center + site
        replacement = (None, (site, kind))
        if kind == "insertion":
            order.insert(cell, replacement)
        elif kind == "deletion":
            del order[cell]
        else:
            order[cell] = replacement
    return order


def components(vertices, links):
    edges = defaultdict(list)
    for x, y in links:
        edges[x].append(y)
        edges[y].append(x)
    owners, groups = {}, []
    for first in sorted(vertices):
        if first in owners:
            continue
        queue, members = [first], []
        while queue:
            node = queue.pop()
            if node not in owners:
                owners[node] = len(groups)
                members.append(node)
                queue.extend(edges[node])
        groups.append(members)
    return owners, groups


def eliminate(rows, size):
    """Reduce augmented rows by Gauss-Jordan elimination."""
    rows = [list(row) for row in rows]
    location = 0
    pivots = []
    for col in range(size):
        pivot = next((i for i in range(location, len(rows)) if rows[i][col]), None)
        if pivot is None:
            continue
        rows[pivot], rows[location] = rows[location], rows[pivot]
        positive = [(v * rows[location][col]) % 3 for v in rows[location]]
        rows[location] = positive
        for i, row in enumerate(rows):
            if i != location and row[col]:
                rows[i] = [(x - row[col] * y) % 3 for x, y in zip(row, positive)]
        pivots.append(col)
        location += 1
    inconsistent = any(row[-1] for row in rows[location:])
    return None if inconsistent else list(zip(pivots, rows[:location]))


def phase_possible(equations, prohibitions, size, deadline, leaf=None):
    reduced = eliminate(equations, size)
    if reduced is None:
        return False, 0
    restrictions = set()
    for expr in prohibitions:
        form = list(expr) + [0]
        for j, row in reduced:
            if form[j]:
                form = [(x - form[j] * y) % 3 for x, y in zip(form, row)]
        active = tuple((index, c) for index, c in enumerate(form[:-1]) if c)
        if not active and form[-1] == 0:
            return False, 0
        if active:
            restrictions.add((active, (-form[-1]) % 3))
    restrictions = tuple(sorted(restrictions))
    counts = Counter(index for row, _ in restrictions for index, _ in row)
    variables = [i for i, _ in counts.most_common()]
    if leaf is not None:
        pivot_columns = {i for i, _ in reduced}
        variables += [i for i in range(size) if i not in pivot_columns and i not in counts]
    position = {i: p for p, i in enumerate(variables)}
    last = [[] for _ in variables]
    for row, offset in restrictions:
        ready = max(position[i] for i, _ in row)
        last[ready].append((tuple((position[i], coeff) for i, coeff in row), offset))
    choices = [0] * len(variables)
    visited = 0

    def search(depth):
        nonlocal visited
        visited += 1
        if time.process_time() >= deadline:
            return None
        if depth == len(variables):
            if leaf is None:
                return True
            residues = [0] * size
            for i, digit in zip(variables, choices):
                residues[i] = digit
            for i, row in reduced:
                residues[i] = (row[-1] - sum(row[j] * residues[j] for j in variables)) % 3
            return leaf(residues)
        for digit in range(3):
            choices[depth] = digit
            if all((base + sum(choices[i] * c for i, c in row)) % 3
                   for row, base in last[depth]):
                result = search(depth + 1)
                if result is not False:
                    return result
        return False

    return search(0), visited


def distinct_names(alphabet, pinned, groups, domains, clean, effects, rank, phase, deadline):
    """Solve exact name feasibility by explicit domains and forward matching."""
    size = len(groups)
    masks = [0] * size
    owner = {}
    for g, cluster in enumerate(groups):
        for tag in cluster:
            owner[tag] = g
            for side in domains[tag]:
                masks[g] |= 1 << (3 * side + phase[tag])
    neighbors = [set() for _ in masks]
    for i, j in combinations(range(size), 2):
        if masks[i] & masks[j]:
            neighbors[i].add(j)
            neighbors[j].add(i)
    for x, y in zip(clean, clean[1:]):
        if phase[x] == phase[y]:
            i, j = owner[x], owner[y]
            if i == j:
                return False
            neighbors[i].add(j)
            neighbors[j].add(i)

    slots = [set(ch for ch in alphabet if RANK[ch] % 3 == rank[g]) for g in range(size)]
    for g, ch in pinned.items():
        slots[g].intersection_update({ch})
    # A clause prohibits the equal-letter result across all listed pairs.
    def search(remaining, domains):
        if time.process_time() >= deadline:
            return None
        if any(not domain for domain in domains):
            return False
        for clause in effects:
            if all(len(domains[i]) == 1 and domains[i] == domains[j] for i, j in clause):
                return False
        if not remaining:
            return True
        i = min(remaining, key=lambda g: (len(domains[g]), -len(neighbors[g]), g))
        for letter in sorted(domains[i]):
            child = domains.copy()
            child[i] = {letter}
            for j in neighbors[i]:
                child[j] = domains[j] - {letter}
            result = search(remaining - {i}, child)
            if result is not False:
                return result
        return False

    return search(set(range(size)), slots)

def relation(packet, count, script, deadline, length=SOURCE_WIDTH, center=BOUNDARY,
             sites=SITES, names=False):
    """Independent necessary conditions for all exclusion statuses used by a call."""
    a, b = [[(side, glyph) for glyph in row]
            for side, row in enumerate(packet["registered"][:2])]
    c = [(1, glyph) for glyph in packet["registered"][2]] if count == 3 else list(a)
    links = list(zip(a, c)) if count == 3 else []
    letter_links = []
    plan = coordinates(length, center, script)
    if len(plan) < len(b):
        return "short_model", 0
    known_origins = [-2, -1] + [i for i, _ in plan]
    for b_coord, b_tag in enumerate(b):
        source, _ = plan[b_coord]
        if source is None:
            continue
        same_history = known_origins[b_coord:b_coord + 2] == [source - 2, source - 1]
        if source >= len(c):
            assert source == len(c) and same_history
            c.append(b_tag)
        edge = b_tag, c[source]
        if same_history:
            links.append(edge)
        else:
            letter_links.append(edge)
    tag_of, tags = components(set(a + b + c), links)
    domains = [{leg for leg, _ in group} for group in tags]
    if any(len(side) != len(group) for side, group in zip(domains, tags)):
        return "chart_conflict", 0
    source_tags, target_tags = [[tag_of[g] for g in row] for row in (c, b)]
    if not no_doubles(source_tags):
        return "implied_double", 0
    group_of, groups = components(range(len(tags)), [(tag_of[x], tag_of[y]) for x, y in letter_links])
    if any(sum(side in domains[g] for g in row) > 3 for row in groups for side in range(2)):
        return "too_many_distinct_tags", 0
    letter_at = {}
    for run, offset in zip((a, b, c), crib_offsets(packet, count)):
        for i, letter in enumerate(packet["word"], offset):
            name = group_of[tag_of[run[i]]]
            if name in letter_at and letter_at[name] != letter:
                return "crib_letter_conflict", 0
            letter_at[name] = letter
    source_names = [group_of[x] for x in source_tags]
    target_names = [group_of[x] for x in target_tags]
    effects = []
    for j, (_, edit) in enumerate(plan[:len(b)]):
        if edit is not None and edit[1] == "substitution":
            left, right = source_names[center + edit[0]], target_names[j]
            if left == right:
                return "required_letter_change_impossible", 0
            effects.append(((left, right),))
    if len(script) == 2:
        for unit in [()] + [((site, k),) for site in sites
                            for k in ("substitution", "insertion", "deletion")]:
            alternative = coordinates(length, center, unit)
            if len(alternative) != len(plan):
                continue
            different = tuple((source_names[i], target_names[j])
                              for j, (i, _) in enumerate(alternative[:len(b)])
                              if i is not None and source_names[i] != target_names[j])
            if not different:
                return "required_letter_change_impossible", 0
            effects.append(different)

    size = len(groups)
    examples, equations = {}, []
    for glyphs in (source_tags, target_tags):
        histories = [None, None] + [group_of[x] for x in glyphs]
        for i, tag in enumerate(glyphs):
            phase = [0] * size
            older, last = histories[i:i + 2]
            if older is not None:
                phase[older] -= 1
            if last is not None:
                phase[last] += 1
            previous = examples.setdefault(tag, phase)
            if phase != previous:
                equations.append([*(int(x - y) % 3 for x, y in zip(phase, previous)), 0])
    for g, char in letter_at.items():
        equations.append([*(int(i == g) for i in range(size)), RANK[char] % 3])
    different_phases = [[(x - y) % 3 for x, y in zip(examples[a], examples[b])]
                        for row in groups for a, b in combinations(row, 2) if domains[a] & domains[b]]
    phase_seen = False

    def name_feasible(residues):
        nonlocal phase_seen
        phase_seen = True
        phase = {tag: sum(v * r for v, r in zip(expr, residues)) % 3
                 for tag, expr in examples.items()}
        return distinct_names(packet["alphabet"], letter_at, groups, domains, source_tags,
                              effects, residues, phase, deadline)

    works, nodes = phase_possible(equations, different_phases, size, deadline,
                                  name_feasible if names else None)
    if works is None:
        return "capped", nodes
    if works:
        return "possible", nodes
    return ("letter_exhausted" if phase_seen else "phase_inconsistent"), nodes


def main():
    start, clock = utc(), time.perf_counter()
    seal = load(RESULTS / "seal.json")
    assert seal["packets"] == record(WORK / "packets.json")
    assert seal["decisions"] == record(WORK / "decisions.json")
    packets, calls = (load(WORK / f"{name}.json") for name in ("packets", "decisions"))
    totals = Counter()
    for ident, packet in packets.items():
        row = calls[ident]
        deadline = time.process_time() + 10
        for stage, count, field in (("two", 2, "two_call"), ("three", 3, "call")):
            if not row[field]:
                continue
            totals["exact_" + stage] += 1
            for fit in row[stage]:
                if fit["status"] == "viable":
                    totals["replayed_cells"] += witness(packet, fit["witness"], count,
                                                        SOURCE_WIDTH, BOUNDARY, SITES)
                else:
                    assert fit["status"] not in CAPS
                    path = tuple(tuple(edit) for edit in fit["script"])
                    result, nodes = relation(packet, count, path, deadline)
                    assert result == fit["status"], (ident, stage, path, fit["status"], result)
                    totals["reason_" + result] += 1
                    totals["search_nodes"] += nodes
                totals["checked"] += 1
    receipt = {"checks": dict(totals), "start_utc": start, "end_utc": utc(),
               "seconds": time.perf_counter() - clock}
    save(RESULTS / "independent_certificates.json", receipt)
    print(receipt)


if __name__ == "__main__":
    main()
