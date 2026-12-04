"""Find the exact common-clause repairs under disjoint stationary pools."""

from collections import Counter, defaultdict
from itertools import combinations, product
from random import Random
from time import perf_counter

import crib
from scripts.work.W235 import replay
from scripts.work.W221 import audit as physical_audit

CLAUSE_SIZE = 15
DEFAULT_RANGE = range(CLAUSE_SIZE)
ALPHABET = tuple(replay.ALPHABET)
MASKS = tuple(mask for n in range(3) for mask in combinations(DEFAULT_RANGE, n))
SEED = 2352035


def align(source, anchor, body):
    if not 0 <= anchor + source.start <= anchor + source.stop <= len(body):
        return None
    seq = enumerate(source.full[2:], source.start + 2)
    return {r: (letter, body[anchor + r]) for r, letter in seq}


def equalities(legs):
    same = set()
    fixed = defaultdict(list)
    for leg_index, leg in enumerate(legs):
        by_glyph = defaultdict(list)
        for r, (letter, glyph) in leg.items():
            by_glyph[glyph].append((r, letter))
        for glyph, members in by_glyph.items():
            mutable = [r for r, _ in members if r in DEFAULT_RANGE]
            immutable = [(r, letter) for r, letter in members if r not in DEFAULT_RANGE]
            for a, first_letter in immutable:
                for b, second_letter in immutable:
                    if first_letter != second_letter:
                        return None, None, ("fixed_flanks", leg_index, glyph, a, b)
            same.update(combinations(mutable, 2))
            for r in mutable:
                fixed[r].extend((letter, leg_index, r, pos, glyph) for pos, letter in immutable)
    return same, fixed, None


def groups_of(edges):
    neighbors = {r: {r} for r in DEFAULT_RANGE}
    for a, b in edges:
        neighbors[a].add(b)
        neighbors[b].add(a)
    pending = set(neighbors)
    while pending:
        unvisited = {min(pending)}
        group = set()
        while unvisited:
            r = unvisited.pop()
            group.add(r)
            unvisited.update(neighbors[r] - group)
        pending.difference_update(group)
        yield group


def select_repair(clause, legs):
    edges, fixed, failure = equalities(legs)
    if failure:
        return None, failure
    modified = list(clause)
    for group in groups_of(edges):
        requirements = {constraint[0]: constraint for r in group for constraint in fixed[r]}
        if len(requirements) > 1:
            return None, ("contradictory_clauses", sorted(group), list(requirements.values()), sorted(edges))
        counts = Counter(clause[r] for r in group)
        choice = next(iter(requirements)) if requirements else min(counts, key=lambda a: (-counts[a], a))
        for r in group:
            modified[r] = choice
    return "".join(modified), None


def literal(legs, edited, *, chart=False):
    allowed_three = True
    aliases = []
    for leg in legs:
        inverse = {}
        for r, (letter, glyph) in leg.items():
            token = edited[r] if r in DEFAULT_RANGE else letter
            assert inverse.setdefault(glyph, token) == token
        allowed_three &= max(Counter(inverse.values()).values()) <= 3
        if chart:
            aliases.append(inverse)
    return allowed_three, aliases


def mask_search(legs, clause):
    # Compare every same-glyph cell directly, then test the 121 edit masks.
    inequalities = []
    for leg in legs:
        for (i, (a, x)), (j, (b, y)) in combinations(leg.items(), 2):
            if x == y:
                inequalities.append((i, j, a, b))
    for i, j, a, b in inequalities:
        if i not in DEFAULT_RANGE and j not in DEFAULT_RANGE and a != b:
            return set(), set()
    allowed = set()
    capped = set()
    for mask in MASKS:
        slots = set(mask)
        if any(i not in slots and j not in slots and a != b for i, j, a, b in inequalities):
            continue
        domains = {r: set(ALPHABET) for r in mask}
        tied = False
        for i, j, a, b in inequalities:
            if i in slots and j in slots:
                tied = True
            elif i in slots:
                domains[i].intersection_update((b,))
            elif j in slots:
                domains[j].intersection_update((a,))
        for replacements in product(*(sorted(domains[r]) for r in mask)):
            if tied and len(set(replacements)) != 1:
                continue
            resolved = list(clause)
            for r, letter in zip(mask, replacements):
                resolved[r] = letter
            edited = "".join(resolved)
            allowed.add(edited)
            if literal(legs, edited)[0]:
                capped.add(edited)
    return allowed, capped


def changes(clause, new):
    return tuple((i, a, b) for i, (a, b) in enumerate(zip(clause, new)) if a != b)


def replay_obstruction(legs, failure):
    if failure[0] == "fixed_flanks":
        _, leg_number, glyph, a, b = failure
        left, right = legs[leg_number][a], legs[leg_number][b]
        assert a not in DEFAULT_RANGE and b not in DEFAULT_RANGE
        assert left[0] != right[0] and left[1] == right[1] == glyph
        return
    _, group, conflicting, edges = failure
    for a, b in edges:
        assert any(leg[a][1] == leg[b][1] for leg in legs)
    for name, leg_number, r, immutable, glyph in conflicting:
        assert immutable not in DEFAULT_RANGE and r in group
        assert legs[leg_number][r][1] == legs[leg_number][immutable][1] == glyph
        assert legs[leg_number][immutable][0] == name
    start, stop = conflicting[0][2], conflicting[1][2]
    reachable = {start}
    for _ in range(CLAUSE_SIZE):
        for a, b in edges:
            if a in reachable or b in reachable:
                reachable.update((a, b))
    assert stop in reachable and conflicting[0][0] != conflicting[1][0]


