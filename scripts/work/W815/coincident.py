"""Sensitivity of the intact-core bound to simultaneous substitutions."""
from collections import Counter, defaultdict
from itertools import product,combinations
from functools import lru_cache
from data815 import L, CORE, EDGES, CELLS, packet, base, model, physical
from charts import connect, complete, permutation_pair
from search import positions, extract, table, direct_pair, cap
from run import Timer, save


def parts(group):
    # Split the marked panels into classes by their new letter.
    if not group:
        yield ()
        return
    a,*tail=group
    for v in parts(tail):
        yield ((a,),)+v
        for j,g in enumerate(v):
            yield v[:j]+((a,)+g,)+v[j+1:]


def variants(cuts):
    same=sorted(set(cuts)-{-1})
    by_t=[[i for i,j in enumerate(cuts) if j==t] for t in same]
    if any(len(g)==4 for g in by_t):
        return
    for groups in product(*(parts(g) for g in by_t)):
        values=[-1]*4
        for group in groups:
            for i,g in enumerate(group):
                for v in g:
                    values[v]=i
        yield tuple(values)


def change_pair(cuts,types,i,j):
    a,b=cuts[i],cuts[j]
    if a==b!=-1:
        return (a,-1) if types[i]!=types[j] else (-1,-1)
    return a,b


def feasible(rows,cuts,types,return_state=False):
    events=[]
    diff=[]
    for j,col in enumerate(zip(*rows)):
        classes=defaultdict(list)
        for i,x in enumerate(col):
            classes[types[i] if cuts[i]==j else -1].append((i,int(0<=cuts[i]<j),x))
        assert -1 in classes
        events.extend(classes.values())
        diff.extend(combinations([v[0] for v in classes.values()],2))
    comp=connect(events,1)
    assert comp==connect(events,2)
    if any(comp[u]==comp[v] for u,v in diff):
        return None
    ids={c:j for j,c in enumerate(sorted(set(comp.values())))}
    charts=tuple({} for _ in range(8))
    for (i,s,x),r in comp.items():
        if charts[2*i+s].setdefault(ids[r],x)!=x:
            return None
    unequal=[(ids[comp[u]],ids[comp[v]]) for u,v in diff]
    st=charts,unequal,len(ids)
    if return_state:
        return st
    part=complete(st)
    assert (part is None)==(complete(st,True) is None)
    if part is None:
        return None
    cost=[]
    inv=[]
    for a,b in zip(charts[::2],charts[1::2]):
        (x,y),d=permutation_pair({part[z]:u for z,u in a.items()},{part[z]:u for z,u in b.items()})
        assert d<=2
        cost.append(d)
        inv.extend({v:u for u,v in m.items()} for m in (x,y))
    for j,col in enumerate(zip(*rows)):
        labels=[inv[i*2+int(0<=cuts[i]<j)][x] for i,x in enumerate(col)]
        for i,k in EDGES:
            a,b=change_pair(cuts,types,i,k)
            assert (labels[i]!=labels[k])==(j==a or j==b)
    return cost


def test(rows,left):
    n=len(rows[0])
    tabs={(i,j):table(rows[i],rows[j]) for i,j in EDGES}
    assert all(tabs[i,j]==table(rows[i],rows[j],1) for i,j in EDGES)
    opts=[-1,*range(left),*range(left+28,n)]
    c=Counter()
    example=None
    @lru_cache(None)
    def good(i,j,a,b):
        x=tabs[i,j][(a+1)*(n+1)+b+1]
        assert x==direct_pair(rows[i],rows[j],a,b)
        return x==2
    for cuts in product(opts,repeat=4):
        for types in variants(cuts):
            c['patterns']+=1
            if not all(good(i,j,*change_pair(cuts,types,i,j)) for i,j in EDGES):
                continue
            c['pair']+=1
            costs=feasible(rows,cuts,types)
            if costs is not None:
                c['full']+=1
                if all(types[i]!=types[j] or cuts[i]!=cuts[j] or cuts[i]<0 for i,j in EDGES):
                    c['distinct_alternatives']+=1
                if not example:
                    example=cuts,types,costs
    return dict(counts=c,first=example)


def practice():
    cnt=Counter()
    for lang,act in CELLS:
        for i in range(30):
            texts,loc,_,k,_=packet(lang,act,i,'W815_simul')
            alphabet=len(L.TEXT[lang][1])
            rng=base.stream('W815_simul',lang,act,i,'substitute')
            a,b=rng.sample([0,1,2,31,32,33,34],2)
            cuts=(a,a,b,b)
            p,c=loc[0]
            template=texts['absent'][p][c-1:c+34]
            for equal in (True,False):
                tx=[r[:] for r in texts['absent']]
                types=(0,0,0,0) if equal else (0,1,0,1)
                for j,((p,c),t) in enumerate(zip(loc,cuts)):
                    if j%2==0:
                        alts=rng.sample([x for x in range(alphabet) if template[t]!=x],2)
                    tx[p][c-1:c+34]=template
                    tx[p][c-1+t]=alts[types[j]]
                ct=model.encode(tx,k)
                assert physical(tx,k)==ct
                rows=extract(ct,loc,35)
                for u,v in EDGES:
                    assert direct_pair(rows[u],rows[v],*change_pair(cuts,types,u,v))==2
                assert feasible(rows,cuts,types) is not None
                cnt['same' if equal else 'different']+=1
    return cnt


def main():
    timer=Timer()
    checks=practice()
    edges=[]
    for u in (-1,28):
        signatures=[]
        for p,c in CORE:
            r=L.EYES[p]
            sig=[j for j in range(28) if r[c+j]==r[c+u]]
            signatures.append(sig)
        assert max(Counter(map(tuple,signatures)).values())==2
        edges.append(signatures)
    data={}
    for n in range(29,55):
        records=[]
        for loc in positions(L.EYES,CORE,n):
            left=CORE[0][1]-loc[0][1]
            v=test(extract(L.EYES,loc,n),left)
            records.append(dict(left=left,**v))
        data[n]=records
        print(n,[(r['left'],r['counts']) for r in records],flush=True)
        if not any(r['counts']['full'] for r in records):
            break
    save('simultaneous',dict(controls=checks,edges=edges,results=data,timing=timer.end()))


if __name__=='__main__':
    cap()
    main()
