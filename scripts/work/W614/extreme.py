"""Sharp extrema under alphabet constraints, without any language assumption."""
from draws import *
import time,itertools,hashlib
from collections import Counter

def banks(n):
    rows=[]
    for i in range(40):
        inv={running.U[i]*x%82:x for x in range(n)}
        rows.append(inv)
    edges={}
    for i,x in enumerate(rows):
        for j,y in enumerate(rows):
            edges[i,j]=[(z,x[z],y[z]) for z in sorted(x.keys()&y.keys())]
    return edges

def paths(n,a,b,edges):
    left,right=running.PAIRS[a],running.PAIRS[b]
    def states(pair):
        u,v=pair
        return [(u*p+v)%40 for p in range(n)]
    l,r=states(left),states(right)
    # state is a pair of multiplier indices, rather than a pair of letters
    root=l[0],r[0]
    graph={}
    todo=[root]
    while todo:
        node=todo.pop()
        if node in graph:continue
        row=[(z,(l[x],r[y])) for z,x,y in edges[node] if x!=y]
        graph[node]=row
        todo.extend(s for _,s in row if s not in graph)
    if root[0]==root[1]:
        graph[root]=[(z,(l[x],r[y])) for z,x,y in edges[root]]
        # a later equal-index state cannot emit a difference
        todo=[s for _,s in graph[root] if s not in graph]
        while todo:
            node=todo.pop()
            if node in graph:continue
            row=[(z,(l[x],r[y])) for z,x,y in edges[node] if x!=y]
            graph[node]=row
            todo.extend(s for _,s in row if s not in graph)
    alive=[set(graph)]
    for _ in range(135):
        nxt={s for s,g in graph.items() if s[0]!=s[1] and any(t in alive[-1] for z,t in g)}
        if nxt==alive[-1]:break
        alive.append(nxt)
    cache={}
    def choices(s,remaining):
        d=min(remaining,len(alive)-1)
        if (s,d) not in cache:
            cache[s,d]=[e for e in graph[s] if e[1] in alive[d]]
        return cache[s,d]
    if not choices(root,134): return None
    rng=rng_for('W614','extreme',n,a,b)
    for trial in range(1,65):
        w=[]
        for m in LENGTHS:
            u=root
            row=[66]
            for t in range(1,m):
                z,u=rng.choice(choices(u,m-1-t))
                row.append(audit.CHART[row[-1]][(z+17*t)%82])
            w.append(row)
        if samples.full(w):return trial,w
    return False

def short(n,a,b,edges,blank):
    l,r=running.PAIRS[a],running.PAIRS[b]
    first=edges[l[1],r[1]]
    prefixes=[[z] for z,x,y in first if x!=y]
    for z,x,y in first:
        for v,p,q in edges[(x*l[0]+l[1])%40,(y*r[0]+r[1])%40]:
            if (x!=y)+(p!=q)==1:prefixes.append([z,v])
    if not prefixes:return None
    covered=set(sum(blank[:4]+blank[5:],[]))
    for off in range(135):
        for pre in prefixes:
            if len(pre)+off>135:continue
            row=blank[4][:off+1]
            for t in range(off+1,136):
                z=pre[t-off-1] if t-off<=len(pre) else 0
                row.append(audit.CHART[row[-1]][(z+17*t)%82])
            if len(covered.union(row))==83:
                return [off,pre],blank[:4]+[row]+blank[5:]
    return False

def verify(n,a,b,w,target):
    packet_shape(w)
    pair=[]
    ranks=running.ranks(w)
    for k in a,b:
        key=(*running.PAIRS[k],0)
        rows=audit.invert(w,key)
        assert max(map(max,rows))<n
        assert rows==[[0]+running.restore(row,key[:2]) for row in ranks]
        assert w==emit(rows,key)==audit.forward(rows,key)
        pair.append(rows)
    assert hamming(*pair)==target

def main():
    start=time.process_time()
    blank=emit([[0]*m for m in LENGTHS],(1,0,0))
    data={}
    for n in 26,29:
        edges=banks(n)
        stats=Counter()
        misses=[]
        sha=hashlib.sha256()
        for a,b in itertools.combinations(range(64),2):
            for name,res in [('far',paths(n,a,b,edges)),('near',short(n,a,b,edges,blank))]:
                if not res:
                    misses.append([a,b,name,'path' if res is None else 'support'])
                    continue
                tag,w=res
                distance=(1018-9*(a%8==b%8)) if name=='far' else 1
                verify(n,a,b,w,distance)
                stats[str(distance)]+=1
                stats['trial'+str(tag) if name=='far' else 'prefix'+str(len(tag[1]))]+=1
                sha.update(bytes(sum(w,[])))
        data[str(n)]=dict(counts=stats,misses=misses,sha256=sha.hexdigest())
        print(n,stats,len(misses),misses[:5],time.process_time()-start,flush=True)
    write(OUT/'extreme.json',dict(data=data,zero_support=len(set(sum(blank,[]))),cpu=time.process_time()-start))
if __name__=='__main__':main()
