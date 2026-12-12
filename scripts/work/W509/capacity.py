"""Unlimited disjoint letter banks. Count reuse, no fitting."""
from windows import *

def pairs(b,s):
    for p,v in enumerate(b):
        for rev in range(2):
            for x,g in starts(v,len(s),rev):
                yield (p,x,rev),tuple(g)

def clean(w,g):
    return len(set(g))==len(set(zip(w,g)))

def indexed(left,right,a,t):
    # Forbid every cross-letter equality using bitsets over task placements.
    index=defaultdict(int)
    occurrences=defaultdict(int)
    valid=0
    counts=Counter()
    for j,((p,y,r),v) in enumerate(right):
        if any(t[i]!=t[k] for i,k in matrix(v)): continue
        valid|=1<<j
        for c,h in zip(t,v):
            index[c,h]|=1<<j
            occurrences[h]|=1<<j
    for i,((p,x,r),u) in enumerate(left):
        if any(a[j]!=a[k] for j,k in matrix(u)): continue
        m=valid
        for c,h in zip(a,u):
            m&=~(occurrences[h]^index[c,h])
        while m:
            low=m&-m
            j=low.bit_length()-1
            (q,y,s),v=right[j]
            m-=low
            if p==q and not(x+len(a)<=y or y+len(t)<=x): continue
            yield i,j

def direct(left,right,a,t):
    for i,((p,x,r),u) in enumerate(left):
        if not clean(a,u): continue
        for j,((q,y,s),v) in enumerate(right):
            if p==q and not(x+len(a)<=y or y+len(t)<=x): continue
            if clean(a+t,u+v): yield i,j

def cyclic(s,k,prev=''):
    return [(c,(prev+s[:i]).count(c)%k) for i,c in enumerate(s)]

def possible(a,t,u,v,k):
    # Within either clause each letter must have period k. Every common sign
    # determines the same relative phase within its letter.
    if partition(u)!=partition(cyclic(a,k)) or partition(v)!=partition(cyclic(t,k)): return False
    for c in set(a)&set(t):
        l=[g for g,b in zip(u,a) if b==c]
        r=[g for g,b in zip(v,t) if b==c]
        if not any(all((g==h)==((i-j-shift)%k==0)
            for i,g in enumerate(l) for j,h in enumerate(r)) for shift in range(k)): return False
    return True

def cases(a,t,b):
    left=list(pairs(b,a))
    right=list(pairs(b,t))
    total=[sum(max(0,len(v)-len(a)-len(t))*(max(0,len(v)-len(a)-len(t))+1)*4 for v in b),
           sum(4*(len(u)-len(a))*(len(v)-len(t)) for p,u in enumerate(b) for q,v in enumerate(b) if p!=q)]
    top=max(Counter(a+t).values())
    patterns={(k,r):partition(cyclic(a,k)+cyclic(t,k,'' if r else a))
              for k in range(1,top+1) for r in (False,True)}
    stats=[Counter(),Counter()]
    seq=list(indexed(left,right,a,t))
    assert seq==list(direct(left,right,a,t))
    exemplars={}
    for i,j in seq:
        (p,x,ra),u=left[i]
        (q,y,rt),v=right[j]
        loc=int(p!=q)
        s=stats[loc]
        s['pure']+=1
        g=u+v
        w=a+t
        kmax=max(Counter(c for c,h in set(zip(w,g))).values())
        reused=sum(z in u for z in v)
        s[f'reuse_{reused}']+=1
        if reused>=4:
            s[f'bank_{kmax}']+=1
            exemplars.setdefault(f'{loc}_{kmax}',[p,x,ra,q,y,rt,reused])
        key=partition(g)
        for (k,r),expected in patterns.items():
            if k<kmax: continue
            if key==expected:
                mode=f'{k}_'+('reset' if r else 'carry')
                s[mode]+=1
                s[mode+'_four']+=reused>=4
        if reused>=4:
            for k in range(kmax,top+1):
                if possible(a,t,u,v,k): s[f'phase_{k}']+=1
    return dict(total=total,stats=stats,witnesses=exemplars)

def controls(a,t):
    for k in range(1,max(Counter(a+t).values())+1):
        for r in (False,True):
            g=partition(cyclic(a,k)+cyclic(t,k,'' if r else a))
            u,v=g[:len(a)],g[len(a):]
            assert clean(a+t,g) and possible(a,t,u,v,k)
            for p in (0,1):
                l=[((0,1,0),u)]
                z=[((p,30,1),v),((p,30,1),u[:1]+v[1:])]
                assert list(indexed(l,z,a,t))==list(direct(l,z,a,t))==[(0,0)]
                if not p: assert not list(indexed(l,[((0,3,1),v)],a,t))

if __name__=='__main__':
    tic=time.monotonic()
    b,_,_=load()
    result={}
    for a in (A,B):
        controls(a,T)
        result[a]=cases(a,T,b)
        print(a,result[a],flush=True)
    result['seconds']=time.monotonic()-tic
    print(result['seconds'])
    (OUT/'capacity.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
