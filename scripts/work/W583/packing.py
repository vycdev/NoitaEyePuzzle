from collections import defaultdict
from functools import lru_cache
from itertools import combinations
from capacity import pack
from screen import *

def upper(types,w):
    # Exclude an excess subset of incident edges, solve remaining graph.
    @lru_cache(None)
    def solve(edges):
        if solve.cache_info().misses>2000000:raise RuntimeError('deletion cap')
        d=defaultdict(set)
        for i in edges:
            for x in types[i]:d[x].add(i)
        if not any(len(d[x])>w[x] for x in d):return edges
        x=max(d,key=lambda a: (len(d[a])-w[a],-w[a],-a))
        # Only currently overfull vertices can couple deletion choices.
        component=set(d[x])
        while True:
            n=len(component)
            for y,adj in d.items():
                if len(adj)>w[y] and component&adj:component.update(adj)
            if n==len(component):break
        if n<len(edges):
            return solve(frozenset(component))|solve(edges-component)
        return max((solve(edges.difference(sub)) for sub in combinations(sorted(d[x]),len(d[x])-w[x])),key=len)
    s=solve(frozenset(range(len(types))))
    return [types[i] for i in sorted(s)],solve.cache_info().misses

def eliminate(types,w):
    # Eliminate a low-degree vertex and decide all incident edges at once.
    @lru_cache(None)
    def dp(edges,res):
        if dp.cache_info().misses>2000000:raise RuntimeError('dp cap')
        if not edges:return 0
        cap=dict(res)
        d=Counter(x for e in edges for x in e)
        x=min(d,key=lambda a:(d[a],a))
        nbr=[a+b-x for a,b in edges if x in (a,b)]
        other=[e for e in edges if x not in e]
        best=0
        for k in range(min(cap[x],len(nbr))+1):
            for sel in combinations(nbr,k):
                c=cap.copy()
                for y in sel:c[y]-=1
                if any(c[y]<0 for y in sel):continue
                rem=tuple((a,b) for a,b in other if c[a] and c[b])
                live=sorted({y for e in rem for y in e})
                best=max(best,k+dp(rem,tuple((y,c[y]) for y in live)))
        return best
    v=dp(tuple(types),tuple(sorted(w.items())))
    return v,dp.cache_info().misses

def auditrow(p,j,i):
    edges=eligible(p,j)
    w=hist(p)[j+1]
    n,m=eliminate(edges,w)
    selected,k=upper(edges,w)
    assert len(selected)==n<=packs[j+1]
    r=rng('pack-'+str(j),i)
    for trial in range(100000):
        z=pack(p[j+1],j+1,[e[::-1] for e in selected],r)
        if z:
            q=p.copy()
            q[j+1]=z
            verify(p,q)
            targets=[x for l,h in runs[j+1] for x in range(l,h-1,2)]
            assert set(selected)<={(z[x+1],z[x]) for x in targets}
            return dict(cap=n,edges=selected,trial=trial+1,states=[m,k],west=[z[x] for x in free[j+1]])
    raise RuntimeError('packing cap')

if __name__=='__main__':
    t=perf_counter()
    p=load()
    rows=[]
    pos=json.loads((out/'screen.json').read_text())['pos']
    for i in range(25):
        q=p if i==24 else shuffle(p,rng('base',i))
        row=[auditrow(q,j,i) for j in range(0,8,2)]
        if i<24:
            for rec,plant0,goal in zip(row,pos[i]['moves'],[4,12,12,2]):
                rec['missing']=min(rec['cap'],goal)-plant0['placed']
                assert rec['missing']>=0
        rows.append(row)
        print(i,[x['cap'] for x in row],max(max(x['states']) for x in row),flush=True)
    time=perf_counter()-t
    print(time)
    (out/'packing.json').write_text(json.dumps(dict(rows=rows,seconds=time))+'\n')
