"""Certified local contradiction bounds for an edited reciprocal-clock atlas."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
from random import Random
from time import perf_counter, process_time

from copy_projection import affine_clock, independent_clock
from joint_copies import known_overlap_texts, reverse_necessary
from replay import explicit_rows, source_phases
from run import ALPHABET, CLOCKS, RESULT, dump, load_eye, now, read_passages
from space_distance import SPACE, forbidden

FIELD = 41
SEED = 2026120313805
COMPONENT_CAP = 20_000
CENSUS_CAP = 480


def aligned_pairs(passages):
    return tuple(sorted({
        ((passage.source, passage.start + offset), (passage.target, passage.other_start + offset))
        for passage in passages for offset in range(passage.length)
    }))


def observations(packet, pairs, divider, clock, free, trace):
    clocks = [trace(body, divider, clock) for body in packet]
    data = []
    for (a, i), (b, j) in pairs:
        x, y = packet[a][i], packet[b][j]
        if divider in (x, y):
            data.append(("divider", x != y))
            continue
        qa, active_a = clocks[a][i]
        qb, active_b = clocks[b][j]
        term = [0] * len(packet) if free else []
        if free:
            term[a] -= active_a
            term[b] += active_b
        term.append(qb - qa)
        if x > y:
            x, y = y, x
            term = [-c for c in term]
        data.append(("ordinary", (x, y, tuple(c % FIELD for c in term))))
    return data


def single_conflict(edge):
    x, y, term = edge
    return not any(term[:-1]) and (x == y) != (term[-1] == 0)


def proportional(left, right, keep_constant):
    """Does the left start part follow the right, and with the same constant?"""
    index = next((i for i, value in enumerate(right[:-1]) if value), None)
    if index is None:
        return not any(left)
    scale = left[index] * pow(right[index], -1, FIELD) % FIELD
    width = len(left) if keep_constant else len(left) - 1
    return all(left[i] == scale * right[i] % FIELD for i in range(width))


def pair_conflict(lhs, rhs):
    a, b, f = lhs
    c, d, g = rhs
    if a == b:
        if c != d:
            return proportional(g, f, True)
        return any(f[:-1]) and proportional(g, f, False) and not proportional(g, f, True)
    if c == d:
        return proportional(f, g, True)
    if (a, b) == (c, d):
        equality = tuple((x - y) % FIELD for x, y in zip(f, g))
        if not any(equality[:-1]):
            return equality[-1] != 0
        # The start values may make the two offsets equal only at zero, which
        # still cannot put two distinct labels at the same coordinate.
        return proportional(f, equality, True)
    if a == c or b == d:
        return f == g
    assert a == d or b == c
    return all((x + y) % FIELD == 0 for x, y in zip(f, g))


def graph_conflicts(data):
    singles = set()
    grouped = defaultdict(list)
    for i, (kind, item) in enumerate(data):
        if kind == "divider":
            if item:
                singles.add(i)
            continue
        rejected = single_conflict(item)
        assert rejected != reverse_necessary(frozenset((item,)))
        if rejected:
            singles.add(i)
        else:
            for glyph in set(item[:2]):
                grouped[glyph].append(i)
    possible_pairs = set().union(*(set(combinations(items, 2)) for items in grouped.values()))
    conflicts = []
    for i, j in sorted(possible_pairs):
        a, b = data[i][1], data[j][1]
        conflict = pair_conflict(a, b)
        assert conflict != reverse_necessary(frozenset((a, b))), (a, b)
        if conflict:
            conflicts.append((i, j))
    return singles, tuple(conflicts), len(possible_pairs)


class ComponentCap(Exception):
    pass


def set_bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def exact_vertex_cover(neighbors):
    calls = 0

    @lru_cache(maxsize=None)
    def visit(remaining):
        nonlocal calls
        calls += 1
        if calls > COMPONENT_CAP:
            raise ComponentCap
        candidate_degrees = [(bin(neighbors[i] & remaining).count("1"), i)
                             for i in set_bits(remaining)]
        if not candidate_degrees:
            return 0
        degree, vertex = max(candidate_degrees)
        if not degree:
            return 0
        leaf = next((i for d, i in candidate_degrees if d == 1), None)
        if leaf is not None:
            return 1 + visit(remaining & ~((1 << leaf) | neighbors[leaf]))
        without_vertex = remaining ^ (1 << vertex)
        return min(1 + visit(without_vertex),
                   degree + visit(without_vertex & ~neighbors[vertex]))

    return visit((1 << len(neighbors)) - 1)


def independent_complement(neighbors, call_cap=COMPONENT_CAP, cpu_deadline=None):
    universe = (1 << len(neighbors)) - 1
    complement = tuple(universe ^ mask ^ (1 << i) for i, mask in enumerate(neighbors))
    best, calls = 0, 0

    def colored(candidates):
        order, shades = [], []
        shade = 0
        while candidates:
            shade += 1
            color_class = candidates
            while color_class:
                bit = color_class & -color_class
                i = bit.bit_length() - 1
                order.append(i)
                shades.append(shade)
                candidates ^= bit
                color_class &= candidates & ~complement[i]
        return order, shades

    def extend(size, candidates):
        nonlocal best, calls
        calls += 1
        if calls > call_cap or (cpu_deadline is not None and process_time() > cpu_deadline):
            raise ComponentCap
        best = max(best, size)
        order, shades = colored(candidates)
        for i, upper in zip(reversed(order), reversed(shades)):
            if size + upper <= best:
                return
            extend(size + 1, candidates & complement[i])
            candidates ^= 1 << i

    extend(0, universe)
    return len(neighbors) - best


def matching_lower_bound(neighbors):
    chosen = set()
    matching = []
    for i, adjacent in enumerate(neighbors):
        if i not in chosen:
            partner = next((j for j in set_bits(adjacent) if j not in chosen), None)
            if partner is not None:
                matching.append((i, partner))
                chosen.update((i, partner))
    assert len({i for pair in matching for i in pair}) == 2 * len(matching)
    assert all(neighbors[i] & (1 << j) and neighbors[j] & (1 << i) for i, j in matching)
    assert all(all(j in chosen for j in set_bits(neighbors[i])) for i in range(len(neighbors))
               if i not in chosen)
    return len(matching)


@lru_cache(maxsize=8192)
def component_cover(neighbors):
    try:
        forward = exact_vertex_cover(neighbors)
        alternate = independent_complement(neighbors)
    except ComponentCap:
        return matching_lower_bound(neighbors), True
    assert forward == alternate
    return forward, False


def conflict_components(conflicts):
    graph = defaultdict(set)
    for a, b in conflicts:
        graph[a].add(b)
        graph[b].add(a)
    seen = set()
    for root in graph:
        if root in seen:
            continue
        component = [root]
        seen.add(root)
        for vertex in component:
            for other in graph[vertex]:
                if other not in seen:
                    seen.add(other)
                    component.append(other)
        order = sorted(component)
        relative = {i: offset for offset, i in enumerate(order)}
        neighbors = tuple(sum(1 << relative[j] for j in graph[i]) for i in order)
        yield neighbors


def graph_bound(conflicts):
    cover, capped, sizes = 0, 0, []
    for neighbors in conflict_components(conflicts):
        lower, cap = component_cover(neighbors)
        cover += lower
        capped += cap
        sizes.append(len(neighbors))
    return cover, capped, sizes


def physical_bound(pairs, singles, conflicts, data):
    used = set()
    chosen = []
    for witness in [
        *((i,) for i in sorted(singles)),
        *sorted(conflicts, key=lambda ids: (len(set(pairs[ids[0]]) | set(pairs[ids[1]])), ids)),
    ]:
        positions = {cell for i in witness for cell in pairs[i]}
        if used.isdisjoint(positions):
            used.update(positions)
            chosen.append(witness)
    recounted = [sorted(set().union(*(set(pairs[i]) for i in witness))) for witness in chosen]
    assert sum(map(len, recounted)) == len({cell for witness in recounted for cell in witness})
    for witness in chosen:
        if len(witness) == 1:
            kind, edge = data[witness[0]]
            assert edge is True if kind == "divider" else not reverse_necessary(frozenset((edge,)))
        else:
            assert not reverse_necessary(frozenset(data[i][1] for i in witness))
    return chosen


def evaluate(packet, pairs, divider, clock, free):
    points = observations(packet, pairs, divider, clock, free, affine_clock)
    assert points == observations(packet, pairs, divider, clock, free, independent_clock)
    singles, conflicts, examined = graph_conflicts(points)
    extra, capped, sizes = graph_bound(conflicts)
    witnesses = physical_bound(pairs, singles, conflicts, points)
    return {
        "discarded_comparisons_bound": len(singles) + extra,
        "distinct_physical_cells_bound": len(witnesses),
        "forced_singletons": len(singles),
        "conflict_edges": len(conflicts),
        "pairs_checked": examined,
        "connected_conflict_components": len(sizes),
        "largest_component": max(sizes, default=0),
        "capped_components": capped,
    }, witnesses


def small_graphs(rng):
    for _ in range(128):
        n = rng.randint(2, 10)
        edges = [(i, j) for i, j in combinations(range(n), 2) if rng.random() < 0.35]
        neighbors = [0] * n
        for i, j in edges:
            neighbors[i] |= 1 << j
            neighbors[j] |= 1 << i
        brute = min(bin(mask).count("1") for mask in range(1 << n)
                    if all(mask & ((1 << a) | (1 << b)) for a, b in edges))
        assert exact_vertex_cover(tuple(neighbors)) == independent_complement(tuple(neighbors)) == brute
        assert matching_lower_bound(tuple(neighbors)) <= brute


def planted_packets(rng, passages, pairs, lengths):
    for trial in range(12):
        clock, free = CLOCKS[trial % 3], bool(trial % 2)
        phases = [rng.randrange(41) if free else 0 for _ in lengths]
        chart = tuple(rng.sample(range(83), 83))
        rows = explicit_rows(chart)
        texts = known_overlap_texts(rng, lengths, passages)
        edited = [[ALPHABET.index(c) for c in body] for body in texts]
        eligible = sorted({cell for a, b in pairs for cell in (a, b)
                           if edited[cell[0]][cell[1]] != SPACE})
        for panel, i in rng.sample(eligible, 6):
            source = edited[panel]
            choices = [
                p for p in range(82) if p != source[i]
                and (i == 0 or not forbidden(source[i - 1], p))
                and (i == len(source) - 1 or not forbidden(p, source[i + 1]))
            ]
            source[i] = rng.choice(choices)
        edited = tuple("".join(ALPHABET[p] for p in body) for body in edited)

        def encode(plaintext):
            packet = []
            for text, initial in zip(plaintext, phases):
                q = source_phases(text, clock)
                first = text.find(" ") if clock == "reset" and " " in text else len(text)
                path = [(value + initial * (at <= first)) % FIELD for at, value in enumerate(q)]
                glyphs = tuple(rows[row][ALPHABET.index(c)] for row, c in zip(path, text))
                assert all(a != b for a, b in zip(glyphs, glyphs[1:]))
                assert "".join(ALPHABET[rows[row].index(glyph)] for row, glyph in zip(path, glyphs)) == text
                packet.append(glyphs)
            return tuple(packet)

        disagreements = sum(edited[a][i] != edited[b][j] for (a, i), (b, j) in pairs)
        assert sum(a != b for left, right in zip(texts, edited) for a, b in zip(left, right)) == 6
        yield clock, free, chart[-1], encode(texts), encode(edited), disagreements


def controls(rng, passages, pairs, lengths):
    results = []
    for clock, free, divider, original, edited, disagreements in planted_packets(
        rng, passages, pairs, lengths
    ):
        before, _ = evaluate(original, pairs, divider, clock, free)
        after, _ = evaluate(edited, pairs, divider, clock, free)
        assert not before["discarded_comparisons_bound"]
        assert not before["distinct_physical_cells_bound"]
        assert 0 <= after["discarded_comparisons_bound"] <= disagreements
        assert 0 <= after["distinct_physical_cells_bound"] <= 6
        results.append({"clock": clock, "free_start": free, "actual_unequal_pairs": disagreements,
                        "bounds_after_edits": after})
    return results


def main():
    start, begun = now(), perf_counter()
    rng = Random(SEED)
    passages = read_passages()
    pairs = aligned_pairs(passages)
    small_graphs(rng)
    lengths = (98, 102, 117, 101, 136, 123, 118, 119, 113)
    plants = controls(rng, passages, pairs, lengths)
    verified = now()
    _, body, _, input_hashes = load_eye()
    assert tuple(map(len, body)) == lengths
    dividers = sorted(set().union(*map(set, body)))
    census = process_time()
    cases, representative_witnesses = [], {}
    for divider, clock, free in product(dividers, CLOCKS, (False, True)):
        if process_time() - census >= CENSUS_CAP:
            cases.append({"divider": divider, "clock": clock, "free_start": free, "unknown": True})
            continue
        result, witnesses = evaluate(body, pairs, divider, clock, free)
        cases.append({"divider": divider, "clock": clock, "free_start": free, **result})
        if divider == dividers[-1]:
            representative_witnesses[f"{clock}/{free}"] = [
                [pairs[i] for i in witness] for witness in witnesses
            ]
    dump(RESULT / "repair_bound.json", {
        "start_utc": start, "plants_verified_utc": verified, "end_utc": now(),
        "seconds": perf_counter() - begun, "census_cpu_seconds": process_time() - census,
        "inputs": input_hashes, "seed": SEED, "small_graphs": 128,
        "registered_aligned_occurrences": sum(p.length for p in passages),
        "unique_aligned_pairs": len(pairs), "plants": plants, "cases": cases,
        "literal_divider_witnesses": representative_witnesses,
    })


if __name__ == "__main__":
    main()
