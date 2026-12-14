"""Independent first-order and first-conflict checks for the short proof."""
from common import core,eyes,save,FRAMES,perf_counter,Random,combinations,Counter,plants,encode
from short import load,short,possible
from itertools import product


def order(rows,n=83):
    first=[]
    for i in range(n):
        first.append(tuple(r.index(i) if i in r else 10000 for r in rows))
    adj=[[j for j,b in enumerate(first) if (a,i)<(b,j) and all(x<=y for x,y in zip(a,b))]
         for i,a in enumerate(first)]
    right={}
    def augment(i,seen):
        for j in adj[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in right or augment(right[j],seen):
                right[j]=i
                return True
        return False
    for i in range(n):
        augment(i,set())
    # Verify both a chain cover and a matching-size antichain.
    left={i:j for j,i in right.items()}
    roots=set(range(n))-set(right)
    all_seen=set()
    for i in roots:
        while True:
            assert i not in all_seen
            all_seen.add(i)
            if i not in left:
                break
            assert left[i] in adj[i]
            i=left[i]
    assert len(all_seen)==n
    reachable=set(range(n))-set(left)
    while True:
        targets={j for i in reachable for j in adj[i]}
        assert targets<=set(right)
        extra={right[j] for j in targets}-reachable
        if not extra:
            break
        reachable.update(extra)
    antichain=reachable-targets
    assert len(antichain)==len(roots)
    assert all(not possible(rows,[i,j]) for i,j in combinations(antichain,2))
    return len(roots),sum(map(len,adj))


def first_break(index,g):
    # Merge per-card occurrence times. At compressed rank k find the
    # earliest time two labels are known to disagree.
    earliest={}
    out=10000
    for panel in index:
        last=None
        rank=0
        for t,x in sorted((t,x) for x in g for t in panel[x]):
            if t>=out:
                break
            if x==last:
                continue
            best=earliest.setdefault(rank,{})
            for y,s in best.items():
                if y!=x:
                    out=min(out,max(s,t))
            best[x]=min(t,best.get(x,10000))
            last=x
            rank+=1
    return out


def times(rows,n,virtual):
    index=[]
    for r in rows:
        item=[[] for i in range(n)]
        for t,x in enumerate(r,1-virtual):
            item[x].append(t)
        index.append(item)
    return Counter(first_break(index,g) for g in combinations(range(n),3))


def validate():
    rng=Random(734)
    d=Counter()
    for trial in range(72):
        n=3+trial%5
        rows=[[rng.randrange(n) for _ in range(rng.randrange(9))] for j in range(4)]
        hist=times(rows,n,0)
        width,edges=order(rows,n)
        a,b,_=short(rows,n)
        assert a==edges and b==hist[10000]
        for t in range(9):
            count=sum(possible([r[:t] for r in rows],g) for g in combinations(range(n),3))
            assert count==sum(k for j,k in hist.items() if j>t)
            d['prefixes']+=1
        for i in range(1,1<<n):
            g=[x for x in range(n) if i>>x&1]
            if possible(rows,g):
                assert all(possible(rows,h) for k in (2,3) for h in combinations(g,k))
                d['compatible']+=1
    for fi,b,s,c,off,scatter,groups,src,p in plants(rng):
        rows=encode(groups,s,off,src,p,d)
        if p is not None:
            rows=[[p]+r for r in rows]
        for g in groups:
            assert possible(rows,g)
            d['planted']+=1
        assert order(rows)[0]<=len(groups)
        d['FI' if fi else 'EN']+=1
    return d


def main():
    start=perf_counter()
    d=dict(controls=validate())
    rows=eyes()
    assert rows==load()
    for c in FRAMES:
        virtual=int(c==3)
        f=[r[c-virtual:] for r in rows]
        a,b,floor=short(f)
        hist=times(f,83,virtual)
        assert hist[10000]==b
        width,edges=order(f)
        assert edges==a
        data=dict(pairs=a,triples=b,floor=floor,width=width)
        by_t=[order([r[:t+virtual] for r in f])[0] for t in range(137)]
        assert sorted(by_t)==by_t and by_t[-1]==width
        for q in core.TARGETS:
            cert=next(t for t in range(137) if sum(k for j,k in hist.items() if j>t)<83-2*q)
            earlier,current=[short([r[:t+virtual] for r in f])[1] for t in (cert-1,cert)]
            assert current<83-2*q<=earlier
            data[str(q)]=dict(first_by_triples=cert,before=earlier,after=current,
                              first_by_width=next((i for i,w in enumerate(by_t) if w>q),None))
        print(c,data,flush=True)
        d[str(c)]=data
        d['seconds']=round(perf_counter()-start,6)
        save('certificate',d)


if __name__=='__main__':
    main()
