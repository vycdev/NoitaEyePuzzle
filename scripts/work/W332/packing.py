"""Solve the residual chart by packing independently variable field sets."""

import itertools
import time
from collections import defaultdict
from functools import lru_cache

from replay import Equations, equals


def factors(forms, fixed):
    variables = {}
    for form in forms.values():
        present = {i for i, value in enumerate(form[:-1]) if value}
        if not present:
            continue
        merged = set().union(present, *(variables.get(i, ()) for i in present))
        for i in merged:
            variables[i] = merged
    blocks = defaultdict(dict)
    for label, form in forms.items():
        variable = next((i for i, value in enumerate(form[:-1]) if value), None)
        if variable is None:
            fixed[label] = form[-1]
        else:
            blocks[tuple(sorted(variables[variable]))][label] = form
    return blocks


def placements(p, variables, forms, occupied, deadline, max_trials):
    """Enumerate this factor while checking cells as soon as they are fixed."""
    at_depth = defaultdict(list)
    position = {variable: j for j, variable in enumerate(variables)}
    for label, form in forms.items():
        dependencies = tuple((position[i], form[i]) for i in variables if form[i])
        at_depth[dependencies[-1][0]].append((label, form[-1], dependencies))
    result = {}
    values = [0] * len(variables)
    trials = 0

    def assign(depth, mask):
        nonlocal trials
        if depth == len(variables):
            result.setdefault(mask ^ occupied, tuple(values))
            return
        for value in range(p):
            trials += 1
            if trials > max_trials or (trials % 128 == 0 and time.process_time() >= deadline):
                raise TimeoutError
            values[depth] = value
            next_mask = mask
            for _, constant, terms in at_depth[depth]:
                residue = (constant + sum(values[j] * scale for j, scale in terms)) % p
                bit = 1 << residue
                if bit & next_mask:
                    break
                next_mask |= bit
            else:
                assign(depth + 1, next_mask)

    assign(0, occupied)
    return result, trials


def disjoint_cover(p, domains, occupied, must_cover, deadline):
    nodes = 0

    @lru_cache(maxsize=16384)
    def visit(remaining, used):
        nonlocal nodes
        nodes += 1
        if nodes % 32 == 1 and time.process_time() >= deadline:
            raise TimeoutError
        if not remaining:
            return ()
        best = None
        alternatives = defaultdict(list)
        for profile in remaining:
            choices = [(profile, mask) for mask in domains[profile] if not (mask & used)]
            if not choices:
                return None
            if best is None or len(choices) < len(best):
                best = choices
            if must_cover:
                for choice in choices:
                    mask = choice[1]
                    while mask:
                        bit = mask & -mask
                        alternatives[bit].append(choice)
                        mask ^= bit
        if must_cover:
            for x in range(p):
                bit = 1 << x
                if not (bit & used) and len(alternatives[bit]) < len(best):
                    best = alternatives[bit]
        for profile, mask in best:
            tail = visit(tuple(i for i in remaining if i != profile), used | mask)
            if tail is not None:
                return ((profile, mask), *tail)
        return None

    found = visit(tuple(range(len(domains))), occupied)
    return found, nodes


def solve_forms(p, forms, deadline, max_trials):
    representatives = {}
    for label, form in forms.items():
        if form in representatives:
            return "collision", [representatives[form], label]
        representatives[form] = label
    fixed = {}
    blocks = factors(forms, fixed)
    occupied = sum(1 << x for x in fixed.values())
    domains = []
    ordered = sorted(blocks, key=lambda group: (len(group), -len(blocks[group]), group))
    trial_counts = []
    for group in ordered:
        domain, trials = placements(p, group, blocks[group], occupied, deadline, max_trials)
        domains.append(domain)
        trial_counts.append(trials)
        if not domain:
            return "packing", {"groups": [list(group) for group in ordered],
                               "domain_sizes": list(map(len, domains)), "empty": len(domains) - 1}
    found, nodes = disjoint_cover(p, domains, occupied, len(forms) == p, deadline)
    info = {"groups": [list(group) for group in ordered], "domain_sizes": list(map(len, domains)),
            "trials": trial_counts, "cover_nodes": nodes}
    if found is None:
        return "packing", info
    values = {}
    for slot, mask in found:
        values.update(zip(ordered[slot], domains[slot][mask]))
    coordinates = {label: (form[-1] + sum(scale * values[i] for i, scale in enumerate(form[:-1])
                                         if scale)) % p for label, form in forms.items()}
    return "witness", (coordinates, info)


