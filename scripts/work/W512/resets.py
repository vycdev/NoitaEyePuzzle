"""Count phase origins by connected component. No global residue assignment."""
from collections import Counter
from itertools import product
from time import perf_counter
import json
from price import OUT, atlas, prices, shape
from wheelcheck import wheel, replay

R = range(17)


def component(nodes, edges):
    # Combine same-endpoint factors by max, tracking equal teeth separately.
    factors = {}
    for u,v,table in edges:
        factors.setdefault((u,v),[]).append(table)
    tables = {}
    for (u,v),group in factors.items():
        tables[nodes.index(u),nodes.index(v)] = {
            (i,j):(max(g[i,j][0] for g in group),sum(g[i,j][1] for g in group))
            for i,j in product(R,repeat=2)}
    hist = Counter()
    for setting in product(R,repeat=len(nodes)):
        cost=ties=0
        for (u,v),table in tables.items():
            c,t = table[setting[u],setting[v]]
            cost=max(cost,c)
            ties+=t
        hist[cost,ties]+=1

    # Independently enumerate feasible assignments threshold by threshold,
    # pruning as each panel binds. Use the individual edges.
    def dfs(h,limit,distinct):
        if len(h)==len(nodes):
            return 1
        u = nodes[-1-len(h)]
        total = 0
        here = [(a,b,f) for a,b,f in edges if u in (a,b) and (a in h or b in h)]
        for t in R:
            h[u]=t
            for a,b,f in here:
                c,same = f[h[a],h[b]]
                if c>limit or (distinct and same):
                    break
            else:
                total+=dfs(h,limit,distinct)
        h.pop(u)
        return total

    answer = {}
    for distinct in (False,True):
        low = min(c for c,t in hist if not distinct or not t)
        for limit in {2,low,low-1}:
            result = sum(z for (c,t),z in hist.items() if c<=limit and not (distinct and t))
            assert result==dfs({},limit,distinct)
        answer['distinct' if distinct else 'any']=dict(
            minimum=low, count_at_min=sum(z for (c,t),z in hist.items() if c==low and not (distinct and t)),
            count_at_two=sum(z for (c,t),z in hist.items() if c<=2 and not (distinct and t)))
    answer['ties_at_two'] = {t:sum(z for (c,r),z in hist.items() if c<=2 and r==t)
                             for t in sorted({t for c,t in hist if c<=2})}
    answer['total']=sum(hist.values())
    return answer


def main():
    start=perf_counter()
    fixed=json.loads((OUT/'prices.json').read_text())
    legs=iter(atlas())
    groups=[('E1','W1','E2'),('E3','E4','W4','E5')]
    edges=[]
    data={}
    for pid,m,a,x in legs:
        _,n,b,y=next(legs)
        assert sum(m in g and n in g for g in groups)==1
        table={}
        s=shape(x)
        for diff in R:
            for t in prices(s,diff):
                p,q=t['p'],t['q']
                replay(s,p,q,t,83)
                # Compare each physical pair of visits with all visits
                # of the same symbol. Count the largest agreeing subset.
                L=list(wheel(p,len(s),83))
                H=list(wheel(q,len(s),83))
                partitions={}
                for i,c in enumerate(s):
                    partitions.setdefault(c,[]).append(L[i][H[i].index(0)])
                cost=sum(len(z)-max(z.count(r) for r in z) for z in partitions.values())
                assert cost==t['bound']==t['cost']
                table[(p-a)%17,(q-b)%17]=(cost,int(p==q))
        assert len(table)==289 and all(c==0 for c,t in table.values() if t)
        edges.append((m,n,table))
        h=Counter(c for c,t in table.values() if not t)
        data[pid]=dict(distinct_min=min(h),distinct_pass=sum(h[k] for k in range(3)),
                       histogram=dict(sorted(h.items())),
                       origin_costs=[[table[i,j][0] for j in R] for i in R])
    common=[]
    for h in R:
        costs=[f[h,h][0] for _,_,f in edges]
        assert costs==[row['cells'][(row['starts'][0]+h)%17]['cost'] for row in fixed]
        common.append(dict(h=h,max=max(costs),fail=sum(c>2 for c in costs),costs=costs))
    counts={','.join(g):component(g,[e for e in edges if e[0] in g]) for g in groups}
    sec=perf_counter()-start
    print([(k,v['distinct_min'],v['distinct_pass']) for k,v in data.items()])
    print([(v['h'],v['max'],v['fail']) for v in common])
    print(counts,sec)
    (OUT/'resets.json').write_text(json.dumps(dict(pairs=data,common=common,counts=counts,seconds=sec))+'\n')


if __name__=='__main__':
    main()
