"""Measure exact deletion margins of the fixed W341 observations without retaining charts."""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
from random import Random
from time import perf_counter

import expand
import replay
import screen

SEED = 20261203345


def set_bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask ^= bit


def class_masks(values):
    masks = defaultdict(int)
    for position, value in enumerate(values):
        masks[value] |= 1 << position
    return masks


def cover_size(tokens, ranks):
    """Minimum vertex cover of the exact source/rank equality-disagreement graph."""
    source = class_masks(tokens)
    observed = class_masks(ranks)
    adjacency = tuple(source[token] ^ observed[rank] for token, rank in zip(tokens, ranks))
    if not any(adjacency):
        return 0
    return min_cover(adjacency)


@lru_cache(maxsize=16384)
def min_cover(adjacency):
    @lru_cache(maxsize=None)
    def search(active):
        reductions = 0
        while active:
            pivot, most = 0, 0
            smaller = active
            for vertex in set_bits(active):
                neighbors = adjacency[vertex.bit_length() - 1] & active
                if not neighbors:
                    smaller ^= vertex
                elif neighbors & (neighbors - 1) == 0:
                    # An optimal cover can take the neighbor instead of this leaf.
                    active &= ~(vertex | neighbors)
                    reductions += 1
                    break
                else:
                    degree = bin(neighbors).count("1")
                    if degree > most:
                        pivot, most = vertex, degree
            else:
                if not pivot:
                    return reductions
                neighbors = adjacency[pivot.bit_length() - 1] & smaller
                return reductions + min(
                    1 + search(smaller ^ pivot),
                    most + search(smaller & ~(pivot | neighbors)),
                )
        return reductions

    return search((1 << len(adjacency)) - 1)


def connected_groups(weights, tokens_to_ranks):
    """Collect residue blocks connected by one or more shared source tokens."""
    unseen = set(weights)
    while unseen:
        start = min(unseen)
        ranks, names = {start}, set()
        queue = [start]
        for rank in queue:
            for token in weights[rank]:
                if token in names:
                    continue
                names.add(token)
                new = tokens_to_ranks[token] - ranks
                queue.extend(new)
                ranks.update(new)
        unseen.difference_update(ranks)
        yield ranks, names


def maximum_remaining(tokens, ranks):
    """Independent cardinality oracle. DP tracks eligible token subsets only."""
    weights = defaultdict(Counter)
    tokens_to_ranks = defaultdict(set)
    for token, rank in zip(tokens, ranks):
        weights[rank][token] += 1
        tokens_to_ranks[token].add(rank)

    retained = 0
    for component, names in connected_groups(weights, tokens_to_ranks):
        if len(component) == 1:
            retained += max(weights[next(iter(component))].values())
            continue
        if len(names) == 1:
            retained += max(sum(weights[rank].values()) for rank in component)
            continue
        names_to_bit = {name: 1 << i for i, name in enumerate(sorted(names))}
        table = {0: 0}
        for rank in sorted(component, key=lambda r: (len(weights[r]), r)):
            new_table = table.copy()
            options = [(names_to_bit[name], count) for name, count in weights[rank].items()]
            for state, total in table.items():
                for bit, count in options:
                    if state & bit:
                        continue
                    target = state | bit
                    new_table[target] = max(new_table.get(target, 0), total + count)
            table = new_table
        retained += max(table.values())
    return retained


def brute(tokens, ranks):
    for kept in range(len(tokens), -1, -1):
        for positions in combinations(range(len(tokens)), kept):
            if all((tokens[i] == tokens[j]) == (ranks[i] == ranks[j])
                   for i, j in combinations(positions, 2)):
                return len(tokens) - kept
    raise AssertionError("an empty subset is always consistent")


def partitions(size):
    if size == 0:
        yield ()
    else:
        for graph in partitions(size - 1):
            for token in range(max(graph, default=-1) + 2):
                yield graph + (token,)


