"""Finite oracles and supplied-key controls. No Eye inputs."""
import itertools
import random
from collections import Counter
from common import *
from assign import Limit, solve
from run import join


def toy(n,A,k,q,s,book):
    prev=0
    y=[]
    for i,x in enumerate(s):
        z=[j for j in range(n) if book[(k[i]+prev+j)%n]==x]
        y.append(z[q[(n+1)*i+len(z)]])
        prev=x
    return Packet(n,A,k,bytes(y),q)


def brute(p,s,books):
    n=p.n;A=p.A
    forced=[set() for _ in range(A)]
    constraints=[[] for _ in range(A)]
    for x,a,b,q in p.events(s):
        forced[x].add(b)
        constraints[x].append((set((a+i)%n for i in range((b-a)%n)),q))
    allb=set.union(*forced)
    if len(allb)!=sum(map(len,forced)):return 0,None
    legal=[];sums={0};ms=[]
    for x in range(A):
        others=allb-forced[x]
        subsets=set()
        for m in range(1,n+2-A):
            for t in itertools.combinations(range(n),m):
                z=set(t)
                if z&others or not forced[x]<=z:continue
                if all(len(z&e)==q[m] for e,q in constraints[x]):subsets.add(t)
        sizes=tuple(sorted(set(map(len,subsets))))
        ms.append(sizes)
        sums={i+j for i in sums for j in sizes}
        legal.append(subsets)
    if not all(ms):return 1,ms
    if n not in sums:return 2,ms
    return 3+int(any(all(part[x] in legal[x] for x in range(A)) for part in books)),ms


def tiny(rng):
    ct=Counter();hist=Counter()
    for n,A in [(4,2),(5,3),(6,3),(7,3)]:
        allbooks=[b for b in itertools.product(range(A),repeat=n) if len(set(b))==A]
        parts=[tuple(tuple(i for i,v in enumerate(b) if v==x) for x in range(A)) for b in allbooks]
        ct['surjections']+=len(parts)
        for rep in range(len(allbooks)+600):
            length=rng.randrange(1,n+1)
            sl=bytes(rng.randrange(A) for _ in range(length))
            sr=bytes(rng.randrange(A) for _ in range(length))
            k=bytes(rng.randrange(n) for _ in range(length))
            draws=[rng.randrange(1,P) for _ in range(length)]
            q=bytes(0 if not m else k[i]%m if rep%2 else ((m-1)*draws[i]+P//2)//P
                    for i in range(length) for m in range(n+1))
            book=allbooks[rep%len(parts)]
            l=toy(n,A,k,q,sl,book)
            r=toy(n,A,k,q,sr,rng.choice(allbooks) if rep>=len(parts) else book)
            if rep>=len(parts) and rep%3==0:
                r=r._replace(y=bytes(rng.randrange(n) for _ in sr))
            p=l.pair(r);s=sl+sr
            status,opts=brute(p,s,parts)
            lim=Limit()
            res,wit=solve(p,s,lim)
            assert res==status,(p,s,res,status)
            if rep<len(parts):assert res==4
            if opts is not None:assert opts==domains(p,s)[1]
            for replay in (False,True):
                assert screen(p,s,replay=replay)[0][0]==min(3,status)
            hist[status]+=1;ct['nodes']+=lim.nodes
            ct['cases']+=1
            if wit:check(p,s,wit)
            if res==4 and not ct['cap']:
                try:solve(p,s,Limit(nodes=0))
                except TimeoutError:ct['cap']+=1
    assert set(hist)==set(range(5)),hist
    return dict(ct,outcomes=dict(hist))


def plants(rng):
    results={}
    for st in settings():
        stats=results.setdefault(W.LANGS[st.lang]+'_'+st.sel,Counter())
        data,starts,_=source(st.lang)
        i,j=(starts[t] for t in rng.sample(range(len(starts)),2))
        while data[j]==data[i]:j=rng.choice(starts)
        book=list(st.book)
        rng.shuffle(book)
        st.book=''.join(book)
        L=data[i:i+64]
        R=data[j:j+64]
        def enc(s):
            return W.encode(st,''.join(st.alpha[x] for x in s))
        g,h=enc(L),enc(R)
        l=packet(st,g);r=packet(st,h)
        for p,s,gs in [(l,L,g),(r,R,h)]:
            assert p==packet(st,gs,True)
            names=list(map(st.alpha.index,st.book))
            forward(st,names,s,gs)
            for x,a,b,q in p.events(s):
                stats['wrap']+=a>b;stats['empty']+=a==b
                stats['singleton']+=names.count(x)==1
            for replay in (False,True):
                assert screen(p,data,[i if s==L else j],replay)[0]==b'\x03'
        # True joint survival at each tier, including equal offsets.
        for ix,pack,fx in ((j,r,h),(i,l,g)):
            lim=Limit()
            shared,rows=join(st,data,[[i],[ix]],[l,pack],[g,fx],lim)
            assert all(row['outcomes'][4]==1 and row['equal']==(i==ix) for row in rows)
            stats['nodes']+=lim.nodes;stats['positive_tiers']+=3
        # Both genuine 64-excerpts individually legal, with different
        # books permuting the two initial letters. Same forced first b.
        ca,cb=st.alpha[L[0]],st.alpha[R[0]]
        st.book=''.join(book).translate(str.maketrans(ca+cb,cb+ca))
        bad=enc(R);z=packet(st,bad)
        assert bad[0]==g[0]
        forward(st,list(map(st.alpha.index,st.book)),R,bad)
        assert solve(z,R,Limit())[0]==4
        assert solve(l.pair(z),L+R,Limit())[0]==0
        assert not sum(row['tested'] for row in join(st,data,[[i],[j]],[l,z],[g,bad],Limit())[1])
        stats['cross_rejected']+=1;stats['cells']+=1
    for stats in results.values():assert min(stats[k] for k in ('wrap','empty','singleton'))>0
    return results


if __name__=='__main__':
    rng=random.Random(742);cpu=time.process_time()
    info=tiny(rng);print(info,flush=True)
    ct=time.process_time()-cpu
    planted=plants(rng);print(planted,flush=True)
    save('controls.json',dict(tiny=info,plants=planted,tiny_cpu=ct,plants_cpu=time.process_time()-cpu-ct))
