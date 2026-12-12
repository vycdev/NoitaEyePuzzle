"""Repeat the detector under independent keys on the same nine texts. No scoring here."""
from common import *

ARMS=('key0','external','split','distinct')

def draw(base,text,master):
    for attempt in range(10000):
        k=s.key(master+attempt*100000)
        c=circular(text,k)
        if s.legal(c) and s.legal(circular(base,k)):
            assert s.encode(*k,text)==c
            return c,attempt
    raise RuntimeError(master)

def panel_graph(raw):
    adj=defaultdict(set)
    rows=defaultdict(int)
    for i,x,j,y,n in raw:
        for h in range(4,n-4):
            adj[i,x+h,j].add(y+h)
            adj[j,y+h,i].add(x+h)
            rows[i,x+h,j]|=1<<(y+h)
            rows[j,y+h,i]|=1<<(x+h)
    return adj,rows

def support(query,graphs):
    # Sparse relational joins followed by a Boolean block multiplication audit.
    support=[{} for _ in ARMS]
    for i,x,j,y in query:
        n=[0]*4
        for h,k in enumerate(z for z in range(9) if z not in (i,j)):
            for mode,(l,r) in enumerate(((0,0),(1,1),(1,2),(1+2*h,2+2*h))):
                a,ar=graphs[l]
                b,br=graphs[r]
                present=not a[i,x,k].isdisjoint(b[j,y,k])
                assert present==bool(ar[i,x,k]&br[j,y,k])
                n[mode]+=present
        for v,d in zip(n,support):
            d[i,x,j,y]=v
    assert paths(query)==support[0]
    return support

def round_one(index,book_i,det,alt):
    master=BASE+20000+index
    base,_=s.tree_source(book_i,s.derive(master,'source'),'P')
    text=s.project(base,s.FULL)
    assert text==s.graph_copy(base,s.FULL)
    graphs=[]
    attempts=[]
    for j in range(15):
        c,t=draw(base,text,master+3000*j)
        attempts.append(t)
        raw=list(map(list,det(c)))
        assert alt(c)==raw
        graphs.append(panel_graph(raw))
        if not j:
            top=raw
            spans=structure(raw)
            kept,steps=direct(c,margin(raw))
    groups=defaultdict(list)
    for e,v in spans.items(): groups[stratum(max(v))].append(e)
    scores=support(spans,graphs)
    masks=[pick(groups,d,kept,arm,master)[0] for arm,d in zip(ARMS,scores)]
    rows=[[st,*e,int(e in kept),*(d[e] for d in scores),*(int(e in m) for m in masks)]
          for st,edges in sorted(groups.items()) for e in sorted(edges)]
    return dict(master=master,attempts=attempts,raw=top,rows=rows)

def main(shard):
    start=time.monotonic()
    books=[book(l) for l in ('EN','FI')]
    det=s.Detector(WORK)
    s.WORK=WORK/f'shard{shard}'
    s.WORK.mkdir(exist_ok=True)
    alt=distance_detector()
    out=[]
    for i in range(600*shard,600*(shard+1)):
        if time.monotonic()-start>1800: break
        out.append(round_one(i,books[i%2],det,alt))
        if len(out)%100==0: print('key study',shard,len(out),time.monotonic()-start,flush=True)
    seal=save(WORK/f'keys{shard}.json',out)
    summary=dict(rank=seal,n=len(out),seconds=time.monotonic()-start)
    save(OUT/f'key_seal{shard}.json',summary)
    print(summary)
if __name__=='__main__': main(int(sys.argv[1]))
