"""Select reproducible wrong schedules from the step-1967 necessary filter."""
from collections import defaultdict
from itertools import combinations
from random import Random

from os1967_filter import Census, prefix_classes
from ft1578_runtime import awake

DEPTHS = (12, 9)
SEED = 19801128
CONTROLS = ("W4", "shuffle")
# Every word length from one through twelve has positive prior probability.
# Removing ranking weights preserves the exact support and gives uniform ranks.
SUPPORT = [(0, None), *([(0, 0)] * 11), (None, 0)]


def masks(plain, space, k):
    return tuple(sum((a == space) << j for j, a in enumerate(row[:k])) for row in plain)


def prefix_nodes(glyphs):
    nodes = defaultdict(list)
    for t, column in enumerate(prefix_classes(glyphs)):
        for i, ident in enumerate(column):
            nodes[t, ident].append(i)
    return list(nodes.items())


def edits(truth, glyphs, census):
    nodes = prefix_nodes(glyphs)
    on, off = [], []
    for (t, _), bodies in nodes:
        flags = {(truth[i] >> t) & 1 for i in bodies}
        assert len(flags) == 1
        (on if flags.pop() else off).append((t, bodies))
    pools = {}
    for moves in (1, 2):
        selected = []
        for removed in combinations(on, moves):
            for added in combinations(off, moves):
                changed = list(truth)
                for t, bodies in (*removed, *added):
                    for i in bodies:
                        changed[i] ^= 1 << t
                if census.contains(changed):
                    selected.append(tuple(changed))
        pools[moves] = selected
    return pools, len(nodes)


def schedule_set(tag, pilot, k, end):
    def tick():
        if awake() >= end:
            raise TimeoutError("Awake limit in the 1967 schedule census")

    bodies = pilot["bodies"]
    plant = bodies["plant"]
    space = plant["reader_count"] - 1
    glyphs = [row[:k] for row in plant["ciphertext"]]
    for kind in CONTROLS:
        if kind in bodies:
            assert prefix_classes(glyphs) == prefix_classes(
                [row[:k] for row in bodies[kind]["ciphertext"]])
    truth = masks(pilot["answer"]["plaintext"], space, k)
    census = Census(glyphs, SUPPORT, tick)
    rng = Random(f"{SEED}/{tag}/K{k}")
    try:
        count = sum(census.coefficients(census.roots))
        true_admitted = census.contains(truth)
        pools, cells = edits(truth, glyphs, census)
        near = []
        for moved in (1, 2):
            picks = rng.sample(pools[moved], min(5, len(pools[moved])))
            near.extend((moved, item) for item in picks)
        if len(near) < 10:
            used = {item for _, item in near}
            available = [(moved, item) for moved, pool in pools.items()
                         for item in pool if item not in used]
            near.extend(rng.sample(available, 10 - len(near)))
        near_union = set(pools[1]) | set(pools[2])
        seen = {truth}
        uniform_guesses = []
        while len(uniform_guesses) < 10:
            tick()
            rank = rng.randrange(1, count + 1)
            score, bits = census.unrank(rank)
            assert score == 0
            item = tuple(bits)
            if item not in seen and item not in near_union:
                seen.add(item)
                uniform_guesses.append((rank, item))
        guesses = [dict(group="true", masks=truth)]
        guesses += [dict(group="near", moved=moved, masks=item) for moved, item in near]
        guesses += [dict(group="random", uniform_rank=rank, masks=item)
                    for rank, item in uniform_guesses]
        assert len({row["masks"] for row in guesses}) == 21
        assert all(census.contains(row["masks"]) for row in guesses[1:])
        assert all(tuple(census.unrank(rank)[1]) == item for rank, item in uniform_guesses)
        return dict(depth=k, tag=tag, distinct_tree_cells=cells, survivor_count=count,
                    true_admitted=true_admitted, true_starts_with_space=bool(truth[0] & 1),
                    near_pool_sizes={moved: len(pool) for moved, pool in pools.items()},
                    guesses=[dict(id=f"{row['group']}-{i:02d}", **row)
                             for i, row in enumerate(guesses)])
    finally:
        census.clear()
