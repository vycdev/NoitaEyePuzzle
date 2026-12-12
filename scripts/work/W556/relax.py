"""One-way implications, erasure certificates and free word spacing."""
from guide import OUT,load,rng,S,NAMES
from replay import layout,stems,matrix
from collections import Counter,defaultdict
from itertools import combinations,product
from math import comb
import time,json

def erasures(v,t):
    groups=defaultdict(list)
    for i,c in enumerate(v):
        groups[c].append(i)
    cost=packing=0
    proofs=[]
    for group in groups.values():
        n=len(group)
        mx=max(Counter(t[i] for i in group).values())
        cost+=n-mx
        packing+=min(n//2,n-mx)
        assert mx==max(l for l in range(1,n+1) if any(len({t[i] for i in q})==1 for q in combinations(group,l)))
        pool=group.copy()
        while pool:
            cnt=Counter(t[i] for i in pool).most_common()
            if len(cnt)<2: break
            u,w=[next(i for i in pool if t[i]==c) for c,_ in cnt[:2]]
            proofs.append([u,w])
            pool.remove(u)
            pool.remove(w)
    assert len(proofs)==packing
    assert len(set(sum(proofs,[])))==2*packing and all(t[i]!=t[j] and v[i]==v[j] for i,j in proofs)
    return cost,proofs

def fixed(d):
    rows=[]
    for k,x,y,site,v in layout(d):
        t=x+y
        obs=matrix(v)
        excess=obs-matrix(t)
        cost,pairs=erasures(v,t)
        r=dict(kind=k,site=site,erase=cost,packing=pairs,first=min(excess,key=lambda z:z[::-1],default=None))
        aligned=stems(x,y)
        for p in (1,2):
            ref=matrix(t,p)
            r[str(p)]=dict(missing=len(ref-obs),stems={word:len(q&(obs^ref)) for word,q in aligned.items()})
        rows.append(r)
    return rows

def forward(words,v):
    # Gather previously aligned positions with the same rank. Skips are invisible.
    size=len(v)
    prev=[[j for j in range(i) if v[j]==c] for i,c in enumerate(v)]
    placed=['?']*size
    rem=[sum(map(len,words[i:])) for i in range(len(words)+1)]
    count=nodes=0
    def visit(i,start):
        nonlocal count,nodes
        if start+rem[i]>size: return
        nodes+=1
        for j,c in enumerate(words[i],start):
            if c!='?' and any(placed[k] not in ('?',c) for k in prev[j]):
                return
            placed[j]=c
        end=start+len(words[i])
        if i+1==len(words):
            count+=1
        else:
            visit(i+1,end)
            if end<size:
                placed[end]='?'
                visit(i+1,end+1)
    for start in range(size-rem[0]+1):
        placed[:start]=['?']*start
        visit(0,start)
    return count,nodes

def backward(words,v):
    # Each positioned word forbids a set of starts of every earlier word.
    n=len(v)
    eq=[sum(1<<j for j,y in enumerate(v) if y==x) for x in v]
    L=[len(w) for w in words]
    ends=[sum(L[:i+1]) for i in range(len(L))]
    if n<ends[-1]: return 0
    tables=[]
    for i,w in enumerate(words):
        tab={}
        for end in range(ends[i],ends[i]+n-ends[-1]+1):
            bad={}
            ok=True
            for j,c in enumerate(w,end-len(w)):
                if c=='?': continue
                if bad.get(c,0)>>j&1:
                    ok=False
                    break
                for a in set(''.join(words))-{c,'?'}:
                    bad[a]=bad.get(a,0)|eq[j]
            if ok:
                tab[end]=bad
        tables.append(tab)
    def visit(i,end,bad):
        delta=tables[i].get(end)
        if delta is None: return 0
        start=end-L[i]
        for j,c in enumerate(words[i],start):
            if (bad.get(c,0)>>j)&1: return 0
        if i==0: return 1
        q=bad.copy()
        for c,bits in delta.items():
            q[c]=q.get(c,0)|bits
        return visit(i-1,start,q)+visit(i-1,start-1,q)
    return sum(visit(len(words)-1,e,{}) for e in tables[-1])

def possible(words,n):
    return sum(comb(len(words)-1,g)*max(0,n-sum(map(len,words))-g+1) for g in range(len(words)))

def brute(words,v):
    ok=total=0
    for gaps in product(('', '?'),repeat=len(words)-1):
        t=words[0]+''.join(g+w for g,w in zip(gaps,words[1:]))
        for s in range(len(v)-len(t)+1):
            total+=1
            ok+=all(a==b or '?' in (a,b) or v[s+i]!=v[s+j] for i,a in enumerate(t) for j,b in enumerate(t[:i]))
    assert total==possible(words,len(v))
    return ok

def variants():
    for contract,numeral in product(range(2),repeat=2):
        s=S.replace('SS','S') if contract else S
        yield (s.replace('FOUR','?') if numeral else s).split()

def checks(d):
    for i in range(240):
        r=rng('short',i)
        w=[''.join(r.choices('ABCD?',k=r.randrange(1,5))) for _ in range(r.randrange(1,7))]
        v=r.choices(range(7),k=sum(map(len,w))+r.randrange(-1,7))
        assert forward(w,v)[0]==brute(w,v)==backward(w,v)
    for i in range(24):
        r=rng('break',i)
        w=list(variants())[i%4]
        sep=['?' if r.getrandbits(1) else '' for _ in w[1:]]
        t=w[0]+''.join(g+b for g,b in zip(sep,w[1:]))
        head=d['E3'][0]
        codes=[c for c in range(83) if c!=head]
        r.shuffle(codes)
        v=[]
        for c in t:
            j=2*ord(c)%80
            v.append(codes[j+int(v[-1:]==[codes[j]])])
        assert all(x!=y for x,y in zip([head]+v,v))
        # Isolate a forced violation within THIS at the actual injected location.
        for broken in (False,True):
            q=v.copy()
            if broken: q[2]=q[0]
            assert all(x!=y for x,y in zip([head]+q,q))
            assert all(t[i]==t[j] or '?' in (t[i],t[j]) or q[i]!=q[j] for i in range(len(q)) for j in range(i))!=broken
            n=forward(w,q)[0]
            assert n==backward(w,q)
            if not broken: assert n>=1
            # Grade only the original location and mask for the corruption.
            assert forward([t],q)[0]==backward([t],q)==int(not broken)

def main():
    start=time.monotonic()
    d=load()
    checks(d)
    f=fixed(d)
    for name in sorted({r['kind'] for r in f}):
        rr=[r for r in f if r['kind']==name]
        print(name,len(rr),min(len(r['packing']) for r in rr),min(r['erase'] for r in rr),max(r['erase'] for r in rr),
        [(min(r[p]['missing'] for r in rr),min(sum(r[p]['stems'].values()) for r in rr)) for p in '12'])
    masks=[]
    for w in variants():
        for k,b in d.items():
            v=b[1:]
            count,nodes=forward(w,v)
            assert count==backward(w,v)
            masks.append([w[14],w[-1],k,possible(w,len(v)),count,nodes])
        print(w[14],w[-1],[sum(r[i] for r in masks[-9:]) for i in (3,4,5)])
    res=dict(fixed=f,masks=masks,seconds=time.monotonic()-start)
    (OUT/'relax.json').write_text(json.dumps(res)+'\n')
    print(res['seconds'])
if __name__=='__main__': main()
