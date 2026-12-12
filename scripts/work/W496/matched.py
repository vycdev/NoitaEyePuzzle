"""Compare to random samples conditioned on distinct registered trie nodes."""
from validate import evaluate_fixed, tr, OUT, t, Random, np, Counter, perf_counter, kills, ORDER
from curve import reps


def order_nodes():
    remaining=set(reps())
    order=[]
    while remaining:
        direction=1 if len(order)%2==0 else -1
        v=min(remaining,key=lambda x:(direction*(x%25),x//25))
        remaining.remove(v)
        order.append(v)
    return order


def menu(s,seed,arm):
    rng=Random(seed)
    nodes=sorted(reps(),key=lambda x:(x%25,x//25))
    clocks=[[v for v in nodes if v%25==j] for j in range(25)]
    sizes=Counter(i%25 for i in s)
    variants=[s]
    for _ in range(999):
        if arm:
            cells=[x for j in range(25) for x in rng.sample(clocks[j],sizes[j])]
        else:
            cells=rng.sample(nodes,len(s))
        variants.append(cells)
    return b''.join(bytes([len(c)]+sorted(c)) for c in variants)


def trace(src,rows,order):
    # Compare canonical class and site first occurrences in one pass.
    f=np.full(256,255,dtype=np.uint8)
    g=np.full((len(rows),83),255,dtype=np.uint8)
    idx=np.arange(len(rows))
    fail=np.zeros(len(rows),bool)
    result=[0]
    for k,i in enumerate(order):
        a,b=src[i],rows[:,i]
        f[a]=min(int(f[a]),k)
        g[idx,b]=np.minimum(g[idx,b],k)
        fail|=f[a]!=g[idx,b]
        result.append(int(fail.sum()))
    assert result[-1]==len(rows)
    return result


def main():
    start=perf_counter()
    d=t.load(OUT/'validate.json')
    tr.RUNES=t.w.book_runes('XXIV')
    fixed=[ORDER[:12],d['subsets'][1],d['subsets'][0]]
    menus=[[menu(s,4971+2*i+arm,arm) for arm in (0,1)] for i,s in enumerate(fixed)]
    order=order_nodes()
    totals=np.zeros((3,2,1000),dtype=np.int64)
    pooled=np.zeros(117,dtype=np.int64)
    good=np.zeros_like(pooled)
    for k,r in enumerate(d['records']):
        p=r['p']
        _,src,rows=tr.make(k//20,p,p,False)
        assert len(rows)==r['D']
        for i,s in enumerate(fixed):
            for arm in range(2):
                counts=evaluate_fixed(src,rows,s,menus[i][arm])
                assert counts[0]==r[['baseline','minimum','prefix'][i]]
                totals[i,arm]+=counts
        a=np.array(trace(src,rows,order))
        for s in fixed:
            assert a[len(s)]==kills(src,rows,order[:len(s)])
        pooled+=a
        good+=(10*a>=9*len(rows))&(len(rows)>0)
        if k%20==19:
            print(tr.RUNES[k//20][0],flush=True)
    t.save(OUT/'matched.json',dict(totals=totals.tolist(),order=order,pooled=pooled.tolist(),
             good=good.tolist(),seconds=perf_counter()-start))


if __name__=='__main__':
    main()
