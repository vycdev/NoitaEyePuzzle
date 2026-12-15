"""Common-neighbour condition on the four final practice alternatives."""
from extra import coloured
from separate import bits, visit, practice, OUT, save, json, time, masks, screens, validate, CTRL, random

def tighten(vis,sizes,reverse):
    n=len(vis)
    total=[0]*n
    for k in range(1,max(v.bit_length() for v in sizes)):
        active=sum(1<<j for j,s in enumerate(sizes) if s>>k&1)
        if not active:continue
        arcs=[[] for _ in vis]
        adj=[0]*n
        for e in bits(active):
            obs=[(y,q(k+1)) for y,q in vis[e]]
            if reverse:obs=[(n-1-y,k-z) for y,z in obs]
            cuts=sorted(obs+[(0,0),(n-1,k)])
            for (p,a),(q,b) in zip(cuts,cuts[1:]):
                assert 0<=b-a<=q-p
                if b==a:continue
                region=sum(1<<((e+(d if reverse else -d))%n) for d in range(p+1,q+1))&active
                arcs[e].append((region,b-a))
                adj[e]|=region
        for e in bits(active):
            adj[e]=sum(1<<j for j in bits(adj[e]) if adj[j]>>e&1)
        def permitted(e,j):
            # j itself occupies one place in its gap. The other k-1
            # copies can only come from the intersection.
            others=adj[e]&adj[j]
            if reverse:
                return all(bin(others&r).count('1')>=q-((r>>j)&1) for r,q in arcs[e])
            choices=others|(1<<j)
            return all(bin(choices&r).count('1')>=q for r,q in arcs[e])
        while True:
            new=adj.copy() if reverse else adj
            changed=False
            for e in bits(active):
                for j in bits(adj[e]&((1<<e)-1)):
                    if permitted(e,j) and permitted(j,e):continue
                    new[e]^=1<<j
                    new[j]^=1<<e
                    changed=True
            adj=new
            if not changed:break
        for j in bits(active):total[j]|=adj[j]
    return total

def split(adj,G):
    full=(1<<len(adj))-1
    calls=0
    count=getattr(int,'bit_count',lambda x:bin(x).count('1'))
    def assign(rem,allowed):
        nonlocal calls
        calls+=1
        if not rem:return True
        if calls>200000:return None
        e=min(bits(rem),key=lambda j:(sum(a>>j&1 for a in allowed),count(adj[j]&rem)))
        left=rem^(1<<e)
        for i,v in enumerate(allowed):
            if v>>e&1:
                result=assign(left,allowed[:i]+[v&adj[e]]+allowed[i+1:])
                if result is not False:return result
        if len(allowed)<G:return assign(left,allowed+[adj[e]])
        return False
    return assign(full,[]),calls

def check(vis,sizes):
    a=tighten(vis,sizes,False)
    assert a==tighten(vis,sizes,True)
    return a

def tiny():
    rng=random.Random('813/common')
    pairs=0
    for n in range(3,8):
        for samp in 'RF':
            for t in range(8):
                r=[[rng.randrange(n) for _ in range(t+1)]]
                vis=visit(n,samp,234899046,r,[rng.randrange(n) for _ in range(2)])
                sizes=[1]*n
                books=[]
                for p in CTRL.set_partitions(n):
                    groups=[[j for j in range(n) if p[e]==p[j]] for e in range(n)]
                    if all(CTRL.arc_count(groups[e],e-y,e,n)==q(len(groups[e]))
                           for e,ev in enumerate(vis) for y,q in ev):
                        books.append(p)
                        for e,g in enumerate(groups):sizes[e]|=1<<(len(g)-1)
                adj=check(vis,sizes)
                for p in books:
                    validate(adj,p)
                    assert coloured(adj,len(set(p)))[0] is None
                    assert split(adj,len(set(p)))[0]
                    pairs+=1
    return pairs

def main():
    start=time.process_time()
    controls=tiny()
    rec=json.loads((OUT/'extra.json').read_text())
    v=practice(return_inputs=True)[rec['i']].split()
    n,G,samp,stop=82,int(v[6]),v[2],int(v[1])
    words,t=screens([v],0)
    true=words[0].index(tuple(map(int,v[-n-int(v[4]):-n])))
    indices=[true]+[r['j'] for r in rec['cells'] if not (r['sites'] or r['weights'])]
    ws=[words[0][j] for j in indices]
    data=iter(map(int,v[8:]))
    rows=[[next(data) for _ in range(next(data))] for j in range(int(v[3]))]
    output,u=masks([(n,G,samp,stop,rows,ws)],0)
    vals=[]
    for j,w,sizes in zip(indices,ws,output[0]):
        adj=check(visit(n,samp,stop,rows,w),sizes)
        cert,calls=coloured(adj,G)
        if j==true:
            validate(adj,v[-n:])
            assert not cert
            continue
        result,nodes=None,0
        if cert:
            assert len(set(cert))==G+1 and all(not (adj[e]>>f&1) for e in cert for f in cert)
        else:
            result,nodes=split(adj,G)
        print(j,calls,bool(cert),result,nodes,flush=True)
        vals.append(dict(j=j,nodes=calls,sites=cert,split=result,split_calls=nodes))
    cpu=time.process_time()-start
    assert cpu+t+u<60
    save('common',dict(i=rec['i'],tiny=controls,cells=vals,screen=t,peers=u,python=cpu))
    print(controls,t,u,cpu)

if __name__=='__main__':main()
