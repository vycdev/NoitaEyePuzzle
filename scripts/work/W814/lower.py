"""Standard-library lower certificate. Use the lengths only, never native search states."""
from collections import Counter
import csv
from functools import lru_cache
import itertools as it
import json
from math import comb
from operator import itemgetter
import random
from time import process_time as cpu
from proof import root,laws

def vectors(rows,n,m):
    # Multiplicity of the entire uncompressed family, including zeros
    # and identical c1/c2 prefixes, not just unique leaves of a tree.
    counts=Counter({(0,0,()):1})
    for row in rows:
        rest=Counter()
        for (total,k,shape),count in counts.items():
            rest[total,k,shape]+=count
            for j in range(1,n-total+1):
                if total+j==n and k+1>=m: continue
                new=row[:j]
                if any(old.startswith(new) for old in shape):
                    changed=shape
                else:
                    changed=tuple(sorted([old for old in shape if not new.startswith(old)]+[new]))
                rest[total+j,k+1,changed]+=count
        counts=rest
    all_vectors=comb(n+len(rows)-1,len(rows))
    all_vectors+=sum(comb(len(rows),i)*comb(n-1,i-1) for i in range(1,m))
    assert all_vectors==sum(counts.values())
    shapes=Counter()
    for (_,_,shape),value in counts.items(): shapes[shape]+=value
    return shapes

def verify(raw,head,n,m):
    start=cpu()
    shapes=vectors(raw,n,m)
    models=[]
    for b,advance,q in laws():
        get=itemgetter(*(advance.index(i) for i in range(83)))
        base=tuple(b[i] for i in head)+b[74:]
        for skip in [0,2]:
            for d in range(1,83):
                models.append((base,get,skip,q,d))
    splits=[0]*len(models)
    replayed=0
    @lru_cache(maxsize=60000)
    def paths(w,index):
        b,get,skip,q,d=models[index]
        # An action leaving this and all later requests unchanged can
        # only permute cards that will not be queried in this prefix.
        out=[]
        def rec(deck,t,R,Z,bits):
            if t>=len(w):
                out.append((R,Z,bits))
                return
            x=deck.index(w[t])
            if Z>>x&1: return
            bank=R|1<<x
            deck=get(deck)
            a,c=q[x],q[(x+d)%83]
            if deck[a] in w[t:] or deck[c] in w[t:]:
                splits[index]+=1
                swapped=list(deck)
                swapped[a],swapped[c]=deck[c],deck[a]
                pos=swapped.index(w[t])
                if not bank>>pos&1: rec(swapped,t+1,bank,Z|1<<pos,bits|1<<t)
            pos=deck.index(w[t])
            if not bank>>pos&1: rec(deck,t+1,bank,Z|1<<pos,bits)
        rec(b,skip,0,0,0)
        return out
    def feasible(index,shape):
        nonlocal replayed
        b,get,skip,q,d=models[index]
        def extend(i,bank,land,log):
            nonlocal replayed
            if i==len(shape):
                assert bin(bank).count('1')<=37
                for row,bits in zip(shape,log):
                    live=b
                    for t in range(skip,len(row)):
                        r=live.index(row[t])
                        assert bank>>r&1
                        live=list(get(live))
                        if bits>>t&1:
                            x,y=q[r],q[(r+d)%83]
                            live[x],live[y]=live[y],live[x]
                        assert not bank>>live.index(row[t])&1
                replayed+=1
                return True
            used=False
            for R,Z,mask in paths(shape[i],index):
                if R&land or Z&bank: continue
                splits[index]+=int(used)
                used=True
                if extend(i+1,bank|R,land|Z,log+[mask]): return True
            return False
        return extend(0,0,0,[])
    proved=0
    recent=[0]
    for shape,count in sorted(shapes.items(),key=lambda z:(-sum(map(len,z[0])),z[0])):
        for idx in it.chain(recent,range(984)):
            if feasible(idx,shape):
                proved+=count
                if idx in recent: recent.remove(idx)
                recent=[idx]+recent[:7]
                break
        else: raise AssertionError('shorter contradiction exists')
    assert proved==sum(shapes.values()) and max(splits)<=500000
    assert replayed==len(shapes)
    return dict(cpu=cpu()-start,n=n,m=m,count=proved,distinct=replayed,maximum=max(splits))

def main():
    directory=root/'results/work/W814'
    amounts=json.loads((directory/'shortest.json').read_text())['packets']
    names='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
    raw=[bytearray() for _ in names]
    with (root/'data/derived/trigrams.csv').open() as f:
        for v in csv.DictReader(f):
            if 1<=int(v['index'])<=33: raw[names.index(v['message'])].append(int(v['digits_base5'],5))
    assert all(len(w)==33 for w in raw)
    seed=random.Random(814).getrandbits(128)
    results={}
    begin=cpu()
    for tag in [t+str(i) for t in ('label','head') for i in range(8)]+['eye']:
        r=random.Random(f'814/{seed}/{tag}')
        label=r.sample(range(83),83) if tag.startswith('label') else range(83)
        head=r.sample(range(74),74) if tag.startswith('head') else range(74)
        rows=[bytes(label[x] for x in w) for w in raw]
        limits=amounts[tag]['lengths']
        result=verify(rows,head,sum(limits),sum(bool(j) for j in limits))
        results[tag]=result
        print(tag,result,flush=True)
        if tag!='eye': assert cpu()-begin<500
    (directory/'lower.json').write_text(json.dumps({'packets':results},separators=(',',':'))+'\n')

if __name__=='__main__': main()
