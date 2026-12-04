"""Generate small sound obstructions from retained directed arrow types."""

from collections import Counter, defaultdict
from itertools import combinations


def invert_inventory(p, image, translation_only):
    """Check necessary closed-orbit counts and longest open path."""
    closed, longest, visited = Counter(), 0, set()
    for start in image.keys() - set(image.values()):
        end, size = start, 1
        while end in image:
            visited.add(end)
            end = image[end]
            size += 1
        visited.add(end)
        longest = max(longest, size)
    for start in image.keys() - visited:
        if start in visited:
            continue
        end, size = start, 0
        while end not in visited:
            visited.add(end)
            end = image[end]
            size += 1
        closed[size] += 1
    inventories = [{1: p}, {p: 1}]
    if not translation_only:
        inventories.extend({1: 1, d: (p - 1) // d}
                           for d in range(2, p) if (p - 1) % d == 0)
    return not any(
        all(cycles.get(d, 0) >= count for d, count in closed.items())
        and (not longest or any(d >= longest and count > closed[d]
                                for d, count in cycles.items()))
        for cycles in inventories
    )


def actions_for(types, retained):
    actions = defaultdict(dict)
    for j in retained:
        passage, a, b = types[j]
        for move, source, target in ((passage, a, b), (-passage, b, a)):
            old = actions[move].get(source)
            if old is not None and old[0] != target:
                return None, {"kind": "clash", "core": sorted((old[1], j))}
            actions[move][source] = target, j
    return actions, None


def word_inventory(types, retained, p, depth_limit, deadline=lambda: None,
                   composition=False):
    """Yield every comparison/cycle proof encountered in breadth-first order."""
    actions, clash = actions_for(types, retained)
    if clash:
        yield clash
        return
    labels = sorted({x for j in retained for x in types[j][1:]})
    identity = {x: (x, 0) for x in labels}
    moves = sorted(actions)
    ids = (8, 14, 17) if composition else sorted({abs(k) for k in moves})
    axes = {move: (0, 1) if composition and abs(move) == 10 else (ids.index(abs(move)),)
            for move in moves}
    zeros = (0,) * len(ids)
    frontier = [((), identity, zeros)]
    previous = list(frontier)
    observed_images = {tuple((x, x) for x in labels)}
    agreement_index = defaultdict(list)
    for x in labels:
        agreement_index[x, x].append(0)
    for _ in range(depth_limit):
        following = []
        for parent, partial, sig in frontier:
            deadline()
            for move in moves:
                if parent and move == -parent[-1]:
                    continue
                table = actions[move]
                current_sig = list(sig)
                for axis in axes[move]:
                    current_sig[axis] += 1 if move > 0 else -1
                current_sig = tuple(current_sig)
                current = {}
                for start, (end, mask) in partial.items():
                    if end in table:
                        target, index = table[end]
                        current[start] = target, mask | (1 << index)
                if len(current) < 2:
                    continue
                key = tuple((x, end) for x, (end, _) in current.items())
                if key in observed_images:
                    continue
                observed_images.add(key)
                word = parent + (move,)
                following.append((word, current, current_sig))
                image = {start: item[0] for start, item in current.items()}
                translation_only = current_sig == zeros
                if invert_inventory(p, image, translation_only):
                    for x in tuple(image):
                        candidate = dict(image)
                        del candidate[x]
                        if invert_inventory(p, candidate, translation_only):
                            image = candidate
                    mask = 0
                    for x in image:
                        mask |= current[x][1]
                    yield {"kind": "cycle", "words": [word],
                           "starts": list(image), "core": bit_indices(mask)}
                candidates = Counter()
                for x, (y, _) in current.items():
                    candidates.update(agreement_index[x, y])
                for index, n in candidates.items():
                    old_word, old, old_sig = previous[index]
                    needed = 1 if old_sig == current_sig else 2
                    if n < needed:
                        continue
                    equal, different = [], []
                    for x, (y, mask) in current.items():
                        if x in old:
                            z, old_mask = old[x]
                            choices = equal if y == z else different
                            choices.append((mask | old_mask, x))
                    if not different:
                        continue
                    # Select from complete path sets; the fewest observed
                    # arrows gives a smaller branching core.
                    best = min((bin(mask | wrong).count("1"), mask | wrong, (*xs, x))
                               for agrees in combinations(equal, needed)
                               for mask, xs in [merge(agrees)]
                               for wrong, x in different)
                    yield {"kind": "compare", "words": [old_word, word],
                           "starts": list(best[2]), "core": bit_indices(best[1])}
                k = len(previous)
                for x, (y, _) in current.items():
                    agreement_index[x, y].append(k)
                previous.append((word, current, current_sig))
        frontier = following


def merge(rows):
    mask = 0
    labels = []
    for path_mask, label in rows:
        mask |= path_mask
        labels.append(label)
    return mask, labels


def bit_indices(mask):
    while mask:
        bit = mask & -mask
        yield_index = bit.bit_length() - 1
        mask ^= bit
        yield yield_index


def find_core(types, retained, p, depth_limit=6):
    for proof in word_inventory(types, retained, p, depth_limit):
        proof["core"] = list(proof["core"])
        return proof
    return None
