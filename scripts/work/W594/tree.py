"""Exact longest common unclocked stream on bipartite trees of swap components."""
from counts import paths,brute
from draws import *
from collections import defaultdict,Counter
from itertools import permutations
import math
import time

class Cap(Exception):
    pass


def forest(f,g,m):
    nodes=paths(f,m)+paths(g,m)
    ends=defaultdict(list)
    for i,(r,_) in enumerate(nodes):
        for x in r: ends[x].append(i)
    adj=[{} for _ in nodes]
    for x,(a,b) in ends.items():
        adj[a][x]=b
        adj[b][x]=a
    rem=set(range(len(nodes)))
    trees=[]
    while rem:
        todo=[min(rem)]
        rem.remove(todo[0])
        for v in todo:
            for w in adj[v].values():
                if w in rem:
                    rem.remove(w);todo.append(w)
        if sum(len(adj[v]) for v in todo)!=2*len(todo)-2: raise Cap
        roots=[v for v in todo if not nodes[v][1]]
        if len(roots)>1: raise Cap
        trees.append(roots or todo)
    return nodes,adj,trees


def orientation(nodes,adj,root):
    order=[root]
    link={root:-1}
    for v in order:
        for x,w in adj[v].items():
            if x!=link[v]:
                order.append(w)
                link[w]=x
    rough={}
    bound=0
    for v in reversed(order):
        row,linear=nodes[v]
        counts=[rough[w] for x,w in adj[v].items() if x!=link[v]]
        rough[v]=len(row)-1-row.index(link[v])+sum(counts) if v!=root else 0
        bound=max(bound,math.factorial(len(row))*math.prod(u+1 for u in counts)*(1+rough[v]))
    return bound,order,link


def solve(nodes,adj,root):
    _,order,link=orientation(nodes,adj,root)
    best={}
    visits=0
    for v in reversed(order):
        row,linear=nodes[v]
        limits=[max(best[adj[v][x]]) if x!=link[v] else 0 for x in row]
        parent=row.index(link[v]) if v!=root else -1
        if parent>=0:
            limits[parent]=len(row)-1-parent+sum(limits)
        opts={}
        initial=(bytes(range(len(row))),bytes(len(row)))
        layer={initial:b''}
        visited=0
        while layer:
            nxt={}
            for (p,counts),seq in layer.items():
                visited+=1
                if visited>2000000: raise Cap
                total=len(seq)
                for k,x in enumerate(row):
                    if k==parent: continue
                    sub=best[adj[v][x]].get(counts[k])
                    if sub is None: break
                    total+=sub[0]-counts[k]
                else:
                    s=counts[parent] if parent>=0 else 0
                    if s not in opts or opts[s][0]<total:
                        opts[s]=(total,seq)
                for k in range(len(row)-int(linear)):
                    x=p[k]
                    if counts[x]>=limits[x]: continue
                    q=bytearray(p)
                    j=(k+1)%len(row)
                    q[k],q[j]=q[j],q[k]
                    c=bytearray(counts)
                    c[x]+=1
                    nxt.setdefault((bytes(q),bytes(c)),seq+bytes([row[x]]))
            layer=nxt
        best[v]=opts
        visits+=visited
    def construct(v,k):
        score,seq=best[v][k]
        sub=[(x,construct(w,seq.count(x))) for x,w in adj[v].items() if x!=link[v]]
        return score,seq,sub
    return construct(root,0),visits


def weave(x,y,rng):
    # Uniform ordered merge of two lists.
    a=b=0
    z=bytearray()
    while a<len(x) and b<len(y):
        if rng.randrange(len(x)-a+len(y)-b)<len(x)-a:
            z.append(x[a]);a+=1
        else:
            z.append(y[b]);b+=1
    return bytes(z)+x[a:]+y[b:]


def realize(tree,rng):
    score,seq,sub=tree
    for x,child in sub:
        t=realize(child,rng)
        sep=bytes([x])
        a,b=seq.split(sep),t.split(sep)
        assert len(a)==len(b)
        seq=sep.join(weave(u,v,rng) for u,v in zip(a,b))
    assert len(seq)==score
    return seq


def longest(f,g,m,other=False):
    nodes,adj,trees=forest(f,g,m)
    store=[]
    runs=0
    for roots in trees:
        order=sorted(roots,key=lambda r:orientation(nodes,adj,r)[0])
        root=order[int(other and len(order)>1)]
        tree,nodes_seen=solve(nodes,adj,root)
        store.append(tree);runs+=nodes_seen
    return store,runs


def witness(i,j,n,store):
    rng=rng_for('W594','component-tree',i,j,n)
    for trial in range(1,257):
        rows=[]
        for m in LENGTHS:
            seq=b''
            for tree in store:
                seq=weave(seq,realize(tree,rng),rng)
            assert len(seq)>=m-1
            rows.append(seq[:m-1])
        a=(*running.PAIRS[i],0)
        b=(*running.PAIRS[j],0)
        x=[[0]+running.restore(row,a[:2]) for row in rows]
        y=[[0]+running.restore(row,b[:2]) for row in rows]
        assert max(map(max,x+y))<n
        w=emit(x,a)
        assert w==emit(y,b)
        if samples.full(w) and hamming(x,y)>20:
            packet_shape(w)
            assert audit.invert(w,a)==x and audit.invert(w,b)==y
            assert audit.forward(x,a)==audit.forward(y,b)==w
            return trial,hamming(x,y)
    return None


def main():
    start=time.process_time()
    tiny=0
    for n,r in [(3,2),(4,2),(5,2)]:
        maps=[dict(enumerate(t)) for t in permutations(range(n),r)]
        for f in maps:
            for g in maps:
                try: store,_=longest(f,g,n)
                except Cap: continue
                assert sum(t[0] for t in store)==brute(f,g,n)
                tiny+=1
    print('tiny',tiny,flush=True)
    records=[]
    for i,j,n,a,b in read(OUT/'counts.json')['rows']:
        if min(a,b)<135 or a==100000: continue
        f,g=[{x:(s*x+t)%82 for x in range(n)} for s,t in (running.PAIRS[i],running.PAIRS[j])]
        try:
            store,num=longest(f,g,82)
            length=sum(t[0] for t in store)
            assert length<=min(a,b)
            result=witness(i,j,n,store) if length>=135 else None
            if length<135:
                second,_=longest(f,g,82,True)
                assert length==sum(t[0] for t in second)
            print(i,j,n,num,length,result,flush=True)
            records.append([i,j,n,num,length,result])
        except Cap:
            print(i,j,n,'cap',flush=True)
            records.append([i,j,n,None,None,None])
    write(OUT/'tree.json',dict(cpu=time.process_time()-start,tiny=tiny,rows=records))

if __name__=='__main__':
    main()
