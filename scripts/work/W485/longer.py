"""Upper envelopes for positive support beyond the length-two graph."""
from common import *
from bound import bound
from grade_rep import compare,expected
from functools import lru_cache

def routes(graph,a,b):
    found=set()
    blocked=(1<<a[0])|(1<<b[0])
    def dfs(v,mask):
        for w in graph[v]:
            if w==b: found.add(mask)
            bit=1<<w[0]
            if bit&(mask|blocked)==0: dfs(w,mask|bit)
    dfs(a,0)
    # Backward dynamic program with explicit visited-panel tuple.
    todo={(b,frozenset())}
    other=set()
    while todo:
        new=set()
        for v,seen in todo:
            for w in graph[v]:
                if w==a: other.add(sum(1<<z for z in seen))
                if w[0] not in seen and w[0] not in (a[0],b[0]):
                    new.add((w,seen|{w[0]}))
        todo=new
    assert found==other and 0 not in found
    assert {u[0] for u in graph[a]&graph[b]}=={m.bit_length()-1 for m in found if m&(m-1)==0}
    return tuple(sorted(found))

@lru_cache(None)
def pack(masks):
    dp={0:0}
    for m in masks:
        for u,k in list(dp.items()):
            if not m&u: dp[m|u]=max(dp.get(m|u,0),k+1)
    @lru_cache(None)
    def best(seq):
        if not seq: return 0
        bit=seq[0]&-seq[0]
        return max([best(tuple(m for m in seq if not m&bit))]+[
            1+best(tuple(m for m in seq if not m&n)) for n in seq if bit&n])
    assert best(masks)==max(dp.values())
    return best(masks)

def extend(edges):
    groups=defaultdict(list)
    for e in edges: groups[e[0],e[2]].append(e)
    counts={}
    connected={}
    for pair,queries in groups.items():
        parent={}
        def root(v):
            while v in parent: v=parent[v]
            return v
        graph=defaultdict(set)
        for k,block in groups.items():
            if k==pair: continue
            for e in block:
                a,b=e[:2],e[2:]
                graph[a].add(b)
                graph[b].add(a)
                u,v=root(a),root(b)
                if u!=v: parent[u]=v
        for e in queries:
            a,b=e[:2],e[2:]
            masks=routes(graph,a,b)
            counts[e]=pack(masks)
            queue=[a]
            seen={a}
            for h in queue:
                for v in graph[h]-seen:
                    seen.add(v)
                    queue.append(v)
            connected[e]=int(root(a)==root(b))
            assert connected[e]==(b in seen) and (not counts[e] or connected[e])
    return counts,connected

def controls():
    e=(0,0,1,0)
    chain=[e,(0,0,2,0),(2,0,3,0),(1,0,3,0)]
    assert paths(chain)[e]==0 and extend(chain)[0][e]==1
    overlap=chain+[(0,0,2,1),(2,1,4,0),(1,0,4,0)]
    assert extend(overlap)[0][e]==1
    assert extend(overlap+[(0,0,5,0),(1,0,5,0)])[0][e]==2
    ret=[e,(0,0,2,0),(0,1,2,0),(0,1,3,0),(1,0,3,0)]
    a,b=extend(ret)
    assert a[e]==0 and b[e]==1

def main():
    start=time.monotonic()
    controls()
    books=[book(l) for l in ('EN','FI')]
    out={}
    for name in ['rank','rep']:
        path=WORK/(name+'.json')
        seal=read(OUT/('seal.json' if name=='rank' else 'rep_seal.json'))
        assert sha256(path.read_bytes()).hexdigest()==seal['rank']['sha256']
        accum=defaultdict(list)
        counts=defaultdict(Counter)
        for rec in read(path):
            if rec['arm']=='twin': continue
            master=rec['master']
            idx=(master-BASE)%2
            lang=['EN','FI'][idx]
            text=s.graph_copy(s.tree_source(books[idx],s.derive(master,'source'),'P')[0],s.FULL)
            groups=defaultdict(list)
            orig={}
            d=set()
            bad=set()
            for st,i,x,j,y,n,kept,*rest in rec['rows']:
                e=i,x,j,y
                orig[e]=n
                if kept: d.add(e)
                if text[i][x]!=text[j][y]: bad.add(e)
                groups[st].append(e)
            long,conn=extend(orig)
            cnt=counts[lang]
            for e,v in orig.items():
                assert long[e]>=v
                label='false' if e in bad else 'true'
                cnt[f'{label}/{v}/{long[e]}/{conn[e]}']+=1
            q=len(d)
            err=len(bad&d)
            chosen=pick(groups,long,d,'extended',master)[0]
            er,_=expected(groups,long,d,bad)
            n,u,l,z,w=bound(groups,bad,d,long)
            m,v,h,y,t=bound(groups,bad,d,conn)
            assert m==n and w<=er+1e-10 and t<=w+1e-10
            row=[(err-len(bad&chosen))/q,(err-er)/q,(err-w)/q,(err-t)/q]
            if n: row.extend([.5+u/(2*n),1-l/(2*n),1-h/(2*n)])
            accum[lang].append(row)
        for lang,rows in accum.items():
            out[name+'/'+lang]=dict(counts=counts[lang],metrics=[mean(v[k] for v in rows if len(v)>k)
                                                                 for k in range(7)])
    save(OUT/'longer.json',dict(stats=out,seconds=time.monotonic()-start))
    print(out)
if __name__=='__main__': main()
