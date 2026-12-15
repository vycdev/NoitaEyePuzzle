"""Enumerate the projections onto copy clocks and price their extensions."""
from count import *

def projections(rows,decks,cell,lo=2,hi=16,spans=None):
    stop,frame,inv=cell
    g=body(rows,frame)
    b=bar(decks[stop],frame)
    h=max(map(len,g))
    Q=masks(stop,inv,h)
    pre,post,edges=seam(g,b,Q,lo,hi)
    if spans is None:spans=links(frame)
    used={u+i for p,a,q,c,n in spans for u in (a,c) for i in range(n)}
    first,last=min(used),max(used)
    assert used==set(range(first,last+1))
    # Scan up to the last copied clock. Check completed column pairs
    # directly at their latest position, even across many intervening cuts.
    check=[[] for _ in range(h)]
    for p,a,q,c,n in spans:
        for i,j in it.combinations(range(n),2):
            check[max(a,c)+j].append((p,a+i,a+j,q,c+i,c+j))
    Z=[[None]*h for row in g]
    invQ=[[q.index(i) for i in range(83)] for q in Q]
    seq=[None]*h
    def visit(s,weight):
        options=[e for e in edges[s] if post[e]]
        if not options:return
        for t in range(s,min(last+1,max(options))):
            seq[t]=s
            for p,row in enumerate(g):
                if t<len(row):Z[p][t]=invQ[s][row[t]]
            if any((Z[p][a]==Z[p][b])!=(Z[q][c]==Z[q][d]) for p,a,b,q,c,d in check[t]):return
            if t==last:
                yield tuple(seq[first:last+1]),weight*sum(post[e] for e in options if e>last)
            elif t+1 in options and t>=first:
                yield from visit(t+1,weight)
    for s in range(max(0,first-hi+1),first+1):
        if pre[s] and any(e>first for e in edges[s]):
            yield from visit(s,pre[s])

def load():
    counts=[]
    for route in ROUTES:
        f=json.loads((OUT/('count_'+route+'.json')).read_text())
        d=json.loads((OUT/(route+'.json')).read_text())
        assert f['cells']==d['cells']==list(map(list,CELLS))
        z={}
        for p,q in zip(f['packets'],d['packets']):
            assert p['tag']==q['tag']
            for cell,x,y in zip(CELLS,p['cases'],q['cases']):
                a,b,c=[x[n]['ways'] for n in ('joint','bars','copies')]
                assert y['status']==int(a>0) and a<=min(b,c)<=max(b,c)<=x['menu']
                z[p['tag'],cell]=(a,b,c)
        counts.append(z)
    assert counts[0]==counts[1]
    return counts[0]

def passing():
    counts=load()
    for tag,rows,decks in packets():
        for cell in CELLS:
            a=counts[tag,cell][0]
            if not a:continue
            if tag.startswith('heads'):
                assert rows==w.inputs() and counts[tag,cell]==counts['eyes',cell]
                continue
            seen={}
            for tr,m in projections(rows,decks,cell):
                assert tr not in seen and m>0
                seen[tr]=m
            assert a==sum(seen.values())
            yield tag,rows,decks,cell,seen

def description(tag,cell,seen):
    starts=[{j for j in range(1,len(seq)) if seq[j]!=seq[j-1]} for seq in seen]
    forced=set.intersection(*starts)
    possible=set.union(*starts)
    cut_h=Counter()
    cuts=[[0]*4 for _ in w.SPANS]
    for seq in seen:
        num=0
        for hist,(p,a,q,b,n) in zip(cuts,w.SPANS):
            k=(seq[a-33]!=seq[a-33+n-1])+2*(seq[b-33]!=seq[b-33+n-1])
            num+=bool(k)
            hist[k]+=1
        cut_h[num]+=1
    return dict(tag=tag,cell=cell,projections=len(seen),ways=sum(seen.values()),
                min_weight=min(seen.values()),max_weight=max(seen.values()),cuts=cuts,cut_hist=cut_h,
                seam_hist=Counter(map(len,starts)),forced=len(forced),possible=len(possible),
                start_choices=Counter(len(set(row)) for row in zip(*seen)))

if __name__=='__main__':
    tic=time.process_time()
    results=[]
    for tag,rows,decks,cell,seen in passing():
        d=description(tag,cell,seen)
        print(d,flush=True)
        results.append(d)
    dump('projection.json',dict(packets=results,cpu=time.process_time()-tic))
