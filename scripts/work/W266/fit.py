"""Constrain W161's registered model with literal letter bindings."""

import random
import time
from itertools import combinations, product

from setup_w266 import (BOUNDARY, DELTAS, RANK, SEEDS, SITES, SOURCE_WIDTH,
                        chart_rows, no_doubles, scripts, substitute, tagged)
from residue import Basis, COLOR_CAP, VECTOR_CAP, ZERO, base3, subtract, value
from unknown_source import extend_source, finish_chart, merge, origin_schedule, phase_forms


class PinnedSystem:
    """Eliminate equalities and a constant coordinate before testing inequalities."""

    def __init__(self, size, pinned, equal, unequal, deadline):
        self.equal = Basis(equal)
        constant, _ = self.equal.express(pinned)
        self.outputs, self.capped = [], False
        if constant == ZERO:
            self.free_count = 0
            return
        self.constant = Basis([constant])
        self.constant_rhs = [1] if next(iter(self.constant.rows.values())) == constant else [2]
        restricted = [self.constant.express(self.equal.express(form)[0]) for form in unequal]
        residual = [form for form, _ in restricted]
        offsets = [sum(scale * self.constant_rhs[i] for i, scale in expr) % 3
                   for _, expr in restricted]
        self.unequal = Basis(residual)
        checks = {(tuple(self.unequal.express(form)[1]), offset)
                  for form, offset in zip(residual, offsets)}
        self.free = [1 << col for col in range(size)
                     if all(1 << col not in b.rows for b in (self.equal, self.constant, self.unequal))]
        self.free_count = 3 ** len(self.free)
        if ((), 0) in checks:
            return
        checks.discard(((), 1))
        checks.discard(((), 2))
        checks = sorted(checks, key=lambda row: (len(row[0]), row))
        for choices in product(range(3), repeat=len(self.unequal.pivots)):
            if time.process_time() >= deadline:
                self.capped = True
                break
            if all((offset + sum(choices[i] * scale for i, scale in expr)) % 3
                   for expr, offset in checks):
                self.outputs.append(choices)

    @property
    def count(self):
        return len(self.outputs) * self.free_count

    def vector(self, index):
        output, code = divmod(index, self.free_count)
        bits = tuple(sum(pos for pos, digit in zip(self.free, base3(code, len(self.free)))
                         if digit == level) for level in (1, 2))
        bits = self.unequal.complete(bits, self.outputs[output])
        bits = self.constant.complete(bits, self.constant_rhs)
        return self.equal.complete(bits, [0] * len(self.equal.pivots))

    def indices(self, rng):
        if self.count <= VECTOR_CAP:
            yield from range(self.count)
        else:
            seen = set()
            while len(seen) < VECTOR_CAP:
                index = rng.randrange(self.count)
                if index not in seen:
                    seen.add(index)
                    yield index


