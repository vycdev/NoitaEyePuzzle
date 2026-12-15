"""Remaining seven alternative words, synthetic only."""
from separate import bits, graph, visit, practice, OUT, save, json, time, masks, screens

def coloured(adj,G):
    full=(1<<len(adj))-1
    calls=0
    count=getattr(int,'bit_count',lambda x:bin(x).count('1'))
    def solve(rem,need):
        nonlocal calls
        calls+=1
        if not need:return []
        if count(rem)<need or calls>100000:return None
        order=[]
        todo=rem
        k=0
        # A clique of mutually compatible sites can contribute at most one.
        while todo:
            k+=1
            q=todo
            while q:
                i=max(bits(q),key=lambda j:count(q&adj[j]))
                order.append((k,i))
                todo^=1<<i
                q&=adj[i]
        for k,i in reversed(order):
            if k<need:return None
            rem^=1<<i
            v=solve(rem&~adj[i],need-1)
            if v is not None:return [i]+v
        return None
    return solve(full,G+1),calls

def weighted(vis,sizes,G):
    unit=100000
    n=len(sizes)
    # Index every possible star by its size and its centre.
    stars=[]
    touches=[[] for _ in range(n)]
    for k in range(1,max(v.bit_length() for v in sizes)):
        clipped=[1|(v&(1<<k)) for v in sizes]
        adj=graph(vis,clipped)
        for e,v in enumerate(clipped):
            if v==1:continue
            mates=list(bits(adj[e]))
            if len(mates)<k:continue
            for j in [e]+mates:touches[j].append(len(stars))
            stars.append((e,k,mates))
    def cost(w,i):
        e,k,mates=stars[i]
        return w[e]+sum(sorted((w[j] for j in mates),reverse=True)[:k])
    best=0
    for order in (list(range(n)),sorted(range(n),key=lambda i:len(touches[i])),
                  sorted(range(n),key=lambda i:sizes[i].bit_length())):
        w=[unit//v.bit_length() for v in sizes]
        for e in order:
            slack=unit-max([w[e]]+[cost(w,i) for i in touches[e]])
            assert slack>=0
            w[e]+=slack
        assert max(w)<=unit and all(cost(w,i)<=unit for i in range(len(stars)))
        best=max(best,sum(w))
        if best>unit*G:return w,best
    return [],best

def main():
    start=time.process_time()
    rec=json.loads((OUT/'separate.json').read_text())
    cell,=[c for c in rec['cells'] if c['remaining']]
    v=practice(return_inputs=True)[cell['i']].split()
    n,G,samp,stop=82,int(v[6]),v[2],int(v[1])
    words,t=screens([v],1)
    ws=[words[0][j] for j in cell['remaining']]
    data=iter(map(int,v[8:]))
    rows=[[next(data) for _ in range(next(data))] for j in range(int(v[3]))]
    output,u=masks([(n,G,samp,stop,rows,ws)],1)
    vals=[]
    for j,w,sizes in zip(cell['remaining'],ws,output[0]):
        vis=visit(n,samp,stop,rows,w)
        adj=graph(vis,sizes)
        cert,calls=coloured(adj,G)
        weights,best=[],0
        if cert:
            assert len(set(cert))==G+1 and all(not (adj[e]>>f&1) for e in cert for f in cert)
        else:
            weights,best=weighted(vis,sizes,G)
        print(j,calls,bool(cert),best,flush=True)
        vals.append(dict(j=j,nodes=calls,sites=cert,weights=weights,best=best))
    cpu=time.process_time()-start
    assert cpu+t+u+sum(rec[k] for k in ('python','screen','peers'))<90
    save('extra',dict(i=cell['i'],cells=vals,screen=t,peers=u,python=cpu))
    print(t,u,cpu)

if __name__=='__main__':main()
