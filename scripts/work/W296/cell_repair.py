"""Incidence-repair bounds under local involutions and shared physical positions."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, islice, permutations, product
import random
import resource
from time import monotonic, process_time
from typing import NamedTuple

from algebra import Arrow, cancel_witness, set_bits, xor_columns
from frontier import bits_used, xor_graph
from inputs import GLYPHS, configurations, eyes, retained_ids, save

OPTION_CAP = 4096
PAIR_CAP = 65_536
PACK_CAP = 50_000


class Group(NamedTuple):
    endpoints: tuple
    ids: tuple


def row_groups(arrows, ids):
    grouped = defaultdict(list)
    for i in ids:
        a = arrows[i]
        grouped[tuple(sorted((a.source, a.target)))].append(i)
    return [Group(pair, tuple(sorted(occurrences))) for pair, occurrences in sorted(grouped.items())]


def components(adjacency, active):
    unseen = active
    while unseen:
        first = unseen & -unseen
        todo, component = first, first
        while todo:
            bit = todo & -todo
            todo ^= bit
            neighbours = adjacency[bit.bit_length() - 1] & unseen & ~component
            todo |= neighbours
            component |= neighbours
        unseen ^= component
        yield component


def path_value(weights):
    earlier = later = 0
    for weight in weights:
        earlier, later = later, max(later, earlier + weight)
    return later


def serial_matching_value(groups, neighbours, moving):
    """Independently walk the line-graph paths/cycles and use weighted-chain DP."""
    total = 0
    for block in components(neighbours, moving):
        ids = list(set_bits(block))
        end = next((i for i in ids if bits_used(neighbours[i]) < 2), None)
        cyclic = end is None
        current = ids[0] if cyclic else end
        visited = 0
        weights = []
        while not visited & (1 << current):
            visited |= 1 << current
            weights.append(len(groups[current].ids))
            later = list(set_bits(neighbours[current] & ~visited))
            if not later:
                break
            current = later[0]
        assert visited == block
        if cyclic:
            total += max(path_value(weights[1:]), weights[0] + path_value(weights[2:-1]))
        else:
            total += path_value(weights)
    return total


def optimal_row(groups):
    edges = [set(g.endpoints) for g in groups]
    loops = tuple(i for i, edge in enumerate(edges) if len(edge) == 1)
    moving = sum(1 << i for i, edge in enumerate(edges) if len(edge) == 2)
    weights = [len(g.ids) for g in groups]
    neighbours = [sum(1 << j for j in set_bits(moving) if j != i and edge & edges[j])
                  if len(edge) == 2 else 0 for i, edge in enumerate(edges)]
    assert all(bits_used(mask) <= 2 for mask in neighbours)

    @lru_cache(maxsize=None)
    def optimum(mask):
        if not mask:
            return 0
        i = next(set_bits(mask))
        remaining = mask ^ (1 << i)
        return max(optimum(remaining), weights[i] + optimum(remaining & ~neighbours[i]))

    def matching_options(mask):
        if not mask:
            yield ()
            return
        i = next(set_bits(mask))
        remaining = mask ^ (1 << i)
        target = optimum(mask)
        if optimum(remaining) == target:
            yield from matching_options(remaining)
        compatible = remaining & ~neighbours[i]
        if weights[i] + optimum(compatible) == target:
            for tail in matching_options(compatible):
                yield (i, *tail)

    moves = optimum(moving)
    assert moves == serial_matching_value(groups, neighbours, moving)
    still = sum(weights[i] for i in loops)
    best = max(moves, still)
    options = list(islice(matching_options(moving), OPTION_CAP + 1)) if moves == best else []
    if still == best and loops not in options:
        options.append(loops)
    return best, options[:OPTION_CAP], len(options) <= OPTION_CAP


def chosen_edges(groups, choice):
    return tuple(groups[i].endpoints for i in choice if len(set(groups[i].endpoints)) > 1)


def paired_possible(first, second):
    if not first or not second:
        return True
    distinct = set(first) | set(second)
    adjacency = defaultdict(set)
    for a, b in distinct:
        adjacency[a].add(b)
        adjacency[b].add(a)
    if all(len(neighbours) == 1 for neighbours in adjacency.values()):
        return True  # Equal masks support a common matching.
    if len(distinct) != len(first) + len(second):
        return False  # A shared edge forces equal masks, which just failed.

    # Distinct masks span squares. Two disjoint matchings give alternating paths/cycles.
    unseen = set(adjacency)
    while unseen:
        start = unseen.pop()
        pending = [start]
        size = 0
        while pending:
            u = pending.pop()
            size += 1
            if size > 4:
                return False
            for v in adjacency[u] & unseen:
                unseen.remove(v)
                pending.append(v)
    return True


def representative_ids(groups, choice):
    return [groups[i].ids[0] for i in choice]


def tiny_maps(glyph_count):
    for size in range(glyph_count + 1):
        for sources in combinations(range(glyph_count), size):
            yield from (list(zip(sources, targets)) for targets in permutations(range(glyph_count), size))


def weights_for(arrows, row):
    return [Arrow(row, offset, u, v)
            for offset, (u, v) in enumerate(arrows) for _ in range(1 + (u + 2 * v) % 3)]


def disjoint_pairs(edges, row_count):
    adjacent = [[] for _ in range(row_count)]
    for a, b in edges:
        adjacent[a].append(b)
        adjacent[b].append(a)

    @lru_cache(maxsize=None)
    def best(mask):
        if not mask:
            return ()
        a = next(set_bits(mask))
        residual = mask ^ (1 << a)
        options = [best(residual)]
        for b in adjacent[a]:
            if residual & (1 << b):
                options.append(((a, b), *best(residual ^ (1 << b))))
        return min(options, key=lambda answer: (-len(answer), answer))

    return best((1 << row_count) - 1)


class PackingCap(Exception):
    pass


def best_packing(footprints, visit_cap):
    touching = defaultdict(int)
    for i, footprint in enumerate(footprints):
        for cell in footprint:
            touching[cell] |= 1 << i

    neighbours = []
    for footprint in footprints:
        overlap = 0
        for cell in footprint:
            overlap |= touching[cell]
        neighbours.append(overlap)
    full = (1 << len(footprints)) - 1
    visits = 0

    def greedy(mask):
        chosen = []
        while mask:
            i = min(set_bits(mask), key=lambda j: (bits_used(neighbours[j] & mask), j))
            chosen.append(i)
            mask &= ~neighbours[i]
        return tuple(sorted(chosen))

    @lru_cache(maxsize=None)
    def optimum(mask):
        nonlocal visits
        visits += 1
        if visits > visit_cap:
            raise PackingCap
        if not mask:
            return ()
        blocks = list(components(neighbours, mask))
        if len(blocks) > 1:
            return tuple(sorted(i for block in blocks for i in optimum(block)))
        i = max(set_bits(mask), key=lambda j: (bits_used(neighbours[j] & mask), -j))
        without = optimum(mask ^ (1 << i))
        with_i = tuple(sorted((i, *optimum(mask & ~neighbours[i]))))
        return min((without, with_i), key=lambda answer: (-len(answer), answer))

    fallback = greedy(full)
    try:
        optimum_set = optimum(full)
        assert len(optimum_set) >= len(fallback)
        return optimum_set, visits, True
    except PackingCap:
        return fallback, visits, False


def qualification():
    counts = Counter()
    namings = list(permutations(range(8), 4))
    for raw in tiny_maps(4):
        arrows = weights_for(raw, 0)
        groups = row_groups(arrows, range(len(arrows)))
        best, _, full = optimal_row(groups)
        literal = 0
        for chart in namings:
            weights = [0] * 8
            for _, _, u, v in arrows:
                weights[chart[u] ^ chart[v]] += 1
            literal = max(literal, max(weights))
        assert full and best == literal
        counts["literal_row_maps"] += 1
        counts["literal_chart_mask_assignments"] += len(namings) * 8

    for raw, other in product(tiny_maps(3), repeat=2):
        a, b = weights_for(raw, 0), weights_for(other, 1)
        arrows = a + b
        first = row_groups(arrows, range(len(a)))
        second = row_groups(arrows, range(len(a), len(arrows)))
        _, choices_a, complete_a = optimal_row(first)
        _, choices_b, complete_b = optimal_row(second)
        assert complete_a and complete_b
        for x, y in product(choices_a, choices_b):
            ids = representative_ids(first, x) + representative_ids(second, y)
            _, clashes = xor_columns(arrows, 3, 2, ids[::-1])
            expected = paired_possible(chosen_edges(first, x), chosen_edges(second, y))
            assert expected == (not clashes)
            counts["pair_choice_products"] += 1
        counts["ordered_map_pairs"] += 1

    rng = random.Random(2026120429606)
    for _ in range(24):
        footprints = [set(rng.sample(range(14), rng.randrange(2, 5))) for _ in range(10)]
        chosen, _, complete = best_packing(footprints, PACK_CAP)
        maximum = 0
        for mask in range(1 << len(footprints)):
            selected = [footprints[i] for i in set_bits(mask)]
            if len(set().union(*selected)) == sum(map(len, selected)):
                maximum = max(maximum, len(selected))
        assert complete and len(chosen) == maximum
        counts["brute_force_footprint_fixtures"] += 1
    return dict(counts)


def local_bounds(passages, primary, physical, ids):
    per_row = [row_groups(primary, [i for i in ids if primary[i].row == row])
               for row in range(len(passages))]
    records, options = [], []
    for p, groups in zip(passages, per_row):
        keep, choices, complete = optimal_row(groups)
        total = sum(len(g.ids) for g in groups)
        possible = [(choice, chosen_edges(groups, choice), representative_ids(groups, choice))
                    for choice in choices]
        options.append(possible)
        records.append({"row": p.name, "incidences": total, "minimum_local_deletions": total - keep,
                        "optimal_choices_available": len(choices), "choices_complete": complete})

    comparisons, strengthens = [], []
    for a, b in combinations(range(len(passages)), 2):
        tried = 0
        witnessed = None
        for (_, edges_a, ids_a), (_, edges_b, ids_b) in islice(product(options[a], options[b]), PAIR_CAP):
            tried += 1
            if paired_possible(edges_a, edges_b):
                witnessed = ids_a + ids_b
                assert not xor_graph(physical, GLYPHS, witnessed[::-1])[1]
                break
        exhausted = all(records[r]["choices_complete"] for r in (a, b))
        exhausted &= tried == len(options[a]) * len(options[b])
        if witnessed is not None:
            decision = "survivor"
        elif exhausted:
            decision = "excluded"
            strengthens.append((a, b))
        else:
            decision = "unknown"
        comparisons.append({"rows": [passages[a].name, passages[b].name], "visited": tried,
                            "result": decision, "survivor_representatives": witnessed})

    selected = disjoint_pairs(strengthens, len(passages))
    assert len({r for edge in selected for r in edge}) == 2 * len(selected)
    independent = 0
    for a, b in selected:
        for (_, _, ids_a), (_, _, ids_b) in product(options[a], options[b]):
            assert xor_graph(physical, GLYPHS, (ids_a + ids_b)[::-1])[1]
            independent += 1
    local_sum = sum(entry["minimum_local_deletions"] for entry in records)
    return {
        "rows": records, "comparisons": comparisons, "local_sum": local_sum,
        "pair_adjusted_lower_bound": local_sum + len(selected),
        "disjoint_extra_pairs": [(passages[a].name, passages[b].name) for a, b in selected],
        "independent_pair_choice_replays": independent,
    }


def physical_bound(physical, addresses, ids):
    by_row = defaultdict(list)
    for i in ids:
        by_row[physical[i].row].append(i)
    candidate = {}
    for same_row in by_row.values():
        for i, j in combinations(same_row, 2):
            a, b = physical[i], physical[j]
            odd = {a.source} ^ {a.target} ^ {b.source} ^ {b.target}
            if len(odd) == 2:
                footprint = frozenset(addresses[i] | addresses[j])
                candidate.setdefault(footprint, (i, j, sorted(odd)))

    footprints = sorted(candidate, key=lambda h: (len(h), sorted(h)))
    take, visits, full = best_packing(footprints, PACK_CAP)
    touched = set()
    proof = []
    for i in take:
        footprint = footprints[i]
        assert not touched & footprint
        touched.update(footprint)
        left, right, pair = candidate[footprint]
        cancel_witness(physical, set(ids), [left, right], pair)
        proof.append({"incidences": [left, right], "glyphs": pair, "physical_trigrams": sorted(footprint)})
    return {"candidate_footprints": len(footprints), "packing_states": visits, "complete": full,
            "disjoint_witness_lower_bound": len(take), "witnesses": proof}


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (900, 901))
    wall, cpu = monotonic(), process_time()
    controls = qualification()
    passages, primary, physical, catalogue = eyes()
    bounds = {trim: local_bounds(passages, primary, physical, retained_ids(primary, passages, trim, -1))
              for trim in (0, 4)}
    addresses = [{(a["panel"], a["trigram"]) for a in i["cells"]} for i in catalogue["incidences_by_id"]]
    position = []
    for trim, omitted, ids in configurations(physical, passages):
        b = physical_bound(physical, addresses, ids)
        b.update(trim_from_each_end=trim, omitted_row=None if omitted < 0 else passages[omitted].name)
        position.append(b)
    result = {
        "qualification": controls, "incidence_bounds": bounds, "physical_position_bounds": position,
        "timing": {"seconds": monotonic() - wall, "cpu_seconds": process_time() - cpu},
    }
    save("cell_repair.json", result)
    print(controls, result["timing"])


if __name__ == "__main__":
    main()
