"""Fresh copy plants in the complete physical atlas, with adjacent-swap negatives."""
from check import *
from audit import group_list, residues
from collections import defaultdict

def geometry():
    bases=list(chain([0],[sum(LENGTHS[:i]) for i in range(1,9)]))
    rows=json.loads(A.read_text())['rows']
    legs=[]
    incidence=defaultdict(set)
    for i,r in enumerate(rows):
        arms=[range(bases[NAMES.index(n)]+a,bases[NAMES.index(n)]+b)
              for n,(a,b) in zip(r['bodies'],r['coordinates'])]
        edges=list(zip(*arms))
        for x,y in edges:incidence[x].add(i);incidence[y].add(i)
        legs.append(edges)
    n=sum(LENGTHS)
    groups=components(list(chain(*legs)),n)
    idx={x:i for i,row in enumerate(groups) for x in row}
    adj=[set() for _ in groups]
    boundaries=[]
    for j,(base,length) in enumerate(zip(bases,LENGTHS)):
        for x in range(base,base+length-1):
            u,v=idx[x],idx[x+1]
            assert u!=v
            adj[u].add(v);adj[v].add(u)
            if x!=base and (x in incidence)!=(x+1 in incidence):
                covered=x if x in incidence else x+1
                boundaries.append((j,x-base,covered,sorted(incidence[covered])))
    boundaries.sort(key=lambda t:len(t[-1])==1)
    assert sum(map(len,legs))==515 and len(incidence)==363
    return bases,legs,groups,idx,adj,boundaries

bases,legs,groups,idx,adj,boundaries=geometry()

def plant(g,sparse):
    signs=[x for x in range(83) if x!=66]
    g.shuffle(signs)
    # 23 further strict pools covering 67 signs, followed by three fives.
    sizes=[2,3,4]*7+[2,2]+[5]*3
    cover=[[66]]+[[signs.pop() for _ in range(k)] for k in sizes]
    assert len(cover)==27 and not signs
    path={idx[x]:0 for x in bases}
    for v in range(len(groups)):
        if v in path:continue
        blocked={path[u] for u in adj[v] if u in path}
        path[v]=g.choice([j for j in range(27) if j not in blocked])
    b=[]
    for base,length in zip(bases,LENGTHS):
        stacks=[]
        for j,r in enumerate(cover):
            deck=r*(1 if sparse and j<24 else 2)
            stacks.append(deck[:])
            g.shuffle(stacks[j])
            stacks[j]=stacks[j][g.randrange(len(deck)):]
        w=[]
        for x in range(base,base+length):
            j=path[idx[x]]
            if not stacks[j]:
                stacks[j]=cover[j]*(1 if sparse and j<24 else 2)
                g.shuffle(stacks[j])
            w.append(stacks[j].pop())
        b.append(w)
    return b,cover

def folded(b):
    wire=list(chain(*b))
    return [[(wire[x],wire[y]) for x,y in core] for core in legs]

def negative(b,cover):
    # Every affected core must have a count contradiction, including overlaps.
    hist=[Counter(w) for w in b]
    for j,k,site,touched in boundaries:
        after=[w[:] for w in b]
        w=after[j]
        if any(w[k] in r and w[k+1] in r for r in cover):continue
        w[k],w[k+1]=w[k+1],w[k]
        if any(x==y for x,y in zip(w,w[1:])):continue
        c=folded(after)
        bad=[]
        for i in touched:
            hit=next(((i,h,p,x,y) for h,(x,y) in enumerate(c[i]) if site in legs[i][h]
                      for p,row in enumerate(hist) if min(row[x],row[y])<=1 and max(row[x],row[y])>=5),None)
            if hit is None:break
            bad.append(hit)
        else:return after,j,k,site,touched,bad

def audit(b,c):
    edges=list(chain(*c))
    r=solve(b,edges)
    assert r['cover'] and not any(mismatches(r['cover'],c))
    stocks(b,r['cover'])
    return r['cover']

def run(i):
    g=rng('overlap',i)
    sparse=i<12
    for attempt in range(100):
        b,cover=plant(g,sparse)
        if set(chain(*b))!=set(range(83)):continue
        neg=negative(b,cover)
        if neg is None:continue
        after,j,k,site,touched,bad=neg
        assert all(w[0]==66 and all(a!=z for a,z in zip(w,w[1:])) for w in b+after)
        c=folded(b)
        other=folded(after)
        for t in (b,after):
            assert len(t)==9 and tuple(map(len,t))==LENGTHS
            for h,row in enumerate(cover):
                tickets=1 if sparse and h<24 else 2
                for word in t:
                    assert pads(word,row,True,tickets) and residues(word,row,tickets)
        for row in cover:
            assert [x for x in b[j] if x in row]==[x for x in after[j] if x in row]
        assert not any(mismatches(cover,c))
        assert [a for a,err in enumerate(mismatches(cover,other)) if err]==touched
        assert [a for a in range(18) if c[a]!=other[a]]==touched
        yes=audit(b,c)
        kept=audit(after,[z for a,z in enumerate(other) if a not in touched])
        for a in touched:
            fail=solve(after,other[a])
            row=fail['conflict']
            assert list(row) in group_list(other[a])
            assert len(row)>5 or any(not residues(w,row,2) for w in after)
        return dict(attempt=attempt,sparse=sparse,before=signature(b),after=signature(after),
                    swap=[j,k,k+1],affected=touched,proof=bad,positive=yes,unaffected=kept)
    raise RuntimeError(i)

if __name__=='__main__':
    t=time.monotonic()
    out=[]
    for i in range(24):
        r=run(i)
        print(i,r['attempt'],r['swap'],r['affected'],flush=True)
        out.append(r)
    save('overlap',out)
    print(time.monotonic()-t)
