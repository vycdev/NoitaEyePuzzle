"""Independent physical-card verifier and exact all-word equivalence certificate."""
from __future__ import annotations
from collections import deque
from itertools import combinations, product


def encrypt(key, text):
    deck = key['D'][:]
    ct = []
    for a in text:
        ct.append(deck[key['r'][a]])
        deck = [deck[p] for p in key['U'][a]]
    return ct


def decrypt(key, ct):
    # Track physical card positions, rather than copying a deck as encrypt does.
    n = len(key['D'])
    positions = [0]*n
    for p, c in enumerate(key['D']):
        positions[c] = p
    inverse = []
    for u in key['U']:
        inv = [0]*n
        for p, q in enumerate(u):
            inv[q] = p
        inverse.append(inv)
    r_inv = {p: a for a, p in enumerate(key['r'])}
    out = []
    for c in ct:
        a = r_inv.get(positions[c])
        if a is None:
            return out, False
        out.append(a)
        positions = [inverse[a][p] for p in positions]
    return out, True


def equivalent(left, right):
    """BFS of synchronized site pairs, at most N*N states.

    Output after a history w is D U_w r[a]. All reversed words are also words,
    so closing reader pairs under simultaneous U covers precisely the required
    all-word output tests. Distinct initial card labels make this an exact test.
    """
    queue = deque(zip(left['r'], right['r']))
    seen = set(queue)
    while queue:
        x, y = queue.popleft()
        if left['D'][x] != right['D'][y]:
            return {'equivalent': False, 'pairs': len(seen), 'witness_pair': [x, y]}
        for u, v in zip(left['U'], right['U']):
            pair = u[x], v[y]
            if pair not in seen:
                seen.add(pair); queue.append(pair)
    return {'equivalent': True, 'pairs': len(seen)}


def permutation(p):
    return sorted(p) == list(range(len(p)))


def cycle_count(p):
    seen = set(); count = 0
    for x in range(len(p)):
        if x in seen:
            continue
        count += 1
        while x not in seen:
            seen.add(x); x = p[x]
    return count


def legal(key, m, law):
    n = len(key['D']); r = key['r']; u = key['U']
    basic = (permutation(key['D']) and len(set(r)) == len(r)
             and all(0 <= x < n for x in r) and all(permutation(x) for x in u)
             and all(row[b] != r[a] for a, row in enumerate(u) for b in r))
    if not basic:
        return {'legal': False, 'reason': 'permutation/bank/no-double'}
    if law == 'full':
        return {'legal': True, 'reason': 'full permutation law'}
    # A generic returned action tuple needs its own decomposition certificate.
    # Try its row-wise plurality shared step; this uses no planted answer.
    if 'S' in key:
        s = key['S']
    else:
        s = [min(range(n), key=lambda y: (-sum(row[x] == y for row in u), y))
             for x in range(n)]
    def check(s):
        if not permutation(s) or cycle_count(s) != 1 or any(s[b] in r for b in r):
            return None
        inv = [s.index(i) for i in range(n)]
        distances = [n-cycle_count([inv[y] for y in row]) for row in u]
        # Minimum transposition length is N-#cycles; equal pairs pad to m.
        if all(d <= m and (m-d) % 2 == 0 for d in distances):
            return {'legal': True, 'reason': 'exact transposition-length/parity certificate',
                    'S': s, 'distances': distances}
    certificate = check(s)
    if certificate:
        return certificate
    if 'S' not in key and m <= 2:
        # Complete tiny fallback: S differs from U0 by exactly m transpositions.
        swaps = list(combinations(range(n), 2))
        for seq in product(swaps, repeat=m):
            s = u[0][:]
            for x, y in seq:
                s[x], s[y] = s[y], s[x]
            certificate = check(s)
            if certificate:
                return certificate
    return {'legal': False, 'reason': 'no certified common-cycle decomposition'}


def evaluate(packet, truth, result):
    key = result.get('key')
    if key is None:
        return {'success': False, 'witness': False}
    replay = all(encrypt(key, b['pt']) == b['ct'] for b in packet['known'])
    held, valid = decrypt(key, truth['held_ct'])
    correct = sum(x == y for x, y in zip(held, truth['held_pt']))
    eq = equivalent(key, truth['key'])
    law = legal(key, packet['m'], packet['law'])
    # The model is deterministic and has an injective reader bank: all-word
    # key equivalence makes the plaintext class trivial, hence require exact.
    exact = valid and held == truth['held_pt']
    return {'success': bool(replay and exact and eq['equivalent'] and law['legal']),
            'witness': replay, 'held_valid': valid, 'held_correct': correct,
            'held_total': len(truth['held_pt']), 'held_exact': exact,
            'held_accuracy': correct/len(truth['held_pt']), 'equivalence': eq,
            'legality': law}
