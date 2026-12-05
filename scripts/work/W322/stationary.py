"""Exact fixed-label capacity for partial permutations with aligned-cell budgets."""

from collections import Counter
from functools import lru_cache


popcount = getattr(int, "bit_count", lambda value: bin(value).count("1"))


def labels(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def endpoint_mask(x, y):
    return ((1 << x) | (1 << y)) if x != y else 0


def graph_model(rows, size, budget):
    """Candidates and incompatibility graph for zero or one error per row."""
    assert budget in (0, 1)
    allowed = (1 << size) - 1
    reasons = {}
    row_groups = []
    for row_id, row in enumerate(rows):
        moving = {}
        for offset, x, y in row:
            if x != y:
                moving.setdefault((x, y), []).append(offset)
        counts = Counter()
        for (x, y), offsets in moving.items():
            counts[x] += len(offsets)
            counts[y] += len(offsets)
        for label, count in counts.items():
            if count > budget:
                allowed &= ~(1 << label)
                reasons.setdefault(label, []).append((row_id, count))
        row_groups.append(moving)

    incompatible = [0] * size
    if budget:
        for moving in row_groups:
            groups = [endpoint_mask(x, y) & allowed for x, y in moving]
            union = 0
            for group in groups:
                assert not union & group
                union |= group
            for group in groups:
                for label in labels(group):
                    incompatible[label] |= union ^ group
    return allowed, incompatible, reasons


def graph_solve(allowed, incompatible, anchor, tick=lambda: None):
    """Exact include/exclude recurrence on the candidate incompatibility graph."""
    seed = 0 if anchor is None else 1 << anchor
    if seed and not allowed & seed:
        return None, 0
    if seed:
        allowed &= ~(seed | incompatible[anchor])
    nodes = 0

    @lru_cache(maxsize=None)
    def best(mask):
        nonlocal nodes
        nodes += 1
        tick()
        free = 0
        pivot = None
        degree = 0
        for label in labels(mask):
            current = popcount(incompatible[label] & mask)
            if not current:
                free |= 1 << label
            elif current > degree:
                pivot, degree = label, current
        if pivot is None:
            return free
        bit = 1 << pivot
        rest = mask & ~(free | bit)
        include = bit | best(rest & ~incompatible[pivot])
        exclude = best(rest)
        return free | max((include, exclude), key=lambda m: (popcount(m), -m))

    return seed | best(allowed), nodes


def row_masks(row, size, budget):
    """Raw-incidence local alternatives. Repeated arrows remain separate."""
    full = (1 << size) - 1
    moving = [endpoint_mask(x, y) for _, x, y in row if x != y]
    prefix = [0]
    for mask in moving:
        prefix.append(prefix[-1] | mask)
    if not budget or not moving:
        return (full ^ prefix[-1],)
    suffix = 0
    options = set()
    for i in range(len(moving) - 1, -1, -1):
        options.add(full ^ (prefix[i] | suffix))
        suffix |= moving[i]
    return maximal(options)


def maximal(options):
    kept = []
    for mask in sorted(set(options), key=lambda m: (-popcount(m), m)):
        if not any(mask & parent == mask for parent in kept):
            kept.append(mask)
    return tuple(kept)


def mask_solve(rows, size, budget, anchor, tick=lambda: None):
    """Replay the maximum by branching over exact per-row incidence choices."""
    full = (1 << size) - 1
    required = 0 if anchor is None else 1 << anchor
    choices = tuple(
        tuple(mask for mask in row_masks(row, size, budget) if mask & required == required)
        for row in rows
    )
    stats = dict(nodes=0, cardinality_prunes=0, covered_rows=0, repeated_states=0)
    if any(not opts for opts in choices):
        return None, stats
    best = required
    seen = set()

    def visit(available, remaining):
        nonlocal best
        tick()
        stats["nodes"] += 1
        best_size = popcount(best)
        if popcount(available) <= best_size:
            stats["cardinality_prunes"] += 1
            return
        state = (available, remaining)
        if state in seen:
            stats["repeated_states"] += 1
            return
        seen.add(state)
        pivot, branches, rank = None, (), None
        relevant = remaining
        for i in labels(remaining):
            masks = maximal(mask & available for mask in choices[i])
            if masks[0] == available:
                relevant ^= 1 << i
                stats["covered_rows"] += 1
                continue
            ceiling = popcount(masks[0])
            if ceiling <= best_size:
                stats["cardinality_prunes"] += 1
                return
            score = (ceiling, len(masks), i)
            if rank is None or score < rank:
                pivot, branches, rank = i, masks, score
        if pivot is None:
            best = available
            return
        for mask in branches:
            visit(mask, relevant ^ (1 << pivot))

    visit(full, (1 << len(rows)) - 1)
    return best, stats


def capacity(mask):
    return None if mask is None else popcount(mask)


def complete_maps(rows, size, reservoir, budgets):
    """Keep every compatible cell and extend each partial injection."""
    stationary = set(labels(reservoir))
    maps, discarded = [], []
    for row, budget in zip(rows, budgets):
        partial = {x: x for x in stationary}
        misses = []
        for offset, x, y in row:
            if x != y and (x in stationary or y in stationary):
                misses.append(offset)
            else:
                assert partial.setdefault(x, y) == y
        assert len(misses) <= budget
        assert len(set(partial.values())) == len(partial)
        domain = sorted(set(range(size)) - partial.keys())
        target = sorted(set(range(size)) - set(partial.values()))
        partial.update(zip(domain, target))
        maps.append([partial[x] for x in range(size)])
        discarded.append(misses)
    return maps, discarded


def replay_maps(rows, size, reservoir, budgets, maps, discarded):
    assert len(rows) == len(budgets) == len(maps) == len(discarded)
    fixed = set(labels(reservoir))
    for row, budget, perm, expected in zip(rows, budgets, maps, discarded):
        assert sorted(perm) == list(range(size))
        assert all(perm[label] == label for label in fixed)
        actual = [offset for offset, x, y in row if perm[x] != y]
        assert actual == expected and len(actual) <= budget


def solve(rows, physical_rows, size, budget, anchor, tick=lambda: None):
    allowed, incompatible, reasons = graph_model(rows, size, budget)
    mask, nodes = graph_solve(allowed, incompatible, anchor, tick)
    other, replay_stats = mask_solve(physical_rows, size, budget, anchor, tick)
    assert capacity(mask) == capacity(other)
    if anchor is not None and mask is not None:
        assert mask & (1 << anchor) and other & (1 << anchor)
    output = {"capacity": capacity(mask), "graph_nodes": nodes,
              "mask_replay": replay_stats, "excluded_labels": reasons}
    if mask is not None:
        budgets = [budget] * len(rows)
        maps, dropped = complete_maps(rows, size, mask, budgets)
        replay_maps(physical_rows, size, mask, budgets, maps, dropped)
        second_maps, second_dropped = complete_maps(physical_rows, size, other, budgets)
        replay_maps(rows, size, other, budgets, second_maps, second_dropped)
        output.update(reservoir=list(labels(mask)), row_permutations=maps,
                      discarded_offsets=dropped, independently_found_reservoir=list(labels(other)))
    return output
