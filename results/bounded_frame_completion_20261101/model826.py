"""Frozen primary recognizer and actual carried PF, no historical imports."""
import math


def certificate(w, n, s):
    for j in range(1, len(w)):
        if w[j] == w[j-1]:
            return {'kind': 'adjacent', 'sites': [j-1, j]}
    seen = {}
    for j, x in enumerate(w):
        key = ((s+j)//n, x)
        if key in seen:
            return {'kind': 'same_frame', 'sites': [seen[key], j]}
        seen[key] = j
    return None


def guards(core, n):
    left, right = list(range(n)), list(range(n))
    if left[-1] == core[0]:
        left[-2], left[-1] = left[-1], left[-2]
    if right[0] == core[-1]:
        right[0], right[1] = right[1], right[0]
    return left, right


def _witness_phase(w, n, s):
    bad = certificate(w, n, s)
    if bad:
        return {'s': s, 'ok': False, 'certificate': bad}
    length = max(n, ((s+len(w)+n-1)//n)*n) if w else n
    core = [None]*length
    core[s:s+len(w)] = w
    for start in range(0, length, n):
        used = set(core[start:start+n])
        missing = iter(x for x in range(n) if x not in used)
        for j in range(start, start+n):
            if core[j] is None:
                core[j] = next(missing)
    left, right = guards(core, n)
    return {'s': s, 'ok': True, 'certificate': {'kind': 'extension',
            'core': core, 'left': left, 'right': right}}


STATS = {'calls': 0, 'arc_scan_operations': 0}


def phase(w, n, s):
    """Primary: next-cut distance in every consecutive-repeat circular arc."""
    assert n >= 3 and 0 <= s < n and all(0 <= x < n for x in w)
    STATS['calls'] += 1
    previous = {}
    allowed = True
    for j, x in enumerate(w):
        STATS['arc_scan_operations'] += 1
        if j and w[j-1] == x:
            allowed = False
        if x in previous:
            i = previous[x]
            gap = j-i
            # First frame cut strictly after site i, without a frame lookup.
            distance = (n-1-s-i) % n+1
            if gap < n and distance > gap:
                allowed = False
        previous[x] = j
    result = _witness_phase(w, n, s)
    assert result['ok'] == allowed, 'ARC_CERTIFICATE_DISAGREEMENT'
    return result


def short_phases(w, n):
    assert len(w) <= n
    if any(a == b for a, b in zip(w, w[1:])):
        return []
    loc = {}
    for i, x in enumerate(w):
        loc.setdefault(x, []).append(i)
    if any(len(v) > 2 for v in loc.values()):
        return []
    pairs = [v for v in loc.values() if len(v) == 2]
    if not pairs:
        return list(range(n))
    low, high = max(v[0]+1 for v in pairs), min(v[1] for v in pairs)
    return sorted(n-c for c in range(low, high+1))


def encode(ranks, n, entering=0):
    k = ((n-1)*math.factorial(n-1)).bit_length()-1
    out, previous = [], entering
    for rank in ranks:
        assert 0 <= rank < 1 << k
        first, rest = divmod(rank, math.factorial(n-1))
        first += 1
        available = [(first+i) % n for i in range(1, n)]
        relative = [first]
        while available:
            q, rest = divmod(rest, math.factorial(len(available)-1))
            relative.append(available.pop(q))
        frame = [(previous+x) % n for x in relative]
        out += frame
        previous = frame[-1]
    return out


def decode(out, n, entering=0):
    assert len(out) % n == 0
    previous, ranks = entering, []
    k = ((n-1)*math.factorial(n-1)).bit_length()-1
    for start in range(0, len(out), n):
        relative = [(x-previous) % n for x in out[start:start+n]]
        assert sorted(relative) == list(range(n)) and relative[0] != 0
        rank = (relative[0]-1)*math.factorial(n-1)
        available = [(relative[0]+i) % n for i in range(1, n)]
        for x in relative[1:]:
            q = available.index(x)
            rank += q*math.factorial(len(available)-1)
            available.pop(q)
        assert rank < 1 << k
        ranks.append(rank)
        previous = out[start+n-1]
    return ranks


def relabelling(a, b, n):
    forward, backward = {}, {}
    for x, y in zip(a, b):
        if (x in forward and forward[x] != y) or (y in backward and backward[y] != x):
            return None
        forward[x], backward[y] = y, x
    assert len(a) == len(b)
    return [forward.get(x) for x in range(n)]
