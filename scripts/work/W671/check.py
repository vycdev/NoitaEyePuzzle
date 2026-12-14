"""Recompute the finite menu accounting and verify all reported hits."""
import itertools
import json
import math
from pathlib import Path
import time
from count import A, S, P, ORDERS, R, save

T=tuple(json.loads((R/'deck.json').read_text())['c0_by_id'])


def explicit_deck(a,nearest,forward,s):
    cards=list(range(83))
    for k in range(82):
        s=a*s%P
        remaining=83-k
        j=round((remaining-1)*s/P) if nearest else remaining*s//P
        i=82-k
        if forward:
            i,j=k,k+j
        cards[i],cards[j]=cards[j],cards[i]
    return tuple(cards)


def verify_census():
    d=json.loads((R/'census.json').read_text())
    lines=[line.split() for line in (R/'independent.txt').read_text().splitlines()]
    assert [list(map(int,l[1:])) for l in lines if l[0]=='row']==[
        r['counts'] for r in d['rows'].values()]
    hits=[list(map(int,l[1:])) for l in lines if l[0]=='hit']
    assert hits==[[S,1,*T]]
    assert d['rows'][ORDERS[0]]['hits']==[S]
    assert all(not v['hits'] for k,v in d['rows'].items() if k!=ORDERS[0])
    assert not d['differences'][0]['possible_deltas']
    assert explicit_deck(A,1,0,S)[74:]==T
    return dict(counts_checked=9*len(d['rows']),ordered_probability=(P-1)/math.perm(83,9))


def implied_orders(seq):
    # For query permutation O, an observed deal V corresponds to the assignment
    # X[O[j]]=V[j]. Return label indices relative to the actual natural tuple.
    for order in ORDERS:
        x=[None]*9
        for j,k in enumerate(order):
            x[int(k)]=T.index(seq[j])
        yield tuple(x)


def windows():
    records=[]
    times={}
    for multiplier in [A,48271]:
        steps=[]
        for line in (R/f'windows{multiplier}.txt').read_text().splitlines():
            fields=line.split()
            if fields[0]=='through':
                steps.append(int(fields[1]))
                times[multiplier]=float(fields[2])
                continue
            assert fields[0]=='hit'
            a,n,f,s,w=map(int,fields[1:])
            assert a==multiplier and 1<=s<P and 0<=w<=74
            cards=explicit_deck(a,n,f,s)
            seq=cards[w:w+9]
            assert set(seq)==set(T)
            record=dict(a=a,nearest=n,forward=f,seed=s,window=w,labels=seq,
                     orders=[''.join(str(T.index(x)) for x in seq)])
            records.append(record)
        assert steps==list(range(1<<26,P-1,1<<26))+[P-1]
    natural=tuple(range(9))
    allowed=set()
    for hit in records:
        allowed.update(implied_orders(hit['labels']))
    assert natural in allowed
    hits=[r for r in records if r['orders'][0] in ORDERS]
    assert any(h['a']==A and h['nearest'] and not h['forward'] and h['seed']==S
               and h['window']==74 and h['labels']==T for h in hits)
    denoms={}
    for ids in itertools.permutations(range(9)):
        same_side=all((v^k)%2==0 for k,v in enumerate(ids))
        paired=ids[8]==8 and all(ids[k]//2==ids[k+1]//2 for k in range(0,8,2))
        for name,condition in (('all',True),('within_sides',same_side),
                ('intact_pairs',paired and same_side),('flippable_pairs',paired)):
            if condition:
                d=denoms.setdefault(name,dict(positive=0,total=0))
                d['total']+=1
                d['positive']+=int(ids in allowed)
    for name,d in denoms.items():
        d['fraction']=d['positive']/d['total']
    assert denoms['all']['positive']==len(allowed)
    return dict(window_tests=2*2*2*75*(P-1),times=times,matching_sets=records,
        matching_orders=hits,conditional=denoms)


if __name__=='__main__':
    start=time.monotonic()
    report=verify_census()
    report.update(windows())
    p=report['ordered_probability']
    # 9 threshold lines define <=46 sign regions (ties choose high).
    # Simpler 512 bound included to avoid requiring general position.
    report.update(primary_corrected=4800*p,broad_corrected=(4800+12+46)*p,
                  conservative_corrected=(4800+12+512)*p)
    report.update(elapsed_s=time.monotonic()-start)
    save('validation.json',report)
    print(report)
