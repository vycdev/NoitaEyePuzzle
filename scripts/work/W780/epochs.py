"""Follow-up 7. Compose the induced shifted-copy label constraints across bodies."""
from itertools import product,combinations
from collections import Counter,defaultdict
import time

from local import tester,WINDOWS,PRESERVE,COLUMNS,MAX
from closure import distance,forest
from model import L,save,stream,nc_key,encode


def patterns(rows):
    # A,B,C masks generated directly only outside the compulsory links.
    options=[]
    for h,(p,i,q,j) in enumerate(COLUMNS):
        a,b=WINDOWS[h]
        u,v=PRESERVE[h]
        choices=[]
        test=tester(rows[p][i:],rows[q][j:],a,b)
        outside=[t for t in range(a,b+1) if not u<=t<=v]
        for n in range(MAX+1):
            for m in combinations(outside,n):
                if test(m)==2:
                    choices.append(set(m))
        options.append(choices)
    for x,y,z in product(*options):
        points=x|y|z
        marks=[]
        cost=0
        for t in sorted(points):
            i=(t in x,t in y,t in z)
            if t<65:
                marks.append([(t,(p,)) for p in (0,2)])
                cost+=1
            elif t>99:
                marks.append([(t,(p,)) for p in (0,1)])
                cost+=1
            elif sum(i)==2:
                p=[(1,1,0),(1,0,1),(0,1,1)].index(i)
                marks.append([(t,(p,))])
                cost+=1
            elif sum(i)==3:
                marks.append([(t,dev) for dev in combinations(range(3),2)])
                cost+=2
            else:
                break
        else:
            if cost<=MAX:
                yield cost,(x,y,z),list(product(*marks))


def connect(events,route):
    if route==1:
        uf=L.UF()
        for v in events:
            for x in v:
                uf.union(v[0],x)
        return {x:uf.find(x) for v in events for x in v}
    neigh=defaultdict(set)
    for v in events:
        for x in v:
            neigh[x].update(v)
    comp={}
    for x in sorted(neigh):
        if x not in comp:
            comp[x]=x
            todo=[x]
            for u in todo:
                for t in neigh[u]:
                    if t not in comp:
                        comp[t]=x
                        todo.append(t)
    return comp


def check(rows,splits):
    ids=[0]*4
    events=[]
    unequal=[]
    for t in range(57,108):
        exc=splits.get(t,())
        common=[]
        different=[]
        for p,(i,j) in enumerate([(6,0),(7,3),(8,1),(4,-9)]):
            if (p==1 and t<65) or (p==2 and t>99) or (p==3 and not 72<=t<=99):
                continue
            node=(p,ids[p],rows[i][t+j])
            (different if p in exc else common).append(node)
            if p in exc:
                ids[p]+=1
        events.append(common)
        for z in different:
            events.append([z])
        unequal.extend(combinations([common[0]]+different,2))
    comp=connect(events,1)
    assert comp==connect(events,2)
    if any(comp[u]==comp[v] for u,v in unequal):
        return 'difference'
    labels=defaultdict(dict)
    for (p,e,x),z in comp.items():
        if labels[p,e].setdefault(z,x)!=x:
            return 'injection'
    for p,n in enumerate(ids):
        for i,j in combinations(range(n+1),2):
            a,b=labels[p,i],labels[p,j]
            h={a[v]:b[v] for v in a.keys() & b.keys()}
            assert distance(h)==forest(h)
            if distance(h)>2*(j-i):
                return 'cost'
    return 'ok'


def positive():
    n=0
    for lang,a in product(('EN','FI'),[50,75,100]):
        rng=stream('epochs',lang,a)
        K=len(L.TEXT[lang][1])
        for i in range(100):
            key=nc_key(K,rng,a/100)
            tx=[[rng.randrange(K) for _ in range(z-1)] for z in L.LENS]
            splits={}
            for t in rng.sample([u for u in range(57,108) if not 72<=u<=99],i%6):
                group=[0]+([1] if t>=65 else [])+([2] if t<=99 else [])
                splits[t]=rng.sample(group,rng.randrange(1,len(group)))
            for t in range(57,108):
                letters=rng.sample(range(K),4)
                for p,(u,v) in enumerate([(6,0),(7,3),(8,1),(4,-9)]):
                    if (p==1 and t<65) or (p==2 and t>99) or (p==3 and not 72<=t<=99):
                        continue
                    d=splits.get(t,())
                    tx[u][t+v-1]=letters[d.index(p)+1 if p in d else 0]
            assert check(encode(tx,key),splits)=='ok'
            n+=1
    return n


if __name__=='__main__':
    start=time.monotonic()
    n=positive()
    total=Counter()
    passing=Counter()
    why=Counter()
    for cost,masks,variants in patterns(L.EYES):
        total[cost]+=1
        reasons=Counter(check(L.EYES,dict(v)) for v in variants)
        why.update(reasons)
        if reasons['ok']:
            passing[cost]+=1
    assert total=={3:1,4:26}
    print(total,passing,why)
    save('epochs',dict(positive=n,total=total,survive=passing,variants=why,seconds=round(time.monotonic()-start,3)))
