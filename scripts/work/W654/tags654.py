"""Smallest common tags on the enumerated supports. No grid fitting."""
from itertools import combinations
from collections import defaultdict, Counter
from common654 import data, cpu, solve, save, damaged, restore
from audit654 import read, literal
from common654 import replace
import forward654, reverse654
from pysat.solvers import Solver

def clique(graph):
    best=[]
    def visit(path,left):
        nonlocal best
        if len(path)>len(best): best=path
        while len(path)+len(left)>len(best):
            v=max(left,key=lambda x:len(graph[x]&left))
            left.remove(v)
            visit(path+[v],left&graph[v])
    visit([],set(graph))
    return sorted(best)

def color(graph,edges,lower,n):
    def bit(i,c): return i*n+c+1
    with Solver(name='g4') as sat:
        for i in graph: sat.add_clause([bit(i,c) for c in range(n)])
        for c,i in enumerate(lower): sat.add_clause([bit(i,c)])
        for x,y in edges:
            for c in range(n): sat.add_clause([-bit(x,c),-bit(y,c)])
        if not sat.solve(): return
        model=set(sat.get_model())
        return [next(c for c in range(n) if bit(i,c) in model) for i in graph]

def direct(graph,seed,k):
    fixed={v:j for j,v in enumerate(seed)}
    def dfs():
        if len(fixed)==len(graph): return [fixed[i] for i in graph]
        def blocked(i): return {fixed[u] for u in graph[i] if u in fixed}
        i=max(graph.keys()-fixed.keys(),key=lambda i:(len(blocked(i)),len(graph[i])))
        for c in sorted(set(range(min(k,max(fixed.values())+2)))-blocked(i)):
            fixed[i]=c
            hit=dfs()
            if hit: return hit
            del fixed[i]
    return dfs()

def coloring(vertices,edges):
    graph={i:set() for i in range(vertices)}
    for x,y in edges:
        assert x!=y
        graph[x].add(y)
        graph[y].add(x)
    lower=clique(graph)
    assert all((x,y) in edges for x,y in combinations(lower,2))
    modulus=next(n for n in range(1,vertices+1) if all((x-y)%n for x,y in edges))
    for k in range(len(lower),modulus+1):
        a=color(graph,edges,lower,k)
        b=direct(graph,lower,k)
        assert bool(a)==bool(b)
        if a:
            assert all(a[x]!=a[y] and b[x]!=b[y] for x,y in edges)
            return dict(size=k,clique=lower,color=a,modulus=modulus,edges=sorted(edges))
    raise AssertionError

def recover(p,prior,h):
    exceptions={(i,gs[0]):hits for i,gs,hits in prior['supports' if h else 'exceptions']}
    for i,r in enumerate(p['crib']):
        for short,gaps in damaged(r,h).items():
            options=exceptions.get((i,gaps[0]))
            if options is None:
                assert h==0
                options=[(prior['rank'],g,r[g]) for g in gaps]
            opts=[(g,t,tuple(restore(short,g,t))) for x,g,t in options]
            assert (gaps[0],r[gaps[0]],tuple(r)) in opts
            yield sorted(opts,key=lambda w:w[2]!=tuple(r))

def assess(rows,h):
    gaps=set()
    ids=set()
    counts=Counter()
    for opts in rows:
        counts['obs']+=1
        counts['hits']+=len(opts)
        locations={g for g,t,r in opts}
        counts['gapAmb']+=len(locations)>1
        counts['parityFails']+=len(locations)!=len({g%2 for g in locations})
        counts['textAmb']+=len({r for g,t,r in opts})>1
        counts['textStillLeavesGap']+=len(opts)>len({r for g,t,r in opts})
        counts['gapStillLeavesText']+=len(opts)>len(locations)
        for (g,t,r),(j,u,q) in combinations(opts,2):
            if g!=j: gaps.add(tuple(sorted((g-h,j-h))))
            if r!=q: ids.add(tuple(sorted((t,u))))
    gap=coloring(36-h,gaps)
    token=(dict(impossible=sorted(x for x,y in ids if x==y)) if any(x==y for x,y in ids)
           else coloring(27,ids))
    # A tag distinguishing the *actual* deletion from every competing
    # restoration is a different, source-conditional problem.
    actual_edges=set()
    for opts in rows:
        t,r=opts[0][1:]
        actual_edges.update(tuple(sorted((t,v))) for j,v,w in opts if w!=r)
    actual=coloring(27,actual_edges)
    for opts in rows:
        for desc,pos,idx in [(gap,0,0),(token,1,2)]:
            if 'impossible' in desc: continue
            for fun in [lambda x:desc['color'][x],lambda x:x%desc['modulus']]:
                groups=defaultdict(set)
                for row in opts: groups[fun(row[pos]-(h if pos==0 else 0))].add(row[idx])
                assert all(len(v)==1 for v in groups.values())
    for opts in rows:
        t,r=opts[0][1:]
        for j,u,w in opts:
            if w!=r:
                assert actual['color'][t]!=actual['color'][u] and (t-u)%actual['modulus']
    return dict(counts=counts,gap=gap,token=token,actual=actual)

def loops(grids,prior,h):
    examples={}
    for pair,((p,r),row) in enumerate(zip(grids,prior,strict=True),1):
        for i,js,hits in row['supports' if h else 'exceptions']:
            a=p['crib'][i]
            short=a[:js[0]]+a[js[0]+1:]
            for (_,j,t),(_,g,u) in combinations(hits,2):
                if t!=u or t in examples: continue
                left=restore(short,j,t)
                right=restore(short,g,u)
                if left==right: continue
                keys=[]
                for b in [left,right]:
                    q=replace(p,i,b)
                    for fn in [forward654.clean,reverse654.clean]:
                        k=fn(q['crib'],p['glyphs'],r['generator'],27)
                        literal(q,r['generator'],k)
                    keys.append(k)
                examples[t]=dict(pair=pair,panel=i,actual=js,original=a[h:],gaps=[j,g],rows=[left[h:],right[h:]],keys=keys)
    return examples

def run():
    start=cpu()
    grids=data()
    obj={}
    for h,name in [(30,'primary'),(0,'window')]:
        rows=[]
        for (p,r),prior in zip(grids,read(name)['grids'],strict=True):
            rows.extend(recover(p,prior|dict(rank=r['rank']),h))
        a,t=solve.timed(assess,rows,h,limit=30)
        print(h,a['counts'],[(k,a[k].get('size'),a[k].get('modulus'),a[k].get('impossible')) for k in ['gap','token','actual']],t,flush=True)
        checked=loops(grids,read(name)['grids'],h)
        assert sorted(checked)==a['token']['impossible']
        obj[h]=a|dict(cpu=t,loops=checked)
    save('tags.json',dict(cpu=cpu()-start,rows=obj))
if __name__=='__main__': run()
