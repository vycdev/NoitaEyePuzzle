"""Count anonymous preflag tokens without choosing a pairing."""
from collections import Counter, defaultdict
from functools import lru_cache
import itertools, json, time
from inputs import D,O,rng

def graph(xs):
    pred={v:set() for x in xs for v in x}
    for x in xs:
        for i in range(1,len(x)):
            pred[x[i]].add(x[i-1])
    g={v:set() for v in pred}
    for v,a in pred.items():
        if len(a)<=1:
            for u in a or pred.keys()-{v}:
                g[u].add(v)
                g[v].add(u)
    return g

def count(xs):
    g=graph(xs)
    def rec(h):
        if not h: return 0
        def drop(*s):
            return {v:a.difference(s) for v,a in h.items() if v not in s}
        v=min(h,key=lambda k:len(h[k]))
        if not h[v]:return rec(drop(v))
        if len(h[v])==1:return 1+rec(drop(v,next(iter(h[v]))))
        # Splitting cycles and isolated components avoids multiplying their costs.
        seen={v}
        while True:
            new=seen.union(*(h[t] for t in seen))
            if new==seen: break
            seen=new
        if len(seen)<len(h):return rec({u:h[u] for u in seen})+rec(drop(*seen))
        return max([rec(drop(v))]+[1+rec(drop(v,u)) for u in h[v]])
    # Start-only signs are universal. Use them on exposed vertices
    # of a maximum matching, then in pairs on each other.
    heads=set(g)-{v for x in xs for v in x[1:]}
    rest={u:a-heads for u,a in g.items() if u not in heads}
    return len(g),min(len(g)//2,rec(rest)+len(heads))

def replay(xs):
    # Enumerate admissible unordered pairs directly and use a bit-set
    # matching recursion with component splitting, no leaf rule.
    ranks=sorted(set(itertools.chain(*xs)))
    n=len(ranks)
    after=defaultdict(list)
    for x in xs:
        for u,v in zip(x,x[1:]): after[v].append(u)
    adj=[0]*n
    for i,j in itertools.combinations(range(n),2):
        u,v=ranks[i],ranks[j]
        if all(z==v for z in after[u]) or all(z==u for z in after[v]):
            adj[i]|=1<<j
            adj[j]|=1<<i
    @lru_cache(None)
    def best(s):
        if not s:return 0
        todo=s&-s
        part=0
        while todo:
            b=todo&-todo
            part|=b
            todo=(todo|adj[b.bit_length()-1])&s&~part
        if part!=s:return best(part)+best(s^part)
        # Any vertex may be skipped. Branch at a highest-degree one.
        i=max((j for j in range(n) if (s>>j)&1),key=lambda j:bin(adj[j]&s).count('1'))
        t=s^(1<<i)
        z=best(t)
        cand=adj[i]&t
        while cand:
            b=cand&-cand
            z=max(z,1+best(t^b))
            cand^=b
        return z
    active=sum(1<<j for j,v in enumerate(ranks) if after[v])
    k=n-bin(active).count('1')
    # Enumerate ordinary-pair counts and cross-pair counts, with free
    # remaining heads pairing among themselves. Tiny cases use no shortcut.
    z=(best((1<<n)-1) if n<=10 else
       max(m+b+(k-b)//2 for m in range(best(active)+1)
           for b in range(min(k,n-k-2*m)+1)))
    best.cache_clear()
    return n,z

def canon(a):
    d={}
    return tuple(d.setdefault(v,len(d)) for v in a)

def encode(x,f):
    out=[]
    for i,v in enumerate(x):
        if i:f=(1-f) if v==x[i-1] else 0
        out.append((v,f))
    return out

def tiny(lengths):
    d={}
    def visit(a,m):
        if len(a)<sum(lengths):
            for i in range(m+1): visit(a+[i],max(m,i+1))
        else:
            for bits in itertools.product((0,1),repeat=len(lengths)):
                z=[]
                for k,f in zip(lengths,bits):
                    z+=encode(a[len(z):len(z)+k],f)
                c=canon(z)
                d[c]=min(d.get(c,m),m)
    visit([],0)
    for c,m in d.items():
        p=0;xs=[]
        for k in lengths:
            xs.append(c[p:p+k])
            p+=k
        n,t=count(xs)
        assert n-t==m and replay(xs)==(n,t)
    return len(d)

def solve(xs):
    t=time.perf_counter()
    info={'tiny':{str(k):tiny(k) for k in [(1,),(2,),(3,),(4,),(5,),(6,),(7,),(2,3),(3,3),(2,2,2)]}}
    for j in range(24):
        r=rng('flags',j)
        raw=[[r.randrange(40) for _ in x] for x in xs]
        codes=[encode(x,r.randrange(2)) for x in raw]
        n,m=count(codes)
        assert (n,m)==replay(codes) and n-m<=40
    out=[]
    with (O/'flags.tsv').open('w') as f:
        print('subset','signs','pairs','tokens','letters',sep='\t',file=f)
        for mask in range(1,512):
            a=[x for i,x in enumerate(xs) if mask>>i&1]
            n,m=count(a)
            assert replay(a)==(n,m)
            print(mask,n,m,n-m,(n-m+1)//2,sep='\t',file=f)
            out.append((n-m+1)//2)
    for k in (20,29):
        dp=[0]
        hist=Counter()
        for i,v in enumerate(out,1):
            if v<=k:hist[bin(i).count('1')]+=1
            dp.append(min([dp[i^j]+1 for j in range(1,i+1) if j&i==j and out[j-1]<=k]+[999]))
        info[k]=[hist,dp[-1]]
    info['ranges']=[(min(a),max(a)) for i in range(1,10) for a in [[v for j,v in enumerate(out,1) if bin(j).count('1')==i]]]
    info['seconds']=time.perf_counter()-t
    print(info)
    (O/'flag_summary.json').write_text(json.dumps(info,indent=2)+'\n')

if __name__=='__main__':
    with (D/'queries').open() as f:
        solve([list(map(int,next(f).split()))[1:] for _ in range(9)])
