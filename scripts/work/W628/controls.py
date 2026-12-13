from solve import *

def shuffle(x,i):
    rng=seed('N',i)
    ys=[]
    for s in x:
        while True:
            p=s[1:]
            rng.shuffle(p)
            a=[s[0]]+p
            if all(v!=w for v,w in zip(a,a[1:])): break
        assert Counter(s)==Counter(a)
        ys.append(a)
    return ys

def nulls():
    t=time.perf_counter()
    x=inputs()
    rows=[]
    for i in range(99):
        packet=shuffle(x,i)
        row=[]
        for start in range(2):
            xs=[s[start:] for s in packet]
            g,p=graph(xs)
            assert (g,p)==events(xs)
            q=clique(g)
            assert len(q)==mis(g) and all(g[v]>>w&1 for v,w in itertools.combinations(q,2))
            row.extend([max(p)[0],len(q)])
        rows.append(row)
        if i%10==0:print(i,time.perf_counter()-t,flush=True)
    (OUT/'N.json').write_text(json.dumps(rows)+'\n')
    print(time.perf_counter()-t)

if __name__=='__main__':nulls()
