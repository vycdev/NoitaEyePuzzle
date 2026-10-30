"""Literal table simulator and independent full product-state checker.

This module deliberately has no group/domain imports. JSON tables are its only
machine interface. Path counts use actual ordered state pairs, not relative S3.
"""
from collections import Counter, deque
from itertools import product


def trace(machine, word, start=0, after=False):
    e, t = machine['outputs'], machine['transitions']
    states, out = [start], []
    for x in word:
        if after:
            out.append(e[t[states[-1]][x]][x])
        else:
            out.append(e[states[-1]][x])
        states.append(t[states[-1]][x])
    return {'states': states, 'outputs': out}


def distinguish(machine, p, q):
    """Shortest lexicographic common word with different literal outputs."""
    e, t = machine['outputs'], machine['transitions']
    todo = deque([(p, q, ())])
    seen = {(p, q)}
    while todo:
        a, b, word = todo.popleft()
        for x in range(machine['inputs']):
            w = word + (x,)
            if e[a][x] != e[b][x]:
                return list(w)
            nxt = t[a][x], t[b][x]
            if nxt not in seen:
                seen.add(nxt)
                todo.append((*nxt, w))
    return None


def validate(machine):
    e, t, oa, sa = (machine[k] for k in
                     ['outputs', 'transitions', 'output_action', 'state_action'])
    n, m, y = len(e), machine['inputs'], machine['labels']
    reach_sets = []
    for initial in range(n):
        seen, todo = {initial}, [initial]
        while todo:
            p = todo.pop()
            for q in t[p]:
                if q not in seen:
                    seen.add(q)
                    todo.append(q)
        reach_sets.append(seen)
    faithful = len({tuple(a) for a in oa}) == len(oa)
    nonabelian = any([a[b[z]] for z in range(y)] != [b[a[z]] for z in range(y)]
                     for a in oa for b in oa)
    # Independent permutation-group closure and compatibility of the two actions.
    group_ok = (all(sorted(p)==list(range(y)) for p in oa) and
                all(sorted(p)==list(range(n)) for p in sa) and
                len(oa)==len(sa)==6 and len({tuple(p) for p in sa})==6)
    if group_ok:
        for a in range(6):
            for b in range(6):
                state_product=[sa[a][sa[b][p]] for p in range(n)]
                if state_product not in sa:
                    group_ok=False
                    continue
                c=sa.index(state_product)
                if [oa[a][oa[b][z]] for z in range(y)]!=oa[c]:
                    group_ok=False
    return {
        'six_states': n == 6,
        'faithful': faithful,
        'nonabelian_image': nonabelian,
        'global_group_action': group_ok,
        'regular_state_action': all({a[p] for a in sa}==set(range(n)) for p in range(n)),
        'reachable': len(reach_sets[0]) == n,
        'future_coverage': all({e[p][x] for p in rs for x in range(m)} == set(range(y))
                               for rs in reach_sets),
        'injective_banks': all(len(set(row)) == m for row in e),
        'no_doubles': all(e[p][x] != e[t[p][x]][z]
                          for p in range(n) for x in range(m) for z in range(m)),
        'covariance': all(e[sa[a][p]][x] == oa[a][e[p][x]] and
                          t[sa[a][p]][x] == sa[a][t[p][x]]
                          for a in range(len(sa)) for p in range(n) for x in range(m)),
        'observable': all(distinguish(machine, p, q) is not None
                           for p in range(n) for q in range(p)),
        'same_input_bijective': all(len({t[p][x] for p in range(n)}) == n
                                    for x in range(m)),
    }


def add(bucket, key, count, word):
    old = bucket.get(key)
    if old is None:
        bucket[key] = count, word
    else:
        bucket[key] = old[0] + count, min(old[1], word)


def physical_dp(machine, depth):
    e, t, m = machine['outputs'], machine['transitions'], machine['inputs']
    result, witnesses = Counter(), {}

    def emit(key, count, word):
        result[key] += count
        if key not in witnesses or word < witnesses[key]:
            witnesses[key] = word

    # Common suffix: output-event absorption; K classification stays fixed.
    cur = {}
    for a in range(m):
        for b in range(m):
            if a != b:
                add(cur, (t[0][a], t[0][b]), 1, ((a, b),))
    for lag in range(1, depth + 1):
        nxt = {}
        for (p, q), (count, word) in cur.items():
            for x in range(m):
                w = word + ((x, x),)
                if e[p][x] == e[q][x]:
                    emit(f'C:K={1 if p == q else "inf"}:R={lag}', count, w)
                else:
                    add(nxt, (t[p][x], t[q][x]), count, w)
        cur = nxt
    for (p, q), (count, word) in cur.items():
        emit(f'C:K={1 if p == q else "inf"}:R=inf', count, word)

    # Divergent source: absorb on first positive state equality.
    cur = {(0, 0, 0): (1, ())}
    for tick in range(depth):
        nxt = {}
        for (p, q, first), (count, word) in cur.items():
            for a in range(m):
                for b in range(m):
                    if tick == 0 and a == b:
                        continue
                    w = word + ((a, b),)
                    r = first
                    if tick > 0 and not r and e[p][a] == e[q][b]:
                        r = tick
                    pp, qq = t[p][a], t[q][b]
                    if pp == qq:
                        emit(f'D:K={tick+1}:R={r or tick+1}', count, w)
                    else:
                        add(nxt, (pp, qq, r), count, w)
        cur = nxt
    for (p, q, first), (count, word) in cur.items():
        emit(f'D:K=inf:R={first or "inf"}', count, word)
    return dict(sorted(result.items())), {k: list(v) for k, v in sorted(witnesses.items())}


def literal(machine, depth):
    """No state compression or group products: enumerate actual source paths."""
    m = machine['inputs']
    counts, witnesses = Counter(), {}

    def record(key, path):
        counts[key] += 1
        if key not in witnesses or path < witnesses[key]:
            witnesses[key] = path

    forks = [(a, b) for a in range(m) for b in range(m) if a != b]
    for fork in forks:
        for suffix in product(range(m), repeat=depth):
            path = (fork,) + tuple((x, x) for x in suffix)
            left = trace(machine, [a for a, b in path])
            right = trace(machine, [b for a, b in path])
            rr = next((r for r in range(1, depth+1)
                       if left['outputs'][r] == right['outputs'][r]), None)
            k = 1 if left['states'][1] == right['states'][1] else 'inf'
            # Event-prefix counting: enumerate each prefix once, not all extensions.
            if rr is None:
                record(f'C:K={k}:R=inf', path)
            elif all(x == 0 for x in suffix[rr:]):
                record(f'C:K={k}:R={rr}', path[:rr+1])

    def walk(path):
        left = trace(machine, [a for a, b in path])
        right = trace(machine, [b for a, b in path])
        k = len(path)
        rr = next((r for r in range(1, k)
                   if left['outputs'][r] == right['outputs'][r]), None)
        if left['states'][-1] == right['states'][-1]:
            record(f'D:K={k}:R={rr or k}', path)
        elif k == depth:
            record(f'D:K=inf:R={rr or "inf"}', path)
        else:
            for a in range(m):
                for b in range(m):
                    walk(path + ((a, b),))
    for fork in forks:
        walk((fork,))
    return dict(sorted(counts.items())), {k: list(v) for k, v in sorted(witnesses.items())}
