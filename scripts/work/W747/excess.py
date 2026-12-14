from binary import *
from functools import lru_cache

def compatible(equations):
    # Sparse elimination on augmented GF(2) rows. Bit 0 holds the RHS.
    piv={}
    for x in equations:
        r=(1<<(1+x//272))^(1<<(1+x//2%136))^(x%2)
        while r>1:
            k=r.bit_length()
            if k not in piv:
                piv[k]=r
                break
            r^=piv[k]
        if r==1:return False
    return True

def graph(equations):
    adj={}
    for e in equations:
        x,y,d=e//272,e//2%136,e%2
        adj.setdefault(x,[]).append((y,d))
        adj.setdefault(y,[]).append((x,d))
    color={}
    for i in adj:
        if i in color:continue
        color[i]=0
        stack=[i]
        while stack:
            x=stack.pop()
            for y,k in adj[x]:
                if y in color and color[y]!=color[x]^k:return False
                if y not in color:
                    color[y]=color[x]^k
                    stack.append(y)
    return True

def best(candidates,limit):
    used=0
    def charge():
        nonlocal used
        if used==limit:raise TimeoutError()
        used+=1
    def extend(start,taken,eq):
        charge()
        high=0
        for j in range(start,len(candidates)):
            u,q=candidates[j]
            if not u&taken and compatible(eq+q):
                high=max(high,bits(u)-2+extend(j+1,taken|u,eq+q))
        return high
    def other(options,eq):
        charge()
        if not options:return 0
        degree=Counter()
        for u,q in options:
            t=u
            while t:
                z=t&-t
                degree[z]+=1
                t^=z
        z=max(degree,key=degree.get)
        best=other([(u,q) for u,q in options if not u&z],eq)
        for u,q in options:
            if u&z and graph(q+eq):
                best=max(best,bits(u)-2+other([(v,r) for v,r in options if not v&u],q+eq))
        return best
    try:
        x=extend(0,0,())
        assert x==other(candidates[::-1],())
        return x,used
    except TimeoutError:return None,used

def decode(v):
    bar=v.index('|')
    tokens=[]
    for spec in v[bar+1:]:
        u,*requirements=map(int,spec.split(','))
        tokens.append((u,tuple(requirements)))
    return list(map(int,v[:bar])),tokens

def control():
    rng=Random(747)
    tiny=[]
    for j in range(80):
        n=6
        rows=[[rng.randrange(n) for _ in range(j%6)] for i in range(1+j%4)]
        tiny.append((rows,task(n,rows,6)))
    stats=Counter()
    for (rows,spec),v in zip(tiny,stream([s for r,s in tiny],'hit')):
        row,active=decode(v)
        cases=set()
        actual=0
        for tape in itertools.product(range(2),repeat=len(rows[0])):
            keep=[]
            for m in range(2,7):
                for u in itertools.combinations(range(6),m):
                    if brute(rows,u,tape):
                        cases.add(mask(u))
                        if m>=3:keep.append(mask(u))
            best1=max([0]+[bits(u)-2 for u in keep])
            if any(not x&y for x,y in itertools.combinations(keep,2)):best1=max(best1,2)
            actual=max(actual,best1)
        assert sorted(cases)==sorted(row[7:]) and best(active,CAP)[0]==actual
        stats['tiny']+=1
        stats['positive']+=actual>0
    full=list(plants(rng))
    assert all(v[0]=='0' for v in stream(full,'hit'))
    stats['books']=len(full)
    return stats

def run():
    t=time.monotonic()
    out=dict(controls=control(),cells={})
    out['ctl_s']=time.monotonic()-t
    print(out,flush=True)
    ref=json.loads((OUT/'binary.json').read_text())['cells']
    for k,rows in inputs().items():
        v=stream([task(82,rows,56)],'hit')[0]
        if v[0]=='CAP':rec=dict(cap=True,nodes=int(v[1]),us=int(v[2]))
        else:
            row,active=decode(v)
            nodes,prunes,leaves,starts,cases,vol,us,*pools=row
            assert vol==sum(math.comb(82,m) for m in range(2,57))
            if not ref[k]['cap']:
                assert ref[k]['cases']==cases
                assert {str(i):j for i,j in Counter(map(bits,pools)).items()}==ref[k]['legal']
            x=best(active,CAP-nodes)
            y=best([(u,()) for u in pools if bits(u)>2],CAP-nodes-x[1])
            rec=dict(cap=False,nodes=nodes,prunes=prunes,leaves=leaves,starts=starts,
                     cases=cases,volume=vol,us=us,legal=Counter(map(bits,pools)),options=len(active),
                     shared=x,private=y)
        print(k,rec,flush=True)
        out['cells'][k]=rec
        out['seconds']=time.monotonic()-t
        save('excess',out)
if __name__=='__main__':run()
