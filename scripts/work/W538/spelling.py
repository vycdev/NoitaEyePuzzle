"""Minimum hitting sets for necessary aligned letter changes. No chart inference."""
import itertools, json, time
from functools import lru_cache
from collections import Counter
from screen import PH,OUT,data,NAMES,tags,canon,rng,spans

def conflicts(x,y,t,n,eq):
    out=set()
    for i,j in itertools.combinations(range(len(x)),2):
        same=x[i]==x[j]
        if same==(y[i]==y[j]) or (eq and not same):continue
        edge={i,j}
        if t=='V' and x[i][0]==x[j][0]:
            edge.update(k-1 for k in (i,j) if k not in (0,n))
        out.add(frozenset(edge))
    return sorted(out,key=lambda a:(len(a),sorted(a)))

def reduce_edges(edges):
    small=[]
    for e in edges:
        if not any(w<=e for w in small):small.append(e)
    return small

def bits(x):
    while x:
        b=x&-x
        yield b
        x-=b

def solver(edges):
    # State is the bit set of still-unhit constraints.
    cover={}
    for i,e in enumerate(edges):
        for j in e:cover[j]=cover.get(j,0)|(1<<i)
    touch=[sum(1<<j for j in e) for e in edges]
    @lru_cache(50000)
    def visit(s):
        if not s:return ()
        i=(s&-s).bit_length()-1
        opts=sorted(edges[i],key=lambda j:-bin(s&cover[j]).count('1'))
        used=bound=0
        for b in bits(s):
            m=touch[b.bit_length()-1]
            if not used&m:used|=m;bound+=1
        best=None
        for j in opts:
            if any(not (s&cover[j]&~cover[k]) for k in opts[:opts.index(j)]):continue
            v=(j,)+visit(s&~cover[j])
            if best is None or len(v)<len(best):best=v
            if len(best)==bound:break
        return best
    v=visit((1<<len(edges))-1)
    count=visit.cache_info().currsize
    visit.cache_clear()
    return sorted(v),count

def certify(edges,k):
    # Refute a cover with k-1 choices by branching take/forbid.
    # Repack the shortest edges after every forbidden choice.
    @lru_cache(50000)
    def possible(es,budget):
        if not es:return True
        if budget<=0 or es[0]==0:return False
        used=cnt=0
        for e in es:
            if not used&e:
                used|=e
                cnt+=1
                if cnt>budget:return False
        pivot=Counter(v for e in es for v in bits(e)).most_common(1)[0][0]
        if possible(tuple(e for e in es if not e&pivot),budget-1):return True
        new=tuple(sorted({e&~pivot for e in es},key=lambda m:(bin(m).count('1'),-m)))
        return possible(new,budget)
    es=tuple(sum(1<<j for j in e) for e in edges)
    assert not k or not possible(es,k-1)
    count=possible.cache_info().currsize
    possible.cache_clear()
    return count

def ordinary(edges):
    # Two-position edges. Either cover a vertex or cover every neighbor.
    adj=Counter()
    for a,b in edges:
        adj[a]|=1<<b
        adj[b]|=1<<a
    @lru_cache(50000)
    def opt(s):
        live=[i for i in adj if (s>>i)&1 and s&adj[i]]
        if not live:return 0
        mask=sum(1<<j for j in live)
        i=max(live,key=lambda j:bin(mask&adj[j]).count('1'))
        v=1<<i
        neighbors=adj[i]&mask
        return min(v|opt(mask^v),neighbors|opt(mask^v^neighbors),key=lambda a:bin(a).count('1'))
    hit=opt(sum(1<<i for i in adj))
    return sorted(i for i in adj if (hit>>i)&1),opt.cache_info().currsize

def compute(x,y,t,n,eq):
    edges=conflicts(x,y,t,n,eq)
    # Independent construction from classes and token dependencies.
    check=set()
    for a,b in [(x,y)]+([] if eq else [(y,x)]):
        for c in set(a):
            for i,j in itertools.combinations([u for u,v in enumerate(a) if v==c],2):
                if b[i]==b[j]:continue
                q={i,j}
                if t=='V' and x[i][0]==x[j][0]:
                    if i and i!=n:q.add(i-1)
                    if j!=n:q.add(j-1)
                check.add(frozenset(q))
    assert check==set(edges)
    hit,nodes=ordinary(edges) if t=="I" else solver(reduce_edges(edges))
    assert all(e.intersection(hit) for e in edges)
    if t=="I":
        # Independently solve via branching on individual uncovered pairs.
        # Group related edges by source class to avoid interleaving components.
        rr=sorted(edges,key=lambda e:(len({x[i] for i in e}),sorted(x[i] for i in e),sorted(e)))
        other,audit=solver(rr)
        assert len(other)==len(hit)
    else:audit=certify(edges,len(hit))
    return dict(bound=len(hit),positions=hit,nodes=nodes,audit=audit,edges=len(edges))

def controls():
    for k in range(120):
        g=rng('cover',k)
        t='IV'[k%2]
        n=5
        a,b=[''.join(g.choices('KSAI',k=n)) for _ in range(2)]
        x=tags(a,t)+tags(b,t)
        y=canon(x)
        assert compute(x,y,t,n,False)['bound']==0
        p=g.sample(range(2*n),1+k%4)
        w=list(a+b)
        for j in p:w[j]=g.choice('ÖTEO')
        z=tags(''.join(w[:n]),t)+tags(''.join(w[n:]),t)
        for eq in (True,False):
            e=conflicts(z,y,t,n,eq)
            best=next(i for i in range(len(p)+1) if any(all(u.intersection(c) for u in e) for c in itertools.combinations(range(2*n),i)))
            assert compute(z,y,t,n,eq)['bound']==best

def main():
    start=time.perf_counter()
    controls()
    h,seqs,ends=data()
    rows=[]
    for order,words in zip(['AB','BA'],[PH,PH[::-1]]):
        for t,eq in itertools.product('VI',[False,True]):
            x,z=[tags(w,t) for w in words]
            for label in ('last','full','physical'):
                vals=[]
                for name,p,e in zip(NAMES,seqs,ends):
                    ix=spans(len(x),len(z),e[label])
                    if not ix:continue
                    y=[p[i-1] for i in ix]
                    r=compute(x+z,y,t,len(x),eq)
                    vals.append(r['bound'])
                    rows.append(dict(panel=name,end=label,order=order,tag=t,eq_only=eq,**r))
                print(order,t,eq,label,vals,round(time.perf_counter()-start,2),flush=True)
    (OUT/'spelling.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,rows=rows),indent=1)+'\n')
if __name__=='__main__':main()
