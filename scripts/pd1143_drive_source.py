"""Verbatim prose windows under a prospectively fixed phase-palette law.

The known copy geometry and no-double condition are source-construction
assumptions. Dials and books are drawn once. Window acceptance never consults
recovery, key-domain size, language likelihood, or the Eye ciphertext.
"""
from pd1143_drive_models import *
def source(d,key,corpus,seed):
    offsets=[sum(L[:b]) for b in range(9)];parent=list(range(sum(L)))
    def root(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def join(x,y):parent[root(y)]=root(x)
    for i,j,f in TREE:
        for t in range(f):join(offsets[i]+t,offsets[j]+t)
    for i,s,j,t,n in COPIES:
        for k in range(n):join(offsets[i]+s+k,offsets[j]+t+k)
    for t in [*range(28,32),*range(36,49)]:join(t,offsets[1]+t)
    loc=collections.defaultdict(list)
    for b,n in enumerate(L):
        for t in range(n):loc[root(offsets[b]+t)].append((b,t))
    neq=collections.defaultdict(set)
    for i,j,f in TREE:
        a,b=root(offsets[i]+f),root(offsets[j]+f);assert a!=b;neq[a].add(b);neq[b].add(a)
    for t in [*range(24,28),*range(32,36)]:
        a,b=root(t),root(offsets[1]+t);assert a!=b;neq[a].add(b);neq[b].add(a)
    values={};windows=[];draws=0;rng=random.Random(seed)
    B=bank(d['bank_recipe'])
    def emission(b,t,proposal):
        if root(offsets[b]+t) not in proposal:return None
        if t<49:p=t%d['period']
        elif d['source']!='P':p=0
        else:
            memory=1 if d['mode'] in [0,2] else 2
            if t<49+memory:p=0
            else:
                previous=[root(offsets[b]+u) for u in range(t-memory,t)]
                if any(q not in proposal for q in previous):return None
                hist=[0]*49+[proposal[q] for q in previous]
                p=driven_phase(d,b,len(hist),hist)
        a=proposal[root(offsets[b]+t)];z=(B[a]+key[p])%83
        return z if t<49 else chart(b)[z]
    def valid(proposal,seq):
        for r in seq:
            a=proposal[r]
            if any(q in proposal and proposal[q]==a for q in neq[r]):return False
            # The C/E source contract has no source echoes of lag1/2 after49.
            # Thus its feedback stays at dial0 by induction. P clocks remain
            # active and read the actual earlier source letters.
            if d['source']!='P':
                for b,t in loc[r]:
                    if t<49:continue
                    for delta in [-2,-1,1,2]:
                        u=t+delta
                        if 49<=u<L[b]:
                            q=root(offsets[b]+u)
                            if q in proposal and proposal[q]==a:return False
        # A newly assigned source can affect the next two emissions as well.
        affected=set()
        for r in seq:
            for b,t in loc[r]:
                for u in range(max(0,t-1),min(L[b]-1,t+3)+1):affected.add((b,u))
        for b,t in affected:
            if t+1>=L[b]:continue
            x=emission(b,t,proposal);y=emission(b,t+1,proposal)
            if x is not None and y is not None and x==y:return False
        return True
    # Longest possible union-consistent verbatim window at each first visit.
    # Its exact offset domain is traversed by one seeded coprime permutation.
    for b,n in enumerate(L):
        t=0
        while t<n:
            r=root(offsets[b]+t)
            if r in values:t+=1;continue
            seq=[r]
            while t+len(seq)<n:
                k=len(seq);q=root(offsets[b]+t+k)
                if q in values or q in seq or loc[q]!=[(j,s+k) for j,s in loc[r]]:break
                seq.append(q)
            count=len(corpus)-len(seq)+1;start=rng.randrange(count);stride=rng.randrange(1,count+1)
            while math.gcd(stride,count)!=1:stride=stride%count+1
            found=False
            for trial in range(count):
                pos=(start+trial*stride)%count;letters=[ABC.index(c) for c in corpus[pos:pos+len(seq)]];proposal=values|dict(zip(seq,letters));draws+=1
                if valid(proposal,seq):found=True;break
            if not found:return None,dict(status='EXACT_FINITE_WINDOW_DOMAIN_EMPTY',body=b,clock=t,length=len(seq),domain=count,seed=seed,windows=windows,draws=draws)
            values.update(zip(seq,letters))
            for bb,tt in loc[r]:windows.append(dict(body=bb,start=tt,length=len(seq),offset=pos,trials=trial+1))
            t+=len(seq)
    pt=[[values[root(offsets[b]+t)] for t in range(n)] for b,n in enumerate(L)];ct=encode(d,key,pt)
    assert all(pt[w['body']][w['start']:w['start']+w['length']]==[ABC.index(c) for c in corpus[w['offset']:w['offset']+w['length']]] for w in windows)
    assert not any(a==b for row in ct for a,b in zip(row,row[1:]))
    assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE)
    assert [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK
    memory=(1 if d['mode'] in [0,2] else 2) if d['source']=='P' else 0
    assert all(pattern(ct[i][s+memory:s+n])==pattern(ct[j][t+memory:t+n]) for i,s,j,t,n in COPIES)
    return pt,dict(status='WITNESS',seed=seed,windows=windows,draws=draws,law='One book/key draw. Verbatim normalized windows, artificial joins, known36forks/18copylayout and E1/W1mask. Exact seeded offset traversal accepts only source inequalities and no adjacent equal emitted glyphs. No recovery/selector/domain-size/flatness conditioning. No published copy coordinate enters the encoder. Copies share source context after1or2characters for P; C/E noecho source freezes feedback at0. Known source copy geometry and the49opening boundary remain declared priors.')
