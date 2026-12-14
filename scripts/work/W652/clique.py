from bound import *
start=time.monotonic()
r=json.loads((O/'bound.json').read_text())
ok=set(tuple(a[:4]) for a in r['pairs'])
def need(v):
    return [(a,b,v[a],v[b]) for a,b in it.combinations(range(9),2) if max(v[a],v[b])<2]
targets=[v for v in it.product(range(3),repeat=9) if sum(v)==r['minimum'] and set(need(v))<=ok]
edgeset=sorted(set(e for t in targets for e in need(t)))
data=''.join(' '.join(map(str,e))+'\n' for e in edgeset)
out=subprocess.check_output([str(D/'cross'),*[str(D/(k+'.pool')) for k in names],'enumerate'],input=data,text=True)
(D/'pair_hits.txt').write_text(out)
lines=iter(out.splitlines())
edges={};summary=[]
for e in edgeset:
    *key,n=map(int,next(lines).split())
    assert tuple(key)==e
    edges[e]={tuple(map(int,next(lines).split())) for _ in range(n)}
    assert len(edges[e])==n
    summary.append([*e,n])
assert next(lines,None) is None
answers=[]
for t in targets:
    ids=[i for i,c in enumerate(t) if c<2]
    support={i:set(range(r['sizes'][i][t[i]])) for i in ids}
    for e in need(t):
        for k in (0,1):support[e[k]].intersection_update(u[k] for u in edges[e])
    total=0;nodes=0
    def visit(unassigned,selected):
        global nodes,total
        nodes+=1
        if nodes>2000000:raise TimeoutError
        if not unassigned:
            total+=1
            return
        a=unassigned[0]
        if not selected:candidates=range(r['sizes'][a][t[a]])
        else:
            candidates=None
            for b,u in selected.items():
                q={j for i,j in edges[b,a,t[b],t[a]] if i==u}
                candidates=q if candidates is None else candidates&q
                if not candidates:return
        for j in candidates:visit(unassigned[1:],{**selected,a:j})
    # Expand only left positions in the first relation.
    a,b=ids[:2]
    for i,j in edges[a,b,t[a],t[b]]:
        visit(ids[2:],{a:i,b:j})
    sizes=[len(support[i]) for i in ids]
    assert 0 in sizes or __import__('math').prod(sizes)<=2000000
    recount=0
    for v in it.product(*(support[i] for i in ids)):
        sel=dict(zip(ids,v))
        recount+=all((sel[e[0]],sel[e[1]]) in edges[e] for e in need(t))
    assert total==recount
    answers.append(dict(cost=t,support=sizes,cliques=total,nodes=nodes))
report=dict(pairs=summary,cases=answers,seconds=time.monotonic()-start)
print(report)
(O/'clique.json').write_text(json.dumps(report)+'\n')
