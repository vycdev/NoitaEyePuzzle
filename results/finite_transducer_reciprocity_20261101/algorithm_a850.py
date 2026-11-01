"""Composition BFS A; independently authored physical implementation."""
from collections import deque


def decide(m, z):
    reset = (m['reset'], m['reset'])
    paths = {reset: ()}
    queue = deque([reset]); edges = []; witness = None
    while queue:
        q, r = queue.popleft()
        for a in range(m['A']):
            b = m['pi'][q][a]; c = m['pi'][r][b]
            nxt = (m['delta'][q][a], m['delta'][r][b])
            z.add('visits'); z.add('transitions', 2); z.add('labels', 6)
            edges.append([q, r, a, b, c, *nxt])
            if c != a and witness is None:
                witness = list(paths[(q, r)] + (a,))
            if nxt not in paths:
                paths[nxt] = paths[(q, r)] + (a,)
                queue.append(nxt)
    return dict(verdict='YES' if witness is None else 'NO', witness=witness,
                pairs=[list(x) for x in sorted(paths)], edges=sorted(edges),
                parents=[[q, r, list(paths[(q, r)])] for q, r in sorted(paths)],
                unreachable=[[q, r] for q in range(m['Q']) for r in range(m['Q']) if (q, r) not in paths])


def forward(m, x, z, updates=None):
    z.path(len(x)); q = m['reset']; p = 0
    states = [q]; coords = [p]; output = []
    for i, a in enumerate(x):
        b = m['pi'][q][a]
        p = (p+1+b) % m['N']
        q = m['delta'][q][a if updates is None else updates[i]]
        output.append(b); states.append(q); coords.append(p)
    return dict(src=list(x), out=output, states=states, coords=coords)


def inverse(m, wire, z, mutant=False):
    z.path(len(wire)-1); q = m['reset']; states = [q]; bs = []; recovered = []
    for old, new in zip(wire, wire[1:]):
        b = (new-old-1) % m['N']
        if b >= m['A']:
            raise ValueError('physical carrier alphabet')
        a = m['pi'][q].index(b)
        q = m['delta'][q][b if mutant else a]
        bs.append(b); recovered.append(a); states.append(q)
    return dict(src=bs, out=recovered, states=states, coords=list(wire))


def trace(m, x, z, mutation):
    f = forward(m, x, z)
    s = forward(m, f['out'], z, x if mutation == 'second' else None)
    inv = inverse(m, f['coords'], z, mutation == 'inverse')
    replay = forward(m, inv['out'], z)
    return dict(model=m['id'], word=list(x), first=f, second=s, inverse=inv, replay=replay,
                reciprocal=s['out'] == list(x), invertible=inv['out'] == list(x),
                replay_ok=replay['coords'] == f['coords'])