def solve_slope(forest, slopes, deadline, max_trials):
    system, chart = forest.system(slopes)
    if not system.consistent:
        return "inconsistent", None
    forms = {label: system.reduce(chart[label]) for label in forest.labels}
    return solve_forms(forest.p, forms, deadline, max_trials)


def direct_equations(forest, maps, slopes, anchors=True):
    p = forest.p
    labels = {label: i for i, label in enumerate(forest.labels)}
    rhs = len(labels) + len(slopes)
    system = Equations(p, rhs)
    for slot, (arrows, slope) in enumerate(zip(maps.values(), slopes)):
        for x, y in arrows.items():
            row = [0] * (rhs + 1)
            row[labels[y]] += 1
            row[labels[x]] -= slope
            row[len(labels) + slot] -= 1
            system.add(row)
    if anchors:
        for value, label in enumerate(forest.labels[:2]):
            row = [0] * (rhs + 1)
            row[labels[label]] = 1
            system.add(equals(row, value))
    return labels, system


def replay_rejection(forest, maps, slopes, kind, proof, deadline):
    labels, direct = direct_equations(forest, maps, slopes)
    if kind == "inconsistent":
        assert not direct.consistent
        return
    assert direct.consistent
    if kind == "collision":
        left, right = proof
        assert left != right
        row = [0] * (len(direct.pivots) + 1)
        row[labels[left]] = 1
        row[labels[right]] = -1
        assert not any(direct.reduce(row))
        return
    assert kind == "packing"
    symbolic, chart = forest.system(slopes)
    assert symbolic.consistent
    forms = {label: symbolic.reduce(chart[label]) for label in forest.labels}
    symbols = [len(labels) + i for i in range(len(slopes))]
    symbols.extend(labels[root] for root in forest.roots)
    for label, form in forms.items():
        row = [0] * (len(direct.pivots) + 1)
        row[labels[label]] = 1
        for col, scale in zip(symbols, form[:-1]):
            row[col] -= scale
        row[-1] = -form[-1]
        assert not any(direct.reduce(row))
    assert not plain_placement_oracle(forest.p, forms, proof["groups"], deadline)


def plain_placement_oracle(p, forms, groups, deadline):
    """Independent literal mask construction and a fixed group-order cover."""
    present = {i for row in forms.values() for i, value in enumerate(row[:-1]) if value}
    listed = [i for group in groups for i in group]
    assert len(set(listed)) == len(listed) and set(listed) == present
    rows = {group: [] for group in range(len(groups))}
    group_for = {v: i for i, group in enumerate(groups) for v in group}
    constants = set()
    for form in forms.values():
        row_variables = [i for i, a in enumerate(form[:-1]) if a]
        if not row_variables:
            if form[-1] in constants:
                return False
            constants.add(form[-1])
            continue
        slots = {group_for[v] for v in row_variables}
        assert len(slots) == 1
        (slot,) = slots
        rows[slot].append((form[-1], [form[v] for v in groups[slot]]))
    domains = []
    for slot, group in enumerate(groups):
        values = set()
        for i, parameters in enumerate(itertools.product(range(p), repeat=len(group))):
            if i % 128 == 0 and time.process_time() >= deadline:
                raise TimeoutError
            targets = {(constant + sum(a * b for a, b in zip(coefficients, parameters))) % p
                       for constant, coefficients in rows[slot]}
            if len(targets) == len(rows[slot]) and not (constants & targets):
                values.add(frozenset(targets))
        if not values:
            return False
        domains.append(values)
    domains.sort(key=len)

    def place(slot, occupied):
        if time.process_time() >= deadline:
            raise TimeoutError
        if slot == len(domains):
            return True
        return any(place(slot + 1, placed | occupied) for placed in domains[slot] if not placed & occupied)

    return place(0, frozenset())
