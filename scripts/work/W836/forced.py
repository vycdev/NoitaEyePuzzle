"""One round of necessary conditions from the locally variable front."""
from collections import Counter
from time import process_time
from common import old, IDS, L, base, prepare, rng, save, clock, read, cuts, practice
from edits import emit
from suffix import cases
from exact import TARGETS, invoke

A=30
FULL=(1<<A)-1


def bits(m):
    while m:
        yield (m&-m).bit_length()-1
        m&=m-1


def maskpass(c,ys,ks,front):
    # x -> allowable child coordinates. Prefix grouping by ranks.
    k=bin(front).count('1')
    pos=k
    allow=[]
    for x in range(A):
        if (front>>x)&1:
            allow.append((1<<k)-1)
        else:
            allow.append(1<<pos)
            pos+=1
    nodes={}
    rows=[]
    edges=[]
    for p,y in enumerate(ys):
        h=()
        for t,v in enumerate(y):
            if h not in nodes:
                nodes[h]=len(rows)
                rows.append((1<<(A+int(not h)))-1)
                if h and ks[p][t]<A:
                    edges.append((prev,len(rows)-1,h[-1]))
            i=nodes[h]
            for a in bits(rows[i]):
                if c.D[(a+ks[p][t])%A if t else a][v]<0:
                    rows[i]^=1<<a
            prev=i
            h=h+(v,)
    digits=[None]*len(rows)
    for p,y in enumerate(ys):
        for t in range(len(y)):
            digits[nodes[tuple(y[:t])]]=ks[p][t]
    def emit(p,a,v):
        return c.D[(a+digits[p])%A if p else a][v]
    for p,i,v in reversed(edges):
        for a in bits(rows[p]):
            if not (allow[emit(p,a,v)]&rows[i]):
                rows[p]^=1<<a
    left,right=allow.copy(),[0]*A
    for x,m in enumerate(allow):
        for u in bits(m):
            right[u]|=1<<x
    for p,i,v in edges:
        X=U=0
        for a in bits(rows[p]):
            x=emit(p,a,v)
            X|=1<<x
            U|=allow[x]
        rows[i]&=U
        assert rows[i] and X
        if X&(X-1)==0:
            left[X.bit_length()-1]&=rows[i]
        if rows[i]&(rows[i]-1)==0:
            right[rows[i].bit_length()-1]&=X
    assert all(rows)
    return [[rows[nodes[tuple(y[:t])]] for t in range(len(y))]
            for y in ys],left,right


def physical(c,w,rule):
    # Rank-free, actual-row traversal. Build emission maps directly from Q,C
    # and the deletion lists. Cache the static table between front sets.
    def grow(ps,t):
        i=t+c.frame
        v=w[ps[0]]
        prev=c.B[0] if i==1 else v[i-1]
        deck=list(c.B)
        deck.remove(prev)
        g={}
        for p in ps:
            h=g.setdefault(w[p][i],[])
            if len(w[p])>i+1:
                h.append(p)
        released=t and prev in v[c.frame:i-1]
        offset=rule*c.tape[t] if t and not released else 0
        node={}
        for symbol,kids in g.items():
            f=deck.index(symbol)
            emits={}
            for r in range(A+int(not t)):
                for x,col in enumerate(c.C):
                    if c.Q[r][col]==f:
                        emits[r]=x
            node[symbol]=(emits,grow(kids,t+1) if kids else None)
        return (ps,t,offset,bool(released),node)
    return grow(list(range(len(w))),0)


