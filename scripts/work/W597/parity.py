from sensitivity import *
from deletions import graph

def independent(q):
    # Sparse paths with the first two contacts on specified panels
    # (both orientations for the undirected pass).
    z=[]
    for parity in [0,1]:
        for und in [False,True]:
            found=set()
            lookup=defaultdict(set)
            adj=[defaultdict(set) for v in q]
            for j,(v,rs) in enumerate(zip(q,runs)):
                for l,h in rs:
                    for i in range(l+(l%2!=parity),h-1,2):
                        a,b=v[i:i+2]
                        lookup[a,b].add(j);adj[j][a].add(b)
                        if und:lookup[b,a].add(j);adj[j][b].add(a)
            for i,j in pairs:
                for x,ys in adj[i].items():
                    for y in ys:
                        for w in adj[j].get(y,()):
                            for k in lookup.get((w,x),()):
                                if k!=i and k!=j:
                                    t=(x,y,w)
                                    found.add(tuple(sorted(t)) if und else min(t,t[1:]+t[:1],t[2:]+t[:2]))
            z.append(len(found))
    return z

def conditional(p,emit=None):
    flips,adj=graph(p)
    n=2**len(flips)
    allbits=(1<<n)-1
    reverse=[
             allbits//((1<<(1<<j))+1)<<(1<<j) for j in range(len(flips))]
    # Trace the actual sites through reversals, retaining parallel edges.
    contacts=defaultdict(list)
    for f,(j,l,h) in enumerate(flips):
        for i in range(l,h-1):
            x,y=p[j][i:i+2]
            contacts[x,y].append((j,i%2,allbits^reverse[f]))
            contacts[y,x].append((j,(l+h-2-i)%2,reverse[f]))
    scores=[0]*5
    def add(k,v):
        # Extend 1-bit lanes to bytes using a precomputed table.
        scores[k]+=int.from_bytes(b''.join(expand[x] for x in v.to_bytes(n//8,'little')),'little')
    expand=[bytes((i>>j)&1 for j in range(8)) for i in range(256)]
    for x,y in contacts:
        if y<=x:continue
        for z in range(x+1,83):
            if (y,z) not in contacts or (z,x) not in contacts:continue
            for und in [False,True]:
                if und and z<y:continue
                sides=[contacts[a,b]+(contacts[b,a] if und else []) for a,b in [(x,y),(y,z),(z,x)]]
                hits=even=odd=0
                for (i,u,a),(j,v,b),(k,w,c) in product(*sides):
                    if len({i,j,k})<3:continue
                    hits|=a&b&c
                    if u==v==w==0:even|=a&b&c
                    if u==v==w==1:odd|=a&b&c
                if not und:add(0,hits)
                add(1+und,even);add(3+und,odd)
    cases=[]
    for i,(t,*stats) in enumerate(zip(*(x.to_bytes(n,'little') for x in scores))):
        if t==15:
            q=[v.copy() for v in p]
            for f,(j,l,h) in enumerate(flips):
                if i>>f&1:q[j][l:h]=q[j][l:h][::-1]
            assert stats==independent(q) and measure(q)[0]==15
            cases.append(stats)
            if emit:emit(q)
    assert len(cases)==292
    return cases

def simulate(p):
    for start in range(0,99999,10000):
        buf=[line([len(v),*v,len(f),*f]) for v,f in zip(p,free)]
        for i in range(start,min(99999,start+10000)):
            seed=struct.unpack('>8I',hashlib.sha256(f'W597|parity|{i}'.encode()).digest())
            buf.append(line([int(i<128),*seed]))
        res=subprocess.run(['generated/work_W597/parity'],input=''.join(buf),capture_output=True,check=True,text=True)
        for i,row in enumerate(res.stdout.splitlines(),start):
            v=list(map(int,row.split()))
            if i<128:
                w=v[4:];q=[]
                for l in L:q.append(w[:l]);w=w[l:]
                assert not w and independent(q)==v[:4]
            yield v[:4]

def contrast(v):
    a,b,c,d=v
    return abs(a-c),abs(4*(a-c)-(b-d))

if __name__=='__main__':
    st=time.perf_counter()
    p=load()
    observed=independent(p)
    z=dict(observed=observed)
    primary=json.loads((out/'primary.json').read_text())
    mixed=Counter()
    for hit in primary['witnesses']:
        for t in product(*hit['sites']):
            if len({a for a,b in t})==3:mixed[sum(b%2 for a,b in t)]+=1
    assert sum(mixed.values())==17
    z['oddStarts']=mixed
    ps={}
    for tag,rows in [('orbit',conditional(p)),('M',list(simulate(p)))]:
        assert len(rows)==(292 if tag=='orbit' else 99999)
        z[tag]=dict(means=list(map(statistics.mean,zip(*rows))))
        for k,x,r in zip(['B','C'],contrast(observed),zip(*map(contrast,rows))):
            a=z[tag][k]=compare(x,r)
            if tag=='orbit':a['p']=a['ge']/len(r)
            ps[tag+k]=a['p']
    z['adjusted']=holm(ps)
    z['seconds']=time.perf_counter()-st
    (out/'parity.json').write_text(json.dumps(z)+'\n')
    print(observed,mixed,ps,z['adjusted'],z['seconds'])
