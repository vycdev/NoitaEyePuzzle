"""Independent small puzzle oracle: enumerate chart permutations and masks."""
from tk1229_closure import *
def brute_legal(obs,V,ws,n):
    # Deliberately no DSU, run helper, contradiction cut or integer optimizer.
    equations=collections.defaultdict(list);charts=set();V=set(V)
    for j,w in enumerate(ws):
        kept=[t for t in range(w['length']) if (w['j'],w['other_start']+t) not in V]
        blocks=[]
        for t in kept:
            if not blocks or blocks[-1][-1]+1!=t:blocks.append([])
            blocks[-1].append(t)
        for block in blocks:
            for t in block+[block[-1]+1]:
                a=(w['i'],w['start']+t);b=(w['j'],w['other_start']+t);charts.update([a,b])
                for u in block:equations[a,b].append(obs[j][u])
    pp=list(itertools.permutations(range(n)));domains={c:set(range(len(pp))) for c in charts}
    if not charts:return True
    domains[min(charts)]={0};compat={}
    for (a,b),pairs in equations.items():
        if a==b:
            if any(g!=h for g,h in pairs):return False
            continue
        allowed={(i,j) for i,p in enumerate(pp) for j,q in enumerate(pp) if all(p[g]==q[h] for g,h in pairs)}
        if (a,b) in compat:compat[a,b]&=allowed
        else:compat[a,b]=allowed
        rev={(j,i) for i,j in allowed}
        if (b,a) in compat:compat[b,a]&=rev
        else:compat[b,a]=rev
    def visit(ds):
        change=True
        while change:
            change=False
            for (a,b),allowed in compat.items():
                keep={i for i in ds[a] if any((i,j) in allowed for j in ds[b])}
                if not keep:return False
                if keep!=ds[a]:ds[a]=keep;change=True
        choice=min((c for c in ds if len(ds[c])>1),key=lambda c:len(ds[c]),default=None)
        if choice is None:return True
        for x in sorted(ds[choice]):
            child={c:set(v) for c,v in ds.items()};child[choice]={x}
            if visit(child):return True
        return False
    return visit(domains)
def main():
    clock('oracle',True);rows=[]
    for i in range(30):
        rng=random.Random(4123200000+i);n=3;ws=[dict(i=0,start=0,j=1,other_start=0,length=3),dict(i=0,start=1,j=1,other_start=1,length=2)]
        if i%3==0:ws.append(dict(i=1,start=0,j=0,other_start=1,length=2))
        obs=[[(rng.randrange(n),rng.randrange(n)) for _ in range(w['length'])] for w in ws];pool=sorted({(w['j'],w['other_start']+t) for w in ws for t in range(w['length'])})
        answer=None;count=0
        for k in range(len(pool)+1):
            good=[v for v in itertools.combinations(pool,k) if brute_legal(obs,v,ws,n)]
            if good:answer=k;count=len(good);break
        r=solve(obs,pool,15,windows=ws,n=n)
        assert r['status']=='OPTIMAL' and r['k_min']==answer,(i,answer,r)
        rows.append(dict(seed=4123200000+i,minimum=answer,optimal_sets=count,solver_minimum=r['k_min'],seconds=r['seconds']))
    dump('ORACLE1229',dict(utc=utc(),status='PASS',cases=len(rows),rows=rows,method='Exhaustive actual release masks and all3! chart permutations with independent arc-consistency/backtracking; no union-find or shared optimizer.'))
    print('PASS',len(rows),'independent exhaustive cases',flush=True)
if __name__=='__main__':main()