def setpass(root,w,c,front):
    inside=set(bits(front))
    outside=sorted(set(range(A))-inside)
    k=len(inside)
    after=[set(range(k)) if x in inside else {k+outside.index(x)} for x in range(A)]
    before=[inside.copy() if u<k else {outside[u-k]} for u in range(A)]
    support={}
    def up(node):
        ps,t,offset,free,child=node
        valid=set(range(A+int(not t)))
        for emit,sub in child.values():
            valid.intersection_update(emit)
            if sub:
                choices=up(sub)
                if not sub[3]:
                    valid={r for r in valid if choices & after[emit[r]]}
        assert valid
        support[id(node)]=valid
        return {(r-offset)%A for r in valid}
    up(root)
    out=[[0]*(len(v)-c.frame) for v in w]
    forward=[m.copy() for m in after]
    def down(node,permitted):
        ps,t,offset,free,child=node
        rows=support[id(node)]
        if not free and t:
            rows={r for r in rows if (r-offset)%A in permitted}
        coords={(r-offset)%A if t else r for r in rows}
        assert rows
        for p in ps:
            out[p][t]=sum(1<<v for v in coords)
        for emit,sub in child.values():
            if not sub:
                continue
            xs={emit[r] for r in rows}
            us=down(sub,set.union(*(after[x] for x in xs)))
            if not sub[3]:
                if len(xs)==1:
                    forward[next(iter(xs))]&=us
                if len(us)==1:
                    before[next(iter(us))]&=xs
        return coords
    down(root,None)
    return (out,*[[sum(1<<j for j in v) for v in b] for b in (forward,before)])


def match(left,right):
    owner=[-1]*A
    def add(x):
        for u in bits(left[x]):
            if u in seen or not ((right[u]>>x)&1):
                continue
            seen.add(u)
            if owner[u]<0 or add(owner[u]):
                owner[u]=x
                return True
        return False
    for x in range(A):
        seen=set()
        if not add(x):
            return False
    return True


def test():
    book=base.book('FI30')
    passed=0
    for cid in IDS:
        c=old.cell(cid)
        for rule in (0,1):
            r=rng('suffix',cid,rule)
            front=r.sample(range(A),7)
            order=front+[x for x in range(A) if x not in front]
            pi=[order.index(j) for j in range(A)]
            js=practice.patterns(c,r,book)
            rr={}
            first=r.randrange(31)
            w=[emit(c,[base.C0[p],66,5][:c.frame],first,pi,rule,j,rr,r)[0]
               for p,j in enumerate(js)]
            ys=[L.trace(c,v) for v in w]
            ks=[cuts(c,v,rule) for v in w]
            z=sum(1<<x for x in front)
            a=maskpass(c,ys,ks,z)
            assert a==setpass(physical(c,w,rule),w,c,z)
            _,l,b=a
            assert all(l[x]&(1<<pi[x]) and b[pi[x]]&(1<<x) for x in range(A)) and match(l,b)
            passed+=1
    return passed


def main():
    start=clock()
    t0=process_time()
    prepare(True)
    n=test()
    before=read('exact_eyes')['results']
    total=0.
    details={}
    for data,c,w,ys,ks in cases('eyes'):
        tag=data.partition(' ')[0]
        if tag not in before:
            continue
        prior=before[tag][0]
        used=prior['prior']+prior['inner']+prior['outer']
        rec,fronts,wit=next(invoke(0,[(data,prior['k'],used,55-total-process_time()+t0,-1)]))
        total+=rec['sec']
        assert not wit and rec['status']=='NO' and rec['sha']==prior['sha']
        assert rec['outer']==prior['outer'] and rec['inner']==prior['inner']
        tree=physical(c,w,int(tag[-1]))
        hist=Counter()
        for f in fronts:
            z=maskpass(c,ys,ks,f)
            assert z==setpass(tree,w,c,f)
            _,l,b=z
            ok=match(l,b)
            if 0 in l or 0 in b:
                assert not ok
                hist['both' if not min(l) and not min(b) else 'image' if not min(l) else 'inverse']+=1
            else:
                hist['survives' if ok else 'joint']+=1
        details[tag]=dict(counts=hist,replay=rec)
        print(tag,hist,flush=True)
    assert len(details)==len(TARGETS)
    timing=process_time()-t0
    assert timing+total<=60
    save('forced',dict(start=start,end=clock(),practice=n,python=timing,cpu=total,details=details))


if __name__=='__main__':
    main()
