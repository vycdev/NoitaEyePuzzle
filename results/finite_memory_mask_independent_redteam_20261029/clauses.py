"""Step292 route B: deadline DP for positive window clauses after zero elimination.

State is the set of satisfied, not-yet-expired clauses, not a physical register.
The certificate lists every reachable state, every legal edge, and path polynomials.
"""
def add(a, b, shift=0):
    for e, c in enumerate(b):
        if c and e+shift < len(a):
            a[e+shift] += c

def product(a, b, m, shift=0):
    c = [0]*(m+1)
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):
                if y and i+j+shift <= m:
                    c[i+j+shift] += x*y
    return c

def solve(n, prefix, k, timing, target):
    m = n-prefix; windows = []; forbidden = {}; positives = []
    lag = int(timing == 'OLD')
    for t in range(n):
        upper = t-lag; lower = upper-k+1
        w = [j-prefix for j in range(max(prefix,lower), min(n-1,upper)+1)]
        windows.append(w)
        if (target >> t) & 1:
            positives.append((t,w))
        else:
            for j in w:
                forbidden.setdefault(j,t)
    clauses = [(t,[j for j in w if j not in forbidden]) for t,w in positives]
    common = {'windows': windows, 'forbidden_reasons': {str(j):t for j,t in sorted(forbidden.items())},
              'clauses': [{'output':t, 'variables':w} for t,w in clauses]}
    for t,w in clauses:
        if not w:
            return {'poly':[0]*(m+1), 'incidence':[0]*m,
                    'degree_incidence':[[0]*(m+1) for _ in range(m)],
                    'certificate': dict(common, kind='empty_clause', output=t), 'examples': []}
    incident = [0]*m; expires = [0]*m
    for c,(_,w) in enumerate(clauses):
        for j in w:
            incident[j] |= 1 << c
        expires[max(w)] |= 1 << c
    levels = [{0:[1]+[0]*m}]; edges = []
    for j in range(m):
        nextlevel = {}; ed = []
        for s,v in sorted(levels[-1].items()):
            for b in (0,1):
                if b and j in forbidden:
                    continue
                sat = s | (incident[j] if b else 0)
                if sat & expires[j] != expires[j]:
                    continue
                dest = sat & ~expires[j]
                ed.append([s,b,dest])
                add(nextlevel.setdefault(dest,[0]*(m+1)),v,b)
        levels.append(nextlevel); edges.append(ed)
    assert set(levels[-1]) == {0}
    poly = levels[-1][0]
    backwards = [None]*(m+1); backwards[m] = {0:[1]+[0]*m}
    for j in range(m-1,-1,-1):
        back = {s:[0]*(m+1) for s in levels[j]}
        for s,b,d in edges[j]:
            add(back[s],backwards[j+1][d],b)
        backwards[j] = back
    di = []
    for j in range(m):
        z = [0]*(m+1)
        for s,b,d in edges[j]:
            if b:
                add(z,product(levels[j][s],backwards[j+1][d],m,1))
        di.append(z)
    examples = []
    # Produce one exact-degree path at each extremum, never a guessed witness.
    for degree in sorted({next(e for e,c in enumerate(poly) if c), max(e for e,c in enumerate(poly) if c)}):
        s = 0; remaining = degree; mask = 0
        for j in range(m):
            for src,b,d in edges[j]:
                if src == s and remaining >= b and backwards[j+1][d][remaining-b]:
                    mask |= b << j; remaining -= b; s = d; break
            else:
                raise AssertionError('missing path')
        assert remaining == 0
        examples.append(mask)
    certificate = dict(common, kind='deadline_dp',
                       levels=[{str(s):v for s,v in sorted(layer.items())} for layer in levels], edges=edges)
    return {'poly':poly, 'incidence':list(map(sum,di)), 'degree_incidence':di,
            'certificate':certificate, 'examples':examples}
