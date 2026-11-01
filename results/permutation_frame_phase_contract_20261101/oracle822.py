"""Independent constrained full-frame completion and PF inversion-count replay.

Tiny membership enumerates physical permutations, not the phase theorem.
Native membership uses an exact constrained permutation DFS, without a cap.
No imports of the primary model or reads of its outputs.
"""
from itertools import permutations
from functools import lru_cache
from math import factorial


@lru_cache(None)
def tours(n):
    assert n <= 4
    return tuple(permutations(range(n)))


def constrained(n, fixed, forbidden_first=None, forbidden_last=None):
    """Yield complete permutations lexicographically, with no guessed truncation."""
    if n <= 4:
        for p in tours(n):
            if p[0] == forbidden_first or p[-1] == forbidden_last:
                continue
            if all(p[i] == x for i, x in fixed.items()):
                yield p
        return
    if len(set(fixed.values())) != len(fixed):
        return
    reserved = set(fixed.values())
    prefix, used = [], set()
    def dfs(i):
        if i == n:
            yield tuple(prefix)
            return
        candidates = (fixed[i],) if i in fixed else range(n)
        for x in candidates:
            if x in used or (i not in fixed and x in reserved):
                continue
            if (i == 0 and x == forbidden_first) or (i == n-1 and x == forbidden_last):
                continue
            used.add(x)
            prefix.append(x)
            yield from dfs(i+1)
            prefix.pop()
            used.remove(x)
    yield from dfs(0)


def phase(w, n, s):
    frames = max(1, (s+len(w)+n-1)//n) if w else 1
    constraints = [{} for _ in range(frames)]
    for i, x in enumerate(w):
        f, at = divmod(s+i, n)
        constraints[f][at] = x
    chosen = []
    def chain(f):
        if f == frames:
            return list(chosen)
        previous = chosen[-1][-1] if chosen else None
        for p in constrained(n, constraints[f], forbidden_first=previous):
            chosen.append(p)
            found = chain(f+1)
            if found is not None:
                return found
            chosen.pop()
        return None
    completed = chain(0)
    # Physical candidates enforce within-frame inventory and interframe boundaries.
    if completed is not None:
        core = [x for p in completed for x in p]
        left = list(next(constrained(n, {}, forbidden_last=core[0])))
        right = list(next(constrained(n, {}, forbidden_first=core[-1])))
        return {'s': s, 'ok': True, 'certificate': {'kind': 'extension',
                'core': core, 'left': left, 'right': right}}
    # Extract a small independently checkable contradiction from failed constraints.
    for i in range(len(w)-1):
        if w[i] == w[i+1]:
            return {'s': s, 'ok': False, 'certificate': {'kind': 'adjacent', 'sites': [i, i+1]}}
    for j in range(len(w)):
        for i in range(j):
            if w[i] == w[j] and (s+i)//n == (s+j)//n:
                return {'s': s, 'ok': False, 'certificate': {'kind': 'same_frame', 'sites': [i, j]}}
    raise AssertionError('MISSING_EXTENSION_CONDITION')


def encode(ranks, n, entering=0):
    answer, cursor = [], entering
    for value in ranks:
        assert 0 <= value < 2**(((n-1)*factorial(n-1)).bit_length()-1)
        f = 1
        while value >= factorial(n-1):
            value -= factorial(n-1)
            f += 1
        base = list(range(f+1, n))+list(range(f))
        order = [f]
        while base:
            branch = factorial(len(base)-1)
            index = 0
            while value >= branch:
                value -= branch
                index += 1
            order.append(base[index])
            base = base[:index]+base[index+1:]
        emitted = [(x+cursor) % n for x in order]
        answer.extend(emitted)
        cursor = emitted[-1]
    return answer


def decode(out, n, entering=0):
    assert not len(out) % n
    answer, previous = [], entering
    for start in range(0, len(out), n):
        rel = [(v-previous) % n for v in out[start:start+n]]
        assert sorted(rel) == list(range(n)) and rel[0] != 0
        order = list(range(rel[0]+1, n))+list(range(rel[0]))
        indices = [order.index(v) for v in rel[1:]]
        rank = (rel[0]-1)*factorial(n-1)
        for i, x in enumerate(indices):
            rank += sum(y < x for y in indices[i+1:])*factorial(n-2-i)
        assert rank < 2**(((n-1)*factorial(n-1)).bit_length()-1)
        answer.append(rank)
        previous = out[start+n-1]
    return answer


def relabelling(a, b, n):
    assert len(a) == len(b)
    images = []
    for x in range(n):
        ys = {b[i] for i, v in enumerate(a) if v == x}
        if len(ys) != 1:
            return None
        images.append(next(iter(ys)))
    return images if sorted(images) == list(range(n)) else None
