"""Count possible disjoint pair sizes, never output or use a pairing."""
from functools import lru_cache
from collections import defaultdict
from itertools import combinations
from time import perf_counter
from prepare557 import D,O,read,tags,eyes,names

def graph(qs):
    d=defaultdict(set)
    for q in qs:
        d[q[0]]
        for x,y in zip(q,q[1:]):d[y].add(x)
    edges=set()
    for x,p in d.items():
        if len(p)<2:
            for y in p or d:
                if x!=y:edges.add(tuple(sorted((x,y))))
    return set(d),edges

def polynomial(nodes,edges):
    adj={x:0 for x in nodes}
    for x,y in edges:
        adj[x]|=1<<y
        adj[y]|=1<<x
    @lru_cache(None)
    def rec(bits):
        # Multiply independent components, including singleton components.
        if not bits:return (1,)
        comp=front=bits&-bits
        while front:
            v=front&-front
            front^=v
            new=adj[v.bit_length()-1]&bits&~comp
            comp|=new
            front|=new
        if bits!=comp:
            a,b=rec(comp),rec(bits^comp)
            z=[0]*(len(a)+len(b)-1)
            for i,f in enumerate(a):
                for j,g in enumerate(b):z[i+j]+=f*g
            return tuple(z)
        x=max(nodes,key=lambda v:bin(adj[v]&bits).count('1') if bits>>v&1 else 0)
        nb=adj[x]&bits
        if not (bits>>x&1 and nb):return (1,)
        rest=bits^(1<<x)
        z=list(rec(rest))
        while nb:
            a=nb&-nb
            nb^=a
            t=rec(rest^a)
            if len(z)==len(t):z.append(0)
            for i,f in enumerate(t):z[i+1]+=f
        return tuple(z)
    return rec(sum(1<<x for x in nodes))

def independent(edges):
    # A maximum matching can always cover a leaf by exchanging one edge.
    if not edges:return 0
    degree=defaultdict(int)
    for x,y in edges:degree[x]+=1;degree[y]+=1
    e=min(edges,key=lambda edge:min(degree[x] for x in edge))
    use=1+independent({t for t in edges if not set(t).intersection(e)})
    if min(map(degree.get,e))==1:return use
    return max(use,independent(edges-{e}))

def bound(qs):
    nodes,edges=graph(qs)
    poly=polynomial(nodes,edges)
    assert len(poly)-1==independent(edges)
    return len(nodes)-len(poly)+1,poly

def main():
    start=perf_counter()
    nodes=set(range(5));all_edges=list(combinations(nodes,2))
    for k in range(1024):
        e={t for i,t in enumerate(all_edges) if k>>i&1}
        poly=polynomial(nodes,e)
        raw=[sum(len({x for t in comb for x in t})==2*j for comb in combinations(e,j)) for j in range(3)]
        while not raw[-1]:raw.pop()
        assert tuple(raw)==poly and independent(e)==len(raw)-1
    runs=read()
    seqs=[list(tags(r)) for r in runs]
    for line in (D/'plants').read_text().splitlines():
        m,r,a,l,j,*both=map(int,line.split())
        z=seqs[r] if not m else list(tags(runs[r],[0]*len(runs[r])))
        assert bound([both[:l]])[0]<=len({x for x,_ in z[a:a+l]})
    prefix=[]
    for z in seqs:
        v=[0]
        for _,mark in z:v.append(v[-1]+mark)
        prefix.append(v)
    _,ys=eyes()
    with (O/'pairs.tsv').open('w') as f:
        print('panel d max_pairs min_slots min_marks max_K enough_K n_max_pairings',file=f)
        for name,q in zip(names,ys):
            b,poly=bound([q])
            l=len(q);d=len(set(q));need=d-44
            high=ok=0
            for z,v in zip(seqs,prefix):
                count=sum(m for _,m in z[:l])
                for i in range(len(z)-l+1):
                    if i:count+=z[i+l-1][1]-z[i-1][1]
                    assert count==v[i+l]-v[i]
                    high=max(high,count);ok+=count>=need
            print(name,d,len(poly)-1,b,need,high,ok,poly[-1],file=f)
        b,poly=bound(ys)
        print('all',len(set(sum(ys,[]))),len(poly)-1,b,'NA NA NA',poly[-1],file=f)
    print(perf_counter()-start)
if __name__=='__main__':main()
