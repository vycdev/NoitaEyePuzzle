"""Constructive upper bound using exact two-doubleton copies."""
from screen import *
from itertools import permutations


def fits(parts,w,omit):
    bank=defaultdict(list)
    for i,s,x,edges in parts:
        d=w-len(x)
        if not 0<=d<=omit:
            continue
        for holes in combinations(range(w),d):
            keep=[j for j in range(w) if j not in holes]
            mapped=frozenset((keep[a],keep[b]) for a,b in edges)
            bank[i].append((s,holes,mapped))
    def visit(ids,ties,picked):
        if not ids:
            remaining=[k for k in range(w) if all(k not in e for e in ties)]
            if len(remaining)<2*(5-len(ties)):
                return
            for extra in permutations(remaining,2*(5-len(ties))):
                full=ties|set(zip(extra[::2],extra[1::2]))
                if all(all(sum(j in e for e in full)==1 for j in holes) and
                       not any(a in holes and b in holes for a,b in full)
                       for i,s,holes in picked):
                    return full,picked
            return
        i=ids[0]
        for s,holes,known in bank[i]:
            pool=ties|known
            if len(pool)>5 or len({v for e in pool for v in e})!=2*len(pool):
                continue
            legs=picked+[(i,s,holes)]
            if any(a in h and b in h for a,b in pool for _,_,h in legs):
                continue
            hit=visit(ids[1:],pool,legs)
            if hit:
                return hit
    for ids in combinations(sorted(bank,key=lambda i:len(bank[i])),4):
        hit=visit(ids,frozenset(),[])
        if hit:
            return hit


def verify(hit,w,rows,mask):
    edges,picked=hit
    assert len(set(i for i,s,h in picked))==4
    src=list(range(w))
    for a,b in edges:
        src[b]=a
    shape=code(src)
    assert w-len(set(shape))==5 and no_doubles(shape)
    result=[]
    for i,s,h in picked:
        x=rows[i][s:s+w-len(h)]
        assert len(x)==w-len(h) and mask[i].isdisjoint(range(s,s+len(x)))
        y=bytes(v for k,v in enumerate(shape) if k not in h)
        f={}
        for u,v in zip(y,x):
            f.setdefault(u,v)
        assert len(f)==len(set(f.values()))==len(set(shape))
        text=bytes(f[v] for v in shape)
        cost=len(h)+sum(f[u]!=v for u,v in zip(y,x))
        assert cost==3
        d=list(range(len(x)+1))
        for a in text:
            new=[d[0]+1]
            for j,b in enumerate(x):
                new.append(min(new[-1]+1,d[j+1]+1,d[j]+(a!=b)))
            d=new
        assert d[-1]<=3
        result.append(dict(panel=PANELS[i],start=s,holes=h,labels=[f[j] for j in range(len(f))],
                           distance=d[-1]))
    return dict(shape=list(shape),legs=result)


def main():
    start=time.perf_counter()
    rows,_,m=inputs()
    parts=[]
    for n in range(7,33):
        for i,s in places(rows,m[1],n):
            x=rows[i][s:s+n]
            if n-len(set(x))==2 and max(Counter(x).values())==2:
                edges=[(a,b) for a,b in combinations(range(n),2) if x[a]==x[b]]
                parts.append((i,s,x,edges))
    for omit in range(4):
        for w in W+tuple(k for k in range(10,36) if k not in W):
            hit=fits(parts,w,omit)
            if hit:
                data=verify(hit,w,rows,m[1])
                data['seconds']=time.perf_counter()-start
                print(data)
                (OUT/'tight.json').write_text(json.dumps(data,indent=1)+'\n')
                return
    raise AssertionError('No witness in restricted construction')


if __name__=='__main__':
    main()
