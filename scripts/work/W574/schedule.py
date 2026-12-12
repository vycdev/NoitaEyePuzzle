"""Exact disjoint schedules with repeated natural openings. Development only."""
import bisect,time,math
from collections import defaultdict
from fractions import Fraction
from draws import *


def feasible(pool,book):
    valid=[[(k,i) for k,i in pool if i+n<=len(book[k])] for n in LENGTHS]
    states={0:((0,0),[])}
    for mask in range(512):
        if mask not in states:
            continue
        end,history=states[mask]
        for j,n in enumerate(LENGTHS):
            if mask>>j&1:
                continue
            index=bisect.bisect_left(valid[j],end)
            if index<len(valid[j]):
                k,i=valid[j][index]
                candidate=(k,i+n)
                more=mask|(1<<j)
                if more not in states or candidate<states[more][0]:
                    states[more]=(candidate,history+[(j,[k,i,i+n])])
    if 511 in states:
        return [v for j,v in sorted(states[511][1])]


def reverse(pool,book):
    reduced=[sorted((i+n,k) for k,i in pool if i+n<=len(book[k])) for n in LENGTHS]
    # Flatten to one line, leaving a gap between successive runos.
    stride=max(map(len,book.values()))+1
    ends=[sorted(stride*k+i for i,k in s) for s in reduced]
    latest=[-1]*512
    latest[0]=100*stride
    for target in range(1,512):
        for j,n in enumerate(LENGTHS):
            if target>>j&1:
                pos=bisect.bisect_right(ends[j],latest[target^(1<<j)])
                if pos:
                    latest[target]=max(latest[target],ends[j][pos-1]-n)
    return latest[-1]>=0


def inspect(lang,band):
    book=books[lang]
    groups=defaultdict(list)
    heads=defaultdict(list)
    for k in band:
        for i in range(len(book[k])-min(LENGTHS)+1):
            groups[book[k][i:i+4]].append((k,i))
            heads[book[k][i]].append((k,i))
    impossible={}
    for h,pool in heads.items():
        weight=sum(i+136<=len(book[k]) for k,i in pool)
        if weight:
            reachable=bool(feasible(pool,book))
            assert reachable==reverse(pool,book)
            if not reachable:
                impossible[h]=weight
    repeated=allowed=ties=natural=0
    size,freq,ctx=replay[lang]
    witness=None
    for q,pool in sorted(groups.items()):
        if len(pool)<9:
            continue
        repeated+=1
        windows=feasible(pool,book)
        assert bool(windows)==reverse(pool,book)
        if not windows:
            continue
        allowed+=1
        score=[]
        for h in range(size):
            first=bytes([h])+q[1:]
            score.append(Fraction(freq[first]+1,ctx[first[:3]]+size))
        if score.count(max(score))<2:
            continue
        ties+=1
        plain=[list(book[k][i:j]) for k,i,j in windows]
        assert all(bytes(t[:4])==q for t in plain)
        samples.check_source(dict(plain=plain,windows=windows,key=[1,1,q[0]],band=band),book,lang)
        valid=[]
        for pair in running.PAIRS:
            key=[*pair,q[0]]
            wire=emit(plain,key)
            assert audit.forward(plain,key)==wire and audit.invert(wire,key)==plain
            if samples.full(wire):
                valid.append(pair)
        scores={}
        for h in range(29):
            alt=[[h]+r[1:] for r in plain]
            scores[h]=max(audit.score(alt,t) for t in replay.values())
        winners=[h for h,z in scores.items() if z==max(scores.values())]
        if len(winners)>1 and valid:
            natural+=1
            if not witness:
                for pair in valid:
                    w=emit(plain,[*pair,q[0]])
                    o=running.solve(w,tables)
                    audit.verify(w,o,replay)
                    assert not o['offer'] and o['winners']==[[*pair,h] for h in winners]
                witness=dict(opening=list(q),windows=windows,winners=winners,pairs=valid)
    print(lang,band,impossible,repeated,allowed,ties,natural,witness and witness['opening'],flush=True)
    return dict(language=lang,band=band.start,impossible=impossible,repeated=repeated,
                allowed=allowed,ties=ties,natural=natural,witness=witness)


if __name__=='__main__':
    start=time.process_time()
    books,counts,replay=sources()
    tables=running.tables_for(counts)
    results=[inspect(l,b) for l in ['EN','FI'] for b in DEVELOPMENT]
    write(OUT/'schedule.json',dict(cpu=time.process_time()-start,rows=results))
