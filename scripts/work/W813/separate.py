"""Practice only. Certify lower bounds by sets of mutually incompatible sites."""
from collections import Counter
import json, random, time
from inputs import C, CTRL, OUT, W, save
from controls import practice
from peers import masks, screens, lower

def bits(x):
    while x:
        b=x&-x
        yield b.bit_length()-1
        x^=b

def peers(vis, sizes, reflected):
    n=len(vis)
    ok=[0]*n
    for e,ev in enumerate(vis):
        dist=[0]
        for j in range(1,n):
            dist.append(dist[-1]|1<<((e+(j if reflected else -j))%n))
        for index in bits(sizes[e]^1):
            m=index+1
            if reflected:
                # A peer at distance d must be in at least one of the
                # quota slots between the shortest and longest cuts.
                arcs=sorted([(0,0),(n-1,m-1)]+[(n-1-y,m-1-q(m)) for y,q in ev])
                valid=dist[-1]
                for (a,i),(b,j) in zip(arcs,arcs[1:]):
                    assert 0<=j-i<=b-a
                    if i==j:valid&=~(dist[b]^dist[a])
            else:
                # A peer fits iff no two equal counts straddle it.
                bounds={0:[0,0],m-1:[n-1,n-1]}
                for y,q in ev:
                    lo,hi=bounds.setdefault(q(m),[y,y])
                    bounds[q(m)]=[min(y,lo),max(y,hi)]
                valid=dist[-1]
                for lo,hi in bounds.values():valid&=~(dist[hi]^dist[lo])
            for j in bits(valid):
                if sizes[j]>>index&1:ok[e]|=1<<(n*index+j)
    # Intersect reciprocal possibilities separately for each m.
    full=(1<<n)-1
    adj=[0]*n
    for e in range(n):
        for k in bits(sizes[e]^1):
            for j in bits((ok[e]>>(n*k))&full):
                if ok[j]>>(n*k+e)&1:adj[e]|=1<<j
    return adj

def independent(adj,G):
    full=(1<<len(adj))-1
    count=getattr(int,'bit_count',lambda x:bin(x).count('1'))
    calls=0
    def solve(rem,need):
        nonlocal calls
        calls+=1
        if not need:return []
        if count(rem)<need or calls>5000:return None
        e=min(bits(rem),key=lambda j:count(adj[j]&rem))
        rest=rem^(1<<e)
        result=solve(rest&~adj[e],need-1)
        if result is not None:return [e]+result
        if not adj[e]&rest:return None
        return solve(rest,need)
    return solve(full,G+1),calls

def visit(n,samp,stop,seqs,w):
    vis=[[] for _ in range(n)]
    for row in seqs:
        b=0;s=stop
        for t,y in enumerate(row):
            s=C.nxt(s)
            b=(b+y+w[t%len(w)])%n
            q=(lambda m,s=s:C.rnd(s,m)) if samp=='R' else (lambda m,s=s:s*m//W.P)
            vis[b].append((y,q))
    return vis

def graph(vis,sizes):
    adj=peers(vis,sizes,False)
    assert adj==peers(vis,sizes,True)
    return adj

def validate(adj,book):
    for i,x in enumerate(book):
        for j,y in enumerate(book):
            if x==y and i!=j:assert adj[i]>>j&1

def tiny():
    rng=random.Random('813/separate')
    checks=0
    for n in range(3,7):
        for samp in 'RF':
            for j in range(12):
                seqs=[[rng.randrange(n) for _ in range(j%6+1)]]
                stop=rng.randrange(1,W.P)
                w=[rng.randrange(n) for t in range(3)]
                vis=visit(n,samp,stop,seqs,w)
                valid=[]
                sizes=[1]*n
                for p in CTRL.set_partitions(n):
                    copies=[[j for j in range(n) if p[e]==p[j]] for e in range(n)]
                    if all(CTRL.arc_count(copies[e],e-y,e,n)==q(len(copies[e]))
                           for e,events in enumerate(vis) for y,q in events):
                        valid.append(p)
                        for e,v in enumerate(copies):sizes[e]|=1<<(len(v)-1)
                adj=graph(vis,sizes)
                for p in valid:
                    validate(adj,p)
                    assert independent(adj,len(set(p)))[0] is None
                    checks+=1
    return checks

def main():
    start=time.process_time()
    controls=tiny()
    v=[s.split() for s in practice(return_inputs=True)]
    words,screen=screens(v,0)
    cases=[]
    for a,ws in zip(v,words):
        data=iter(map(int,a[8:]))
        rows=[[next(data) for _ in range(next(data))] for j in range(int(a[3]))]
        cases.append((82,int(a[6]),a[2],int(a[1]),rows,ws))
    output,elapsed=masks(cases,0)
    expected=json.loads((OUT/'peers.json').read_text())['cells']
    control_count=0
    summary=[]
    for i,(case,sizes_by_word) in enumerate(zip(cases,output)):
        n,G,samp,stop,rows,ws=case
        true=tuple(map(int,v[i][-n-int(v[i][4]):-n]))
        certs=[];open_indices=[];calls=0
        for j,(w,sizes) in enumerate(zip(ws,sizes_by_word)):
            if lower(sizes)>G:continue
            vis=visit(n,samp,stop,rows,w)
            adj=graph(vis,sizes)
            sep,nodes=independent(adj,G)
            if w==true:
                assert sep is None
                validate(adj,v[i][-n:])
                control_count+=1
                continue
            calls+=nodes
            if sep is None:open_indices.append(j)
            else:
                assert len(set(sep))==G+1 and all(not (adj[e]>>f&1) for e in sep for f in sep)
                certs.append([j,sep])
        assert len(open_indices)+len(certs)==expected[i]['unresolved']
        if calls:
            print(i,len(certs),len(open_indices),calls,flush=True)
            summary.append(dict(i=i,certs=certs,remaining=open_indices,nodes=calls))
    assert control_count==48
    cpu=time.process_time()-start
    assert cpu+elapsed+screen<90
    save('separate',dict(controls=controls,full=control_count,python=cpu,
                         screen=screen,peers=elapsed,cells=summary))
    print(controls,cpu,elapsed,screen)

if __name__=='__main__':
    main()
