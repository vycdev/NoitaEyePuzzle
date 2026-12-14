"""A deck-level sensitivity control and its conditional analytic expectation."""
import itertools as it
import time

import numpy as np
from benchmark import (ALPH, CUT, D, ID, LANG, LENS, MAPS, N, REST, W,
                       decode, dump, encrypt, inv, perm, read_books,
                       recount, rng_for, score, summary, windows)
from symmetry import orbit

LEVELS=(0,28,55,83)
JUMP=41


def cycle_order():
    todo=set(ID)
    parts=[]
    while todo:
        x=min(todo)
        part=[]
        while x in todo:
            todo.remove(x)
            part.append(x)
            x=D[x]
        assert x==part[0]
        parts.append(part)
    parts.sort(key=len,reverse=True)
    assert list(map(len,parts))==[79,4]
    return np.array(sum(parts,[]),dtype='u1')


def retained(W0,h):
    """Average simultaneous relabelling over the random unpreserved subset."""
    w=np.array(W0,float)
    np.fill_diagonal(w,0)
    n=len(w)
    m=n-h
    if m<2:
        return w
    k=n-2
    degree=w.sum(axis=1)
    incident=degree[:,None]+degree[None,:]-2*w
    neither=w.sum()-2*incident-2*w
    # Conditional numerators for 11, 10+01 and 00 preserved endpoints.
    both=h*(h-1)*w
    one=h*(2*w+(m-1)*incident/k)
    zero=2*w+2*(m-2)*incident/k+(m-2)*(m-3)*neither/(k*(k-1))
    v=(both+one+zero)/(n*(n-1))
    np.fill_diagonal(v,0)
    assert abs(v.sum()-w.sum())<1.e-7
    return v


def finite():
    n=6
    w=np.array([[i*j+i+j if i!=j else 0 for j in range(n)] for i in range(n)])
    tests=0
    for h in range(n+1):
        brute=[]
        for change in it.combinations(range(n),n-h):
            for ordering in it.permutations(change):
                p=list(range(n))
                for i,x in zip(change,ordering):
                    p[i]=x
                brute.append(w[np.ix_(p,p)])
        assert np.allclose(retained(w,h),np.mean(brute,axis=0))
        tests+=len(brute)
    return tests


def per_edge(weights,h,n,labels):
    # At a common phase, equal letters use one index twice, unequal letters
    # use a uniform ordered pair of distinct indices in the read block.
    mat=retained(weights,h)
    values=np.zeros((n,n))
    for phase in range(83):
        u=(phase+np.arange(n))%83
        values+=mat[np.ix_(labels[u],labels[(u+JUMP)%83])]
    same=np.trace(values)/(83*n)
    different=(values.sum()-np.trace(values))/(83*n*(n-1))
    return np.array([same,different])


def bank(rng,h,n,labels):
    change=perm(rng,83)[h:]
    order=labels.copy()
    idx=list(change)
    if idx:
        order[idx]=rng.permutation(order[idx])
    z=np.frombuffer(inv(D),'u1')[order]
    q=np.zeros(83,dtype='u1')
    q[z]=np.roll(z,-JUMP)
    origin=int(rng.integers(83))
    read_idx=(origin+np.frombuffer(perm(rng,n),'u1').astype(int))%83
    read=z[read_idx].tobytes()
    row=q.tobytes()
    assert sorted(row)==list(ID) and set(read).isdisjoint(q[list(read)])
    # Closed form for all letters and times, no moving deck in verifier.
    lookup=z[(read_idx[None,:]+JUMP*np.arange(max(LENS))[:,None])%83]
    return read,[row]*n,lookup


def control(books,si,li,labels):
    n=len(ALPH[li])
    h=LEVELS[si]
    pairs=[]
    equal=0
    hits=np.zeros(12,int)
    for r in range(N):
        rng=rng_for(5,si,li,r)
        text=windows(rng,books[li])
        read,rows,lookup=bank(rng,h,n,labels)
        ctrl=perm(rng,74).translate(D+REST)+D[74:]
        assert ctrl[74:]==D[74:] and sorted(ctrl)==list(ID)
        equal+=sum(x==y for i,k in CUT.items() for x,y in zip(text[i][k-1:],text[i][k:]))
        totals=[]
        path=[lookup[np.arange(length),np.frombuffer(x,'u1')].tobytes()
              for length,x in zip(LENS,text)]
        for deck in (D,ctrl):
            wire=encrypt(deck,read,rows,text,False)
            assert decode(deck,read,rows,wire)==text
            assert wire==[v.translate(deck+REST) for v in path]
            totals.append(score(wire))
            if deck==D:
                hits+=recount(wire)[0]
        pairs.append(tuple(totals))
    assert hits.sum()==sum(d for d,_ in pairs)
    if h==83:
        assert hits[:6].sum()==0
    res=summary(pairs)
    # Shuffle D's head labels only. This is equivalent to permuting the
    # rows and columns indexed by these labels prior to taking expectations.
    counts=np.array([equal/N,817-equal/N])
    mu_d=per_edge(W,h,n,labels)
    mu_c=per_edge(orbit(W,list(D[:74])),h,n,labels)
    res.update(equal_plain_edges=equal,counts_D=hits.tolist(),
               predicted_D=float(mu_d@counts),predicted_control=float(mu_c@counts),
               D_mc_se=float(np.std([d for d,_ in pairs],ddof=1)/np.sqrt(N)),
               control_mc_se=float(np.std([c for _,c in pairs],ddof=1)/np.sqrt(N)))
    return res


def main():
    start=time.monotonic()
    books=read_books()
    labels=cycle_order()
    # Full-strength: test all origin, current and next reader choices.
    tests=0
    for alphabet in ALPH:
        n=len(alphabet)
        for t in range(83):
            now=labels[(t+np.arange(n))%83]
            nxt=labels[(t+JUMP+np.arange(n))%83]
            assert not np.isin(MAPS[:6,nxt],now).any()
            tests+=n*n
    result=dict(tiny=finite(),fully_ordered_pairs=tests,cells={})
    cells=result['cells']
    for si,h in enumerate(LEVELS):
        for li,lang in enumerate(LANG):
            c=control(books,si,li,labels)
            cells[f'{h}_{lang}']=c
            print(h,lang,c,flush=True)
    ptr=0
    for j,key in enumerate(sorted(cells,key=lambda k:cells[k]['sign_p'])):
        c=cells[key]
        ptr=max(ptr,min(1.,(8-j)*c['sign_p']))
        c.update(holm=ptr,meets_cell=ptr<=.01 and c['delta']['median']<0
                 and c['target_inside'] and c['target_below'])
    result['passed']=[h for h in LEVELS if all(cells[f'{h}_{lg}']['meets_cell'] for lg in LANG)]
    result['seconds']=round(time.monotonic()-start,3)
    dump('plant.json',result)


if __name__=='__main__':
    main()