def tests(texts):
    count = 0
    for size in range(6):
        patterns = tuple(partitions(size))
        for a, b in product(patterns, repeat=2):
            assert cover_size(a, b) == size - maximum_remaining(a, b) == brute(a, b)
            count += 1

    rng = Random(SEED)
    controls = []
    for index in range(24):
        units, clock = screen.ARMS[index % 4]
        text = texts[units]
        starts = rng.randrange(28, 102), rng.randrange(29, 103)
        chart, spans, _ = screen.draw_chart(
            [(text.eagle, starts[0]), (text.hawk, starts[1])],
            text.eagle + text.hawk, clock, rng,
        )
        planted = index // 4
        assigned = set(chart.values())
        hawk_values = list(spans[1])
        used_tokens = {}
        for cell in text.held:
            used_tokens.setdefault(text.hawk[cell], cell)
        edits = []
        for position in rng.sample(list(used_tokens.values()), planted):
            time = starts[1] + position
            residue = rng.choice([rank for rank in range(83) if rank not in assigned
                                  and (rank + clock * time) % 83 not in
                                  hawk_values[max(0, position - 1):position + 2]])
            assigned.add(residue)
            hawk_values[position] = (residue + clock * time) % 83
            edits.append(position)
        assert replay.has_no_double(hawk_values)
        tokens = text.eagle + text.hawk
        adjusted = tuple((raw - clock * time) % 83
                         for raw_leg, start in zip((spans[0], hawk_values), starts)
                         for time, raw in enumerate(raw_leg, start))
        assert cover_size(tokens, adjusted) == len(tokens) - maximum_remaining(tokens, adjusted) == planted
        controls.append(dict(arm=screen.arm_name(units, clock), starts=starts, expected=planted,
                             edited_hawk_positions=edits))
    return dict(exhaustive_tiny_equality_pairs=count, plants=controls)


def disjoint_margins(edge_minima):
    best = {}
    for arm, minima in edge_minima.items():
        disjoint = [(a, b) for a, b in combinations(minima.values(), 2)
                    if len(set(a["edge"] + b["edge"])) == 4]
        min_sum = min(disjoint, key=lambda ab: sum(record["edits"] for record in ab))
        min_ceiling = min(disjoint, key=lambda ab: max(record["edits"] for record in ab))
        best[arm] = dict(
            at_least=sum(r["edits"] for r in min_sum),
            per_pair_at_least=max(r["edits"] for r in min_ceiling),
            two_sites_min_total=min_sum, two_sites_min_ceiling=min_ceiling,
        )
    return best


def main():
    start = perf_counter()
    texts = screen.original_texts()
    test_log = tests(texts)
    hashes = {}
    rows = screen.framing.passages(hashes)
    bodies, _ = replay.physical_bodies()
    reference = replay.load("expanded.json")
    assert hashes == {name: digest for name, digest in reference["hashes"].items() if name in hashes}
    by_group = defaultdict(Counter)
    minima = defaultdict(dict)
    processed = {}
    training_windows = defaultdict(set)
    settings = 0
    for units, clock in screen.ARMS:
        text = texts[units]
        tokens = text.eagle + text.hawk
        arm = screen.arm_name(units, clock)
        for site in expand.placements(rows, text):
            settings += 1
            key = arm, site.eagle, site.hawk
            if key not in processed:
                eagle, hawk = expand.get_ranks(text, site, bodies, clock)
                ranks = eagle + hawk
                edits = cover_size(tokens, ranks)
                assert edits == len(tokens) - maximum_remaining(tokens, ranks)
                training_windows[arm].add((site.eagle, len(eagle) - len(set(eagle))))
                processed[key] = edits
            else:
                edits = processed[key]
            by_group[arm, site.group][edits] += 1
            found = minima[arm].get(site.edge)
            if found is None or edits < found["edits"]:
                minima[arm][site.edge] = dict(edits=edits, edge=site.edge, site=vars(site))

    assert len(processed) == reference["distinct_absolute_settings"]
    assert settings == reference["raw_settings"]
    assert not any(histogram[0] for histogram in by_group.values())
    min_ = min(processed.values())
    screen.dump("error_margin.json", dict(
        settings=settings, distinct_settings=len(processed), seed=SEED, tests=test_log,
        distributions={"/".join(k): v for k, v in by_group.items()},
        single_by_arm={arm: min(records.values(), key=lambda r: r["edits"]) for arm, records in minima.items()},
        paired_by_arm=disjoint_margins(minima),
        max_eagle_excess_repeats={arm: max(v for _, v in positions) for arm, positions in training_windows.items()},
        eagle_tokens_and_excess_repeats={arm: [len(text.eagle), len(text.eagle) - len(set(text.eagle))]
                                         for arm, text in texts.items()},
        min_cells=min_, one_cell_error_possible=min_ <= 1, seconds=perf_counter() - start,
    ))
    print(f"Exact repair floor {min_} cells after replay of {len(processed):,} distinct settings")


if __name__ == "__main__":
    main()
