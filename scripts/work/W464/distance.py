"""Distance certificates, edit controls and split replay. Python standard library."""
from collections import defaultdict, Counter
from itertools import product, combinations, combinations_with_replacement
from functools import lru_cache
import random, json, time
from replay import constraints, independent, pairs, physical
from screen import OUT, BOOKS, ARMS

def assignment(x,e):
    # Hungarian minimization on classes (rows) vs distinct letters plus fresh letters.
    classes=sorted(set(e))
    n=len(classes)
    counts=[Counter(x[i] for i,t in enumerate(e) if t==c) for c in classes]
    cols=sorted(set(x))
    if n<len(cols):
        counts.extend([Counter() for _ in range(len(cols)-n)])
    n=len(counts)
    cols+=[None]*(n-len(cols))
    cost=[[2-c[v] for v in cols] for c in counts]
    u,v,p=[0]*(n+1),[0]*(n+1),[0]*(n+1)
    for i in range(1,n+1):
        p[0]=i
        seen=set()
        dist=[999]*(n+1)
        prev=[0]*(n+1)
        j=0
        while p[j]:
            seen.add(j)
            a=p[j]
            d=999
            for b in range(1,n+1):
                if b in seen: continue
                q=cost[a-1][b-1]-u[a]-v[b]
                if q<dist[b]: dist[b],prev[b]=q,j
                if dist[b]<d: d,k=dist[b],b
            for b in range(n+1):
                if b in seen: u[p[b]]+=d; v[b]-=d
                else: dist[b]-=d
            j=k
        while j:
            p[j]=p[prev[j]]
            j=prev[j]
    return sum(counts[p[b]-1][cols[b-1]] for b in range(1,n+1))

def keep(x,single,edges):
    # Reserve distinct bonus letters on monochromatic pairs, then singleton letters.
    taken={x[i] for i,j in edges if x[i]==x[j]}
    bonus=len(taken)
    taken.update(x[i] for i in single)
    adj=[set((x[i],x[j]))-taken for i,j in edges if x[i]!=x[j]]
    owner={}
    def augment(k,seen):
        for c in adj[k]-seen:
            seen.add(c)
            if c not in owner or augment(owner[c],seen):
                owner[c]=k
                return True
        return False
    return len(taken)+bonus+sum(augment(k,set()) for k in range(len(adj)))

def profiles(n,cap):
    # Blank target cells use a free insertion. Deleted source offsets are skipped.
    for ins in range(cap+1):
        for delete in range(cap+1-ins):
            length=n-ins+delete
            for blank in combinations(range(n),ins):
                for skip in combinations(range(length),delete):
                    src=iter(i for i in range(length) if i not in skip)
                    idx=tuple(None if j in blank else next(src) for j in range(n))
                    yield length,idx,ins+delete,blank,skip

def mask_search(s,n,edges,cap):
    alphabet=set(s)
    masks={c:int(''.join('1' if t==c else '0' for t in reversed(s)),2) for c in alphabet}
    @lru_cache(None)
    def eq(i,j):
        return sum((m>>i)&(m>>j) for m in masks.values())
    for length,idx,base,blank,skip in profiles(n,cap):
        if length>len(s): continue
        upto=cap-base
        allpos=(1<<(len(s)-length+1))-1
        good=[allpos]*(upto+1)
        for i,j in edges:
            a,b=idx[i],idx[j]
            if a is None or b is None: continue
            bits=eq(a,b)
            for k in range(upto,0,-1):
                good[k]=(good[k]&bits)|good[k-1]
            good[0]&=bits
            if not good[-1]: break
        hits=good[-1]
        while hits:
            low=hits&-hits
            start=low.bit_length()-1
            hits-=low
            cost=base+next(i for i,m in enumerate(good) if m&low)
            yield start,length,blank,skip,cost

def lev(a,b):
    row=list(range(len(b)+1))
    for i,c in enumerate(a,1):
        r=[i]
        for j,d in enumerate(b,1):
            r.append(min(row[j]+1,r[-1]+1,row[j-1]+(c!=d)))
        row=r
    return row[-1]

def tests():
    ntest=0
    for e in ('abca','aabb','abba','abacb'):
        n=len(e)
        edges=pairs(e)
        single=[i for i in range(n) if e.count(e[i])==1]
        targets=[''.join(t) for t in product('ab',repeat=n) if all(t[i]==t[j] for i,j in edges)]
        for size in range(n-2,n+3):
            for chars in product('ab',repeat=size):
                s=''.join(chars)
                d=min(lev(s,t) for t in targets)
                best=min([3]+[cost for i,l,_,_,cost in mask_search(s,n,edges,2) if i==0 and l==size])
                assert best==min(3,d)
                if size==n: assert keep(s,single,edges)==assignment(s,e)
                ntest+=1
    return ntest