def replay_physical(physical, site, legs):
    for (panel, anchor), aligned in zip(site.legs, legs):
        for r, (_, glyph) in aligned.items():
            coordinates, digits, raw = physical[panel][anchor + r + 1]
            assert raw == glyph and digits == physical_audit.base5(glyph)
            assert len(set(coordinates)) == 3


def grade(clause, legs):
    repaired, failure = select_repair(clause, legs)
    small, capped = mask_search(legs, clause)
    if repaired is None:
        assert not small and not capped
        replay_obstruction(legs, failure)
        return dict(cost=None, failure=failure)
    edits = changes(clause, repaired)
    literal(legs, repaired)
    if len(edits) <= 2:
        assert repaired in small and len(edits) == min(len(changes(clause, amended)) for amended in small)
    else:
        assert not small
    return dict(cost=len(edits), minimum=edits, repairs_under_two=len(small), capped_under_two=len(capped),
                first_capped=min(capped) if capped else None)


def encode(text, rng):
    letters = sorted(set(text))
    glyphs = rng.sample(range(83), 3 * len(letters))
    chart = {letter: glyphs[3 * i:3 * i + 3] for i, letter in enumerate(letters)}
    body = []
    for letter in text:
        body.append(rng.choice([glyph for glyph in chart[letter] if glyph not in body[-1:]]))
    assert crib.no_doubles(body)
    assert all(glyph in chart[letter] for glyph, letter in zip(body, text))
    return body


def damage_only_fixed(source, body):
    start = source.start
    fixed = [i for i in range(2, len(body)) if i + start not in DEFAULT_RANGE]
    for i, j in product(fixed, repeat=2):
        if source.full[i] != source.full[j]:
            changed = list(body)
            changed[i] = body[j]
            if crib.no_doubles(changed):
                return changed, i + start, j + start
    raise AssertionError("no legal cross-letter flank overwrite")


def plant_cases(sources, clause):
    rng = Random(SEED)
    records = []
    for index in range(24):
        amended = list(clause)
        for r in rng.sample(list(DEFAULT_RANGE), index % 3):
            amended[r] = rng.choice([letter for letter in ALPHABET if letter != amended[r]])
        planted = "".join(amended)
        order = crib.ORDERS[index % len(crib.ORDERS)]
        bodies = [encode(sources[v].lead + planted + sources[v].noun + sources[v].verb, rng) for v in order]
        legs = [align(sources[v], -sources[v].start, body) for v, body in zip(order, bodies)]
        assert literal(legs, planted)[0]
        record = grade(clause, legs)
        assert record["cost"] <= index % 3 and record["capped_under_two"] > 0
        changed, a, b = damage_only_fixed(sources[order[0]], bodies[0])
        corrupted = grade(clause, [align(sources[order[0]], -sources[order[0]].start, changed), legs[1]])
        assert corrupted["cost"] is None and corrupted["failure"][0] == "fixed_flanks"
        records.append(dict(order=order, edits=changes(clause, planted), body=bodies,
                            grade=record, mutation=(a, b), mutated_grade=corrupted))
    return records


def main():
    started = perf_counter()
    hashes = {}
    sources, _ = crib.prior.load_sources(hashes)
    clause = sources["A"].clause
    assert clause == sources["B"].clause and len(clause) == CLAUSE_SIZE
    rows = crib.framing.passages(hashes)
    _, bodies, physical = physical_audit.load_frames()
    records = []
    support = {scope: defaultdict(set) for scope in ("original", "within_core")}
    totals = {scope: {order: Counter() for order in crib.ORDERS} for scope in support}
    for row in rows:
        for offset in range(row.width - CLAUSE_SIZE + 1):
            site = crib.prior.Site(row.identifier, offset, tuple((panel, anchor + offset) for panel, anchor in row.legs))
            site_results = {}
            for order in crib.ORDERS:
                legs = [align(sources[v], anchor, bodies[panel]) for (panel, anchor), v in zip(site.legs, order)]
                if None in legs:
                    continue
                replay_physical(physical, site, legs)
                outcome = grade(clause, legs)
                site_results[order] = outcome
                cost = outcome["cost"]
                label = outcome["failure"][0] if cost is None else str(cost)
                for scope in ("original", "within_core") if offset in crib.prior.OFFSETS else ("within_core",):
                    totals[scope][order].update(bounded=1)
                    totals[scope][order][label] += 1
                    if cost is not None and cost <= 2 and order in crib.ORDERS[:2]:
                        support[scope]["any_pool"].add(tuple(sorted(row.body_pair)))
                        if outcome["capped_under_two"]:
                            support[scope]["three_pools"].add(tuple(sorted(row.body_pair)))
            records.append(dict(row=row.identifier, offset=offset, occurrences=site_results))
    assert len(records) == 263
    plants = plant_cases(sources, clause)
    scores = {scope: {key: replay.max_disjoint(tuple(sorted(edges.get(key, ()))))
                      for key in ("any_pool", "three_pools")} for scope, edges in support.items()}
    report = dict(totals=totals, scores=scores, records=records, plants=plants,
                  input_sha256=replay.load("primary.json")["input_sha256"], wall_seconds=perf_counter() - started)
    crib.save("shared_repair.json", report)
    print(totals)
    print("Scores", scores, "seconds", report["wall_seconds"])


if __name__ == "__main__":
    main()
