"""Simultaneous alphabetic decodes among whole-path laws."""
import itertools
import math
import time
from draws import *

def choices(group,t,last):
    if last:
        return range(26)
    return [x for x in range(26) if len({(x+t)%m==0 for m in group})==1]


def missing(group):
    assert math.lcm(*group)>159
    reach={66}
    bits=1<<66
    union=set(reach)
    for t in range(1,136):
        for last in [False,True]:
            if last and t+1 not in LENGTHS or not last and t==135:
                continue
            opts=choices(group,t,last)
            assert opts and (last or all(all((x+t)%m for m in group) for x in opts))
            nxt={audit.CHART[v][(x+17*t)%82] for v in reach for x in opts}
            mask=0
            for x in range(26):
                if not last and any((x+t)%m==0 for m in group):
                    continue
                z=(x+17*t)%82
                if bits>>(z+1):mask|=1<<z
                if bits&((1<<(z+1))-1):mask|=1<<(z+1)
            assert nxt=={v for v in range(83) if mask>>v&1}
            union.update(nxt)
            if last:
                continue
            saved=nxt,mask
        if t<135:
            reach,bits=saved
    return sorted(set(range(83))-union)


def attempt(group,seed):
    rng=rng_for('W655','whole',list(group),seed)
    seen={66}
    plain=[]
    for n in LENGTHS:
        deck=list(range(82))
        row=[0]
        v=66
        for t in range(1,n):
            opts=list(choices(group,t,t==n-1))
            rng.shuffle(opts)
            cand=[(audit.CHART[v][(deck.index(x)+17*t)%82],x) for x in opts]
            v,x=next((item for item in cand if item[0] not in seen),cand[0])
            seen.add(v)
            row.append(x)
            if (x+t)%group[0]==0:
                for _,whole,left in audit.PATHS[x]:
                    i=next(i for i,c in enumerate(deck) if c in whole)
                    j=i+len(whole)
                    m=i+(len(left) if deck[i] in left else len(whole)-len(left))
                    deck[i:j]=deck[m:j]+deck[i:m]
        plain.append(row)
    if len(seen)!=83:
        return None
    wire=emit(plain,(group[0],group[0]-1,0))
    packet_shape(wire)
    for m in group:
        key=(m,m-1,0)
        assert emit(plain,key)==audit.forward(plain,key)==wire
        assert audit.invert(wire,key)==plain
        assert [[0]+running.restore(b,key[:2]) for b in running.ranks(wire)]==plain
    return wire


def main():
    before=time.process_time()
    d=read(OUT/'ambiguity.json')
    assert d['impossible']==[[[i,i-1],[j,j-1]] for i,j in itertools.combinations(range(2,9),2)]
    result=dict(positive=[],negative=[],unknown=[])
    for size in range(2,8):
        for group in itertools.combinations(range(2,9),size):
            absent=missing(group) if math.lcm(*group)>159 else []
            if absent:
                result['negative'].append((group,absent))
                continue
            for seed in range(256):
                w=attempt(group,seed)
                if w:
                    result['positive'].append((group,seed,digest(dumps(w))))
                    result['example']=(group,w)
                    break
            else:
                result['unknown'].append(group)
    result['cpu']=time.process_time()-before
    print([len(result[k]) for k in ('positive','negative','unknown')],result['example'][0])
    write(OUT/'zero.json',result)


if __name__=='__main__':main()