def register(observed, known, glyph_count, length, center, script):
    a, b = observed[:2]
    c = observed[2] if len(observed) == 3 else None
    # A and B have local namespaces. In ABC, C uses the B namespace.
    a_tags = list(a)
    b_tags = [g + glyph_count for g in b]
    c_tags = [g + glyph_count for g in c] if c is not None else a_tags.copy()
    origins, events = origin_schedule(length, center, script)
    if len(origins) < len(b):
        return None, "short_model"
    stable = list(zip(a_tags, c_tags)) if c is not None else []
    letter_links = []
    histories = [-2, -1] + origins
    for j, i in enumerate(origins[:len(b)]):
        if i is None:
            continue
        steady = histories[j:j + 2] == [i - 2, i - 1]
        if i == len(c_tags) and steady:
            c_tags.append(b_tags[j])
        if i >= len(c_tags):
            raise AssertionError("observation endpoint falls inside edited history")
        (stable if steady else letter_links).append((c_tags[i], b_tags[j]))
    refs, type_rows = merge(set(a_tags + b_tags + c_tags), stable)
    sides = [set(node // glyph_count for node in group) for group in type_rows]
    if any(len(side_set) != len(group) for side_set, group in zip(sides, type_rows)):
        return None, "chart_conflict"
    clean = [refs[g] for g in c_tags]
    changed = [refs[g] for g in b_tags]
    if not no_doubles(clean):
        return None, "implied_double"
    groups, rows = merge(set(refs.values()), [(refs[x], refs[y]) for x, y in letter_links])
    if any(sum(side in sides[ref] for ref in row) > 3 for row in rows for side in range(2)):
        return None, "too_many_distinct_tags"

    pins = {}
    for tagged_run, (at, word) in zip((a_tags, b_tags, c_tags), known):
        if at < 0 or at + len(word) > len(tagged_run):
            return None, "crib_out_of_view"
        for glyph, letter in zip(tagged_run[at:at + len(word)], word):
            group = groups[refs[glyph]]
            if pins.setdefault(group, letter) != letter:
                return None, "crib_letter_conflict"
    return (events, refs, sides, clean, changed, groups, rows, pins), None


def edit_clauses(events, script, clean, changed, groups, length, center, sites):
    clauses = [((groups[changed[j]], groups[clean[center + site]]),)
               for site, kind, j in events if kind == "substitution"]
    if len(script) == 2:
        delta = sum(DELTAS[k] for _, k in script)
        for lower in scripts(sites):
            if len(lower) > 1:
                break
            if sum(DELTAS[k] for _, k in lower) != delta:
                continue
            origins, _ = origin_schedule(length, center, lower)
            clauses.append(tuple((groups[changed[j]], groups[clean[i]])
                                 for j, i in enumerate(origins[:len(changed)]) if i is not None))
    return sorted({tuple(sorted({tuple(sorted(pair)) for pair in clause if pair[0] != pair[1]}))
                   for clause in clauses})


def assign_names(ranks, masks, slots, pins, clauses, deadline, witness, symmetric):
    """Test rank-respecting names while keeping each chart one-to-one."""
    assigned = [None] * len(ranks)
    used = {letter: 0 for bucket in slots for letter in bucket}
    for group, letter in pins.items():
        mask = masks[group]
        if used[letter] & mask:
            return None, False
        assigned[group] = letter
        used[letter] |= mask

    incident = [[] for _ in ranks]
    for clause in clauses:
        if all(assigned[left] is not None and assigned[left] == assigned[right]
               for left, right in clause):
            return None, False
        for group in {index for pair in clause for index in pair}:
            incident[group].append(clause)
    order = sorted((i for i in range(len(ranks)) if i not in pins),
                   key=lambda i: (-bool(incident[i]), -bin(masks[i]).count("1"),
                                  -len(incident[i]), i))
    attempts, capped = 0, False

    def visit(depth):
        nonlocal attempts, capped
        attempts += 1
        if attempts > COLOR_CAP or time.process_time() >= deadline:
            capped = True
            return None
        if depth == len(order):
            return witness(assigned)
        g = order[depth]
        mask = masks[g]
        tried = set()
        for letter in slots[ranks[g]]:
            previous = used[letter]
            if previous & mask or (symmetric and
                                   (not incident[g] or previous == 0) and previous in tried):
                continue
            tried.add(previous)
            assigned[g] = letter
            used[letter] |= mask
            valid = all(not all(assigned[i] is not None and assigned[i] == assigned[j]
                                for i, j in clause) for clause in incident[g])
            if valid:
                result = visit(depth + 1)
                if result is not None:
                    return result
            assigned[g] = None
            used[letter] = previous
            if capped:
                break
        return None

    result = visit(0)
    return result, capped


def materialize(observed, geometry, phases, assignment, alphabet, length, center):
    events, refs, _, clean, changed, group, _, _ = geometry
    a, b = observed[:2]
    c = observed[2] if len(observed) == 3 else []
    label_count = 3 * len(alphabet)
    resolved = {ref: (assignment[group[ref]], p) for ref, p in phases.items()}
    text = extend_source("".join(resolved[k][0] for k in clean), alphabet, length)
    edits = [(site, kind, None if kind == "deletion" else resolved[changed[j]][0])
             for site, kind, j in events]
    edited = text
    for edit in reversed(edits):
        edited = substitute(edited, edit, center)
    # A and B/C are distinct complete charts. If a completion coincides, a
    # swap of two unused slots makes it independent without changing this fit.
    a_chart, free_a = finish_chart({resolved[refs[g]]: g for g in a}, alphabet)
    shared, free_shared = finish_chart({resolved[refs[g + label_count]]: g
                                        for g in b + c}, alphabet)
    if a_chart == shared:
        table, unused = (a_chart, free_a) if len(free_a) >= 2 else (shared, free_shared)
        if len(unused) < 2:
            return None
        x, y = unused[:2]
        table[x], table[y] = table[y], table[x]
    plain_tags, edit_tags = tagged(text), tagged(edited)
    assert no_doubles(plain_tags) and no_doubles(edit_tags)
    assert [a_chart[k] for k in plain_tags][:len(a)] == a
    assert [shared[k] for k in edit_tags][:len(b)] == b
    assert [shared[k] for k in plain_tags][:len(c)] == c
    return {"intact": text, "edited": edited, "edits": edits,
            "a_chart": chart_rows(a_chart), "shared_chart": chart_rows(shared)}


def fit_script(observed, known, alphabet, script, deadline, rng,
               length=SOURCE_WIDTH, center=BOUNDARY, sites=SITES):
    if time.process_time() >= deadline:
        return {"status": "case_budget"}
    geometry, early = register(observed, known, 3 * len(alphabet), length, center, script)
    if early is not None:
        return {"status": early}
    events, _, sides, clean, changed, groups, rows, pins = geometry
    clauses = edit_clauses(events, script, clean, changed, groups, length, center, sites)
    if () in clauses:
        return {"status": "required_letter_change_impossible"}

    forms, equal = phase_forms(clean, changed, groups)
    constant = (1 << len(rows), 0)
    for group, letter in pins.items():
        residue = RANK[letter] % 3
        rhs = (ZERO, constant, constant[::-1])[residue]
        equal.append(subtract((1 << group, 0), rhs))
    unequal = [subtract(forms[x], forms[y]) for row in rows for x, y in combinations(row, 2)
               if sides[x] & sides[y]]
    system = PinnedSystem(len(rows) + 1, constant, equal, unequal, deadline)
    if not system.count:
        return {"status": "phase_budget" if system.capped else "phase_inconsistent"}

    slots = [tuple(x for x in alphabet if RANK[x] % 3 == r) for r in range(3)]
    symmetric = len(set(observed[0])) <= 3 * len(alphabet) - 2
    tried, capped = 0, system.capped
    for i in system.indices(rng):
        if time.process_time() >= deadline:
            break
        tried += 1
        vector = system.vector(i)
        assert value(constant, vector) == 1
        ranks = [1 if vector[0] & (1 << g) else 2 if vector[1] & (1 << g) else 0
                 for g in range(len(rows))]
        tags = {ref: value(form, vector) for ref, form in forms.items()}
        masks = [sum(1 << (3 * s + tags[ref]) for ref in row for s in sides[ref])
                 for row in rows]
        if any(sum(bool(mask & (1 << phase)) for rank, mask in zip(ranks, masks)
                   if rank == residue) > len(slots[residue])
               for residue in range(3) for phase in range(6)):
            continue
        # AB may imply an unobserved A cell from B. It must still avoid an
        # adjacent double even at the boundary between the two chart domains.
        adjacency = [((groups[x], groups[y]),) for x, y in zip(clean, clean[1:])
                     if not (sides[x] & sides[y]) and tags[x] == tags[y]]
        if any(g == h for ((g, h),) in adjacency):
            continue

        def witness(names):
            return materialize(observed, geometry, tags, names, alphabet, length, center)

        found, bounded = assign_names(ranks, masks, slots, pins, clauses + adjacency,
                                      deadline, witness, symmetric)
        capped |= bounded
        if found is not None:
            return {"status": "viable", "witness": found, "vectors_tried": tried,
                    "vectors_total": system.count}
    status = "letter_exhausted" if tried == system.count and not capped else "letter_budget"
    return {"status": status, "vectors_tried": tried, "vectors_total": system.count}


def check_script(observed, known, alphabet, script, deadline, ident,
                 length=SOURCE_WIDTH, center=BOUNDARY, sites=SITES):
    return fit_script(observed, known, alphabet, script, deadline,
                      random.Random(f"{SEEDS['solver']}:{ident}:{script}"), length, center, sites)
