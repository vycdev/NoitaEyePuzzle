"""Physical input schema and canonical output only; no counting algorithm."""
import hashlib
import json
from math import factorial


def canonical(x):
    return (json.dumps(x, sort_keys=True, separators=(',', ':'))+'\n').encode()


def digest(x):
    return hashlib.sha256(x).hexdigest()


def constants(n):
    c = (n-1)*factorial(n-1)
    return c, 1 << (c.bit_length()-1)


def normalize(q):
    n, p, s, crop, names = (q[k] for k in ('n', 'enter', 'start', 'crop', 'names'))
    if not (isinstance(n, int) and n >= 3 and isinstance(p, int) and 0 <= p < n
            and isinstance(s, int) and 0 <= s <= n and isinstance(crop, list)
            and s+len(crop) <= n and sorted(names) == list(range(n))):
        return None, 'BOUNDARY_OR_CONTEXT'
    inv = {a: i for i, a in enumerate(names)}
    if any(a not in inv for a in crop) or (q['anchor'] is not None and q['anchor'] not in inv):
        return None, 'LABEL_RANGE'
    fixed = [None]*n
    for i, a in enumerate(crop, s):
        fixed[i] = (inv[a]-p) % n
    if q['anchor'] is not None:
        a = (inv[q['anchor']]-p) % n
        if fixed[-1] is not None and fixed[-1] != a:
            return None, 'SLOT_CONFLICT'
        fixed[-1] = a
    used = [x for x in fixed if x is not None]
    if len(set(used)) != len(used):
        return None, 'REPEATED_COORDINATE'
    if fixed[0] == 0:
        return None, 'FIRST_ZERO'
    return fixed, None


def result(q, fixed, error, count=0, broad=0, minimum=None, rank=None):
    supported = count > 0
    witness = None if not supported else [q['names'][(q['enter']+a) % q['n']] for a in minimum]
    return {'fixed': fixed, 'error': error, 'count': str(count), 'broad': str(broad),
            'status': 'SUPPORTED' if supported else 'ZERO',
            'minimum': minimum, 'minimum_rank': None if rank is None else str(rank),
            'witness': witness}


def pair(q, solve):
    frames = q['frames']
    assert len(frames) == 2 and frames[0]['n'] == frames[1]['n']
    assert frames[0]['names'] == frames[1]['names']
    f = dict(frames[0])
    carry = frames[1]['names'][frames[1]['enter']]
    conflict = f['anchor'] is not None and f['anchor'] != carry
    f['anchor'] = carry
    a, b = solve(f), solve(frames[1])
    count = 0 if conflict else int(a['count'])*int(b['count'])
    return {'count': str(count), 'status': 'SUPPORTED' if count else 'ZERO',
            'carry_anchor': carry, 'anchor_conflict': conflict, 'parts': [a, b]}