def direct(x,v):
    for k,i,n,y in [('east3',63,46,x)]+[(k,i,28,x[:28]) for k,i in ARMS[0]]+[
            (k,i,18,x[28:]) for k,i in ARMS[1]]:
        assert all(y[a]==y[b] for a,b in combinations(range(n),2) if v[k][a+i]==v[k][b+i])

def split(lang,runes,v,L,R,B):
    halves=[defaultdict(list),defaultdict(list)]
    for ri,(s,cuts,_) in enumerate(runes,1):
        for side,(n,eq) in enumerate([(28,L),(18,R)]):
            for i in range(len(s)-n+1):
                if not all(s[i+a]==s[i+b] for a,b in eq): continue
                cut=bool(cuts[i] if side else i+n==len(s) or cuts[i+n])
                key=(cut,tuple(s[i+p[side]] for p in B))
                context=i>=28 if side else i+46<=len(s)
                halves[side][key].append((ri,i,context))
    solutions=[]
    for key,left in halves[0].items():
        for (u,i,c),(w,j,d) in product(left,halves[1][key]):
            a=runes[u-1][0][i:i+28]
            b=runes[w-1][0][j:j+18]
            x=a+b
            direct(x,v)
            # If available, inspect the right source's next letter under the
            # E3 repeat at 109 and the unanimous donor continuation.
            nxt=runes[w-1][0][j+18:j+19]
            solutions.append(dict(left=[u,i],right=[w,j],context=c and d,cut=key[0],
                                  text=a+'|'+b,next_letter=nxt,printed=x[10],implied=x[42]))
    return dict(solutions=solutions,arms=[sum(map(len,h.values())) for h in halves])

def run():
    start=time.monotonic()
    report=dict(tests=tests(),books={})
    e,L,R,B=constraints()
    v=physical()
    edges=pairs(e)
    single=[i for i in range(46) if e.count(e[i])==1]
    assert len(single)==28
    rng=random.Random(464403)
    for lang in BOOKS:
        runes=list(independent(lang))
        info=split(lang,runes,v,L,R,B)
        report['books'][lang]=info
        best=0
        winners=[]
        levhits=[]
        near=[]
        hist=Counter()
        for ri,(s,cuts,_) in enumerate(runes,1):
            for i in range(len(s)-45):
                x=s[i:i+46]
                wrong=[(a,b) for a,b in edges if x[a]!=x[b]]
                hist[len(wrong)]+=1
                if len(wrong)<=3:
                    repaired=list(x)
                    for a,b in wrong: repaired[b]=x[a]
                    direct(repaired,v)
                    near.append(dict(runo=ri,start=i,x=x,wrong=wrong,
                                     next_letter=s[i+46:i+47],printed=repaired[10],implied=repaired[42]))
                if len(set(x))+9-len(wrong)<best: continue
                k=keep(x,single,edges)
                if k>best: winners=[]; best=k
                if k==best: winners.append((ri,i,x))
            for i,l,blank,skip,cost in mask_search(s,46,edges,2):
                src=s[i:i+l]
                x=[c for j,c in enumerate(src) if j not in skip]
                for b in blank: x.insert(b,None)
                mismatch=0
                for a,b in edges:
                    if x[a] and x[b] and x[a]!=x[b]: mismatch+=1
                    x[a]=x[b]=x[a] or x[b] or 'a'
                t=''.join(c or 'a' for c in x)
                assert len(skip)+len(blank)+mismatch==cost
                assert lev(src,t)<=cost
                direct(t,v)
                levhits.append((ri,i,l,blank,skip,cost,t))
        for ri,i,x in winners: assert assignment(x,e)==best
        for _ in range(100):
            s=rng.choice(runes)[0]
            i=rng.randrange(len(s)-45)
            x=s[i:i+46]
            assert keep(x,single,edges)==assignment(x,e)
        info.update(exact_min=46-best,winners=winners,levhits=levhits,near=near,hist=hist)
        print(lang,len(info['solutions']),46-best,len(winners),len(near),len(levhits),flush=True)
    report.update(seconds=time.monotonic()-start)
    (OUT/'distance.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__': run()
