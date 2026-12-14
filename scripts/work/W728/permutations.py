"""Count all maps without selecting one. Count periods as declared lengths."""
from collections import Counter
import itertools as it
import math
from functools import lru_cache
import random
from time import perf_counter
import packing as p


def groups(rows,n):
    req=[0]*(n+1)
    times=[set() for _ in req]
    for r in rows:
        if r:
            req[r[-1]]=max(req[r[-1]],len(r)%3)
        for t,y in enumerate(r):
            times[y].add(t)
    return req,times


@lru_cache(None)
def nested(n,one,two,need,v3,v9):
    if need==1 and not v3 or need==2 and not v9:
        return 0
    if two>(n+8)//9-v9 or one+two>(n+2)//3-v3:
        return 0
    return (math.perm((n+8)//9-v9,two) * math.perm((n+2)//3-v3-two,one)
            * math.factorial(n-1-one-two))


@lru_cache(None)
def dp(n,one,two,need,v3,v9):
    # Coefficient of x^one y^two in product (1 + [3|v]x + [9|v]y).
    if need>(int(v3)+int(v9)):
        return 0
    skip=(0 if v9 else 3 if v3 else 1)
    coeff=Counter({(0,0):1})
    for v in range(n):
        if v==skip or v%3:
            continue
        extra=Counter()
        for (i,j),a in coeff.items():
            if i<one:
                extra[i+1,j]+=a
            if j<two and v%9==0:
                extra[i,j+1]+=a
        coeff+=extra
    return coeff[one,two]*math.factorial(one)*math.factorial(two)*math.factorial(n-1-one-two)


def schedules(times,cycle):
    avail=[{x for x,t in enumerate(times) if all(cycle[j%len(cycle)]==b for j in t)} for b in (0,1)]
    return [(x,y) for x in avail[0] for y in avail[1] if x!=y]


def count(rows,n=81,periods=32,full=True):
    req,times=groups(rows,n)
    ones,twos=req.count(1),req.count(2)
    @lru_cache(None)
    def maps(x,y):
        one=ones-(x==1)-(y==1)
        two=twos-(x==2)-(y==2)
        need=max(x,y)
        args=(n,one,two,need)
        zero=nested(*args,True,True)
        allv=sum(nested(*args,v%3==0,v%9==0) for v in range(n))
        for v in range(n):
            assert nested(*args,v%3==0,v%9==0)==dp(*args,v%3==0,v%9==0)
        return zero,allv
    keys={}
    for word in p.KEYS:
        choices=schedules(times,p.bits(word))
        if full:
            masks=[set() for i in range(2)]
            for r in rows:
                for t,c in enumerate(r):
                    masks[1-ord(word[t%len(word)])%2].add(c)
            assert set(choices)=={(x,y) for x,y in it.permutations(range(n+1),2)
                                  if x not in masks[0] and y not in masks[1]}
        keys[word]=[len(choices),sum(maps(req[x],req[y])[0] for x,y in choices)]
    if not full:
        return keys
    # Weighted counts per period: compatible ordered pairs, admissible map-v
    # combinations, admissible map-v-schedule combinations.
    result=[[0]*3 for _ in range(periods)]
    residues=[[{t%k for t in s} for s in times] for k in range(1,periods+1)]
    for x,y in it.combinations(range(n+1),2):
        scale=2*maps(req[x],req[y])[1]
        diff={abs(t-u) for t in times[x] for u in times[y]}
        for k,r in enumerate(residues,1):
            good=r[x].isdisjoint(r[y])
            assert good==(not any(t%k==0 for t in diff))
            if good:
                row=result[k-1]
                row[0]+=2
                row[1]+=scale
                row[2]+=scale<<(k-len(r[x])-len(r[y]))
    return dict(inventory=sum(map(bool,times)),one=ones,two=twos,keywords=keys,
                periods=result,total=list(map(sum,zip(*result))))


def tiny():
    rng=random.Random(p.SEED)
    total=0
    for n in [3,4,5]:
        for _ in range(6):
            rows=[rng.choices(range(n+1),k=rng.randrange(1,6)) for j in range(3)]
            ref=count(rows,n,4)
            keys=Counter()
            stats=[[0,0,0] for i in range(4)]
            pairs=[set() for _ in stats]
            for m in it.permutations(range(n+1)):
                packet=[[m[x] for x in r] for r in rows]
                for v in range(n):
                    pad=all(p.unpack([81 if c==n else c for c in r],False,v) is not None for r in packet)
                    def ok(cycle):
                        return all(c not in (v,n) or cycle[t%len(cycle)]==(c==n)
                                   for r in packet for t,c in enumerate(r))
                    if pad and not v:
                        for word in p.KEYS:
                            if ok(p.bits(word)):
                                keys[word]+=1
                    for k in range(1,5):
                        possible=sum(ok(s) for s in it.product([0,1],repeat=k))
                        if possible:
                            pairs[k-1].add((m.index(v),m.index(n)))
                            if pad:
                                stats[k-1][1]+=1
                                stats[k-1][2]+=possible
                    total+=1
            for i,z in enumerate(pairs):
                stats[i][0]=len(z)
            assert stats==ref['periods']
            assert all(ref['keywords'][k][1]==keys[k] for k in p.KEYS)
    return total


def packet(wires,decks,full):
    out={}
    for k,start in it.product(['D9','D'],[1,3]):
        out[str(start)+k]=count(p.ranks(decks[k],start,wires),full=full)
    return out


if __name__=='__main__':
    t=perf_counter()
    out=dict(tiny=tiny())
    print(out)
    wires,decks,_=p.inputs()
    out.update(packet(wires,decks,True))
    for k,d in list(out.items())[1:]:
        print(k,d['inventory'],d['one'],d['two'],[v[0] for v in d['keywords'].values()],
              d['total'][0],d['total'][1]/(math.factorial(82)*81*32),
              d['total'][2]/(math.factorial(82)*81*(2**33-2)),flush=True)
    null=[]
    for d in p.head_null(decks):
        obj=packet(wires,d,False)
        null.append(sum(v[1]>0 for table in obj.values() for v in table.values()))
    out['null']=null
    out['seconds']=round(perf_counter()-t,3)
    print(Counter(null),out['seconds'])
    p.save('permutations.json',out)
