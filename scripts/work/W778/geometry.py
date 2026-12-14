"""Follow-up 4: U1 adjacent starts as translations of U0 triples."""
from collections import defaultdict
import time

import numpy as np
from common import (X, E, DK, L, NEXT, P, Q, C, SPEC, ref_trace,
                    TMP, output, rng, LEN)


def tail(deck, f):
    b = list(deck)
    for g in ([66,5] if f==3 else [5]):
        i = b.index(g)
        b[0], b[i] = b[i], b[0]
    assert b[0] == 5
    return b[1:]


def canonical():
    u = ref_trace(E,SPEC['D9.F2U0'])
    basis = tail(DK['D9'],2)
    groups = defaultdict(list)
    for z in NEXT:
        p,q,c = map(int,(P[z],Q[z],C[z]))
        # At c3 two panels are either ineligible or splitting on identical states.
        if c==3:
            assert X.FD[p][q]==3 and E[p][c]!=E[q][c]
            continue
        a,b = [tuple(u[i,c-1:c+2].tolist()) for i in (p,q)]
        groups[(c,*sorted((a,b)))].append((p,q))
    return groups, basis


def banks(heads,f,basis):
    # Tail relabellings old slot -> new slot, after the common c2.
    b = heads.copy()
    i = np.arange(len(b))
    for g in ([66,5] if f==3 else [5]):
        j = (b==g).argmax(1)
        b[i,j] = b[:,0]
        b[:,0] = g
    inv = np.empty_like(b)
    inv[i[:,None],b] = np.arange(83,dtype=b.dtype)
    return (inv[:,basis]-1).T.copy()


def physical(deck, f, u, basis):
    decks = {'D9':list(map(int,deck))}
    name = f'D9.F{f}U1'
    r = ref_trace(E,SPEC[name],decks)
    a = ref_trace(E,SPEC[name[:-1]+'0'],decks)
    rule = np.array([tail(deck,f).index(v) for v in basis])
    for n,raw,y,base in zip(LEN,a,r,u):
        assert np.array_equal(raw[3:n],rule[base[3:n]])
        assert np.array_equal(y[4:n],(np.diff(raw[3:n])-1)%82)
    hits = set()
    grouped = set()
    for z in NEXT:
        p,q,c = map(int,(P[z],Q[z],C[z]))
        if np.array_equal(r[p,c:c+2],r[q,c:c+2]):
            assert c>3
            hits.add((p,q,c))
            a0,b0 = sorted(tuple(a[j,c-1:c+2].tolist()) for j in (p,q))
            grouped.add((c,a0,b0))
    return len(hits),len(grouped)


def main():
    t0 = time.perf_counter()
    groups, basis = canonical()
    u = ref_trace(E,SPEC['D9.F2U0'])
    triples = sorted({t for c,a,b in groups for t in (a,b)})
    tid = {t:i for i,t in enumerate(triples)}
    left,right = np.array([(tid[a],tid[b]) for c,a,b in groups]).T
    t1,t2,t3 = np.array(triples).T
    weights = np.array(list(map(len,groups.values())),np.int16)
    def compute(table):
        # Difference residues encode increments irrespective of the tail offset at c-1.
        z = ((table[t2]-table[t1])%82)*82 + (table[t3]-table[t2])%82
        eq = z[left]==z[right]
        return np.stack([(eq*weights[:,None]).sum(0),eq.sum(0)],1),eq

    def assess(heads,verify):
        out = []
        for f in (2,3):
            a = banks(heads,f,basis)
            samples,hits = compute(a)
            out.append(samples)
            for i in range(verify):
                assert physical(heads[i],f,u,basis)==tuple(samples[i])
        return np.stack(out,axis=1)

    eye = []
    matches = {}
    for dn,deck in DK.items():
        scores = assess(np.array([deck],np.int16),1)[0]
        eye.append(scores)
        for f in (2,3):
            layout = banks(np.array([deck],np.int16),f,basis)
            _,eq = compute(layout)
            rows = []
            for (c,a,b),flag in zip(groups,eq[:,0]):
                if not flag:
                    continue
                triples_here = [layout[list(t),0] for t in (a,b)]
                shifts = (triples_here[0]-triples_here[1])%82
                assert len(set(shifts))==1
                rows.append(dict(c=c,pairs=[[L.SHORT[i],L.SHORT[j]] for i,j in groups[c,a,b]],
                                 U0=[t.tolist() for t in triples_here],delta=int(shifts[0])))
            matches[f'{dn}.F{f}U1'] = rows
    eye = np.array(eye)
    threshold = eye.max((0,1))
    print(len(groups),len(triples),matches,flush=True)
    g = np.random.default_rng(rng('geometry').getrandbits(128))
    null = []
    rejected = 0
    for start in range(0,99999,500):
        n = min(500,99999-start)
        # Uniform permutations of D's first 74 cards (D9 has the same head set).
        b = np.tile(np.array(DK['D'],np.int16),(2*n,1))
        b[:,:74] = g.permuted(b[:,:74],axis=1)
        bad = b[:,0]==66
        while bad.any():
            rejected += int(bad.sum())
            b[bad,:74] = g.permuted(b[bad,:74],axis=1)
            bad = b[:,0]==66
        arr = assess(b,64 if start==0 else 0).reshape(n,2,2,2)
        null.append(arr.max((1,2)))
    joint = np.concatenate(null)
    exact = np.load(TMP/'exact.npy')[:,:,1].max(1)
    ge = (joint>=threshold).sum(0).tolist() + [int((exact>=threshold[0]).sum())]
    p = [(v+1)/n for v,n in zip(ge,(100000,100000,10000))]
    res = dict(raw_distinct_eye=eye.tolist(), groups=len(groups), triples=len(triples), matches=matches,
               rejected=rejected, ge=ge, plus_one=p, bonf=[min(1,x*3) for x in p],
               hist=[np.bincount(v).tolist() for v in joint.T], seconds=time.perf_counter()-t0)
    print(res)
    output('geometry',res)


if __name__ == '__main__':
    main()
