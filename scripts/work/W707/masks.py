"""Exact agreement masks. Independent rectangle proof for additive streams."""
from collections import Counter
import itertools
from random import Random
from common import run,job,save,wires,decks,DM,FB,P
from screen import layouts

SITES=[30,31,32]+list(range(38,50))


def plus(row,sites):
    return row+[len(sites)]+sites


def parse(vec,k):
    assert len(vec)%2==0
    return Counter(dict(zip(vec[::2],vec[1::2])))


def literal(row,sites):
    p,g,f,h,n,*z=row
    result=Counter()
    for s in range(1,p):
        x=y=s
        masks=[0,1<<len(sites)]
        for t,(a,b) in enumerate(zip(z,z[h+n:])):
            u,v=g*x%p,g*y%p
            x=(u+a,u+g*a,u*a)[f]%p
            y=(v+b,v+g*b,v*b)[f]%p
            if not x or not y: break
            if t not in sites: continue
            if round(81*u/p)==round(81*v/p): masks[0]|=1<<sites.index(t)
            if u%82==v%82: masks[1]|=1<<sites.index(t)
        else: result.update(masks)
    return result


def floors(n,m,a,b):
    # Sum floor((a*x+b)/m) on 0..n-1 by exchanging the axes.
    total=0
    while True:
        t,a=divmod(a,m)
        u,b=divmod(b,m)
        total+=t*n*(n-1)//2+u*n
        n,b=divmod(a*n+b,m)
        if not n: return total
        a,m=m,a


def bands(p,delta,rule):
    edges=[0,p] if rule else [0]+[((2*i-1)*p+161)//162 for i in range(1,82)]+[p]
    for lo,hi in zip(edges,edges[1:]):
        for d in (delta,delta-p):
            if rule and d%82: continue
            a,b=max(lo,lo-d),min(hi,hi-d)
            if a<b: yield a,b


def additive(row,sites):
    p,g,f,h,n,*z=row
    assert f!=2
    table={}
    dead={0}
    for t in range(h+n):
        a=pow(g,t+1,p)
        offsets=[]
        for i in (0,h+n):
            b=sum(pow(g,t-j+f,p)*z[i+j] for j in range(t))%p
            offsets.append(b)
            dead.add(-(b+z[i+t]*pow(g,f,p))*pow(a,-1,p)%p)
        if t in sites:
            table[1<<sites.index(t)]=(a,offsets[0],(offsets[1]-offsets[0])%p)
    ans=Counter()
    for dm in (0,1):
        active={i:list(bands(p,d,dm)) for i,(_,_,d) in table.items()}
        active={i:v for i,v in active.items() if v}
        base=dm<<len(sites)
        def mask(s):
            m=base
            for i,intervals in active.items():
                a,b,d=table[i]
                x=(a*s+b)%p
                if any(lo<=x<hi for lo,hi in intervals): m|=i
            return m
        if len(active)>2:
            assert p<=8191
            ans.update(mask(s) for s in range(p))
        else:
            ans[base]=p
            for i,v in active.items():
                size=sum(b-a for a,b in v)
                ans[base|i]=size
                ans[base]-=size
            if len(active)==2:
                i,j=active
                a,b,_=table[i]
                c,d,_=table[j]
                u=c*pow(a,-1,p)%p
                v=d-u*b
                hits=0
                for l,r in active[i]:
                    for low,high in active[j]:
                        hits+=floors(r-l,p,u,u*l+v-low)-floors(r-l,p,u,u*l+v-high)
                ans[base]+=hits
                ans[base|i]-=hits
                ans[base|j]-=hits
                ans[base|i|j]+=hits
        ans.subtract(mask(s) for s in dead)
    assert min(ans.values())>=0
    return +ans


def controls():
    rng=Random(707)
    tests=[]
    for p,fb,i in itertools.product((89,251,509,2003),FB,range(12)):
        g=rng.randint(1,p-1)
        w=[[rng.randint(1,83) for _ in range(12)] for _ in range(2)]
        if not i: w[1]=w[0]
        if i%2: w[1][6:]=w[0][6:]
        sites=sorted(rng.sample(range(1,12),2 if i%3==0 else 6))
        row=job(w,fb,6,p,g)
        tests.append((row,sites,literal(row,sites)))
    for prog in ('masks','sparse'):
        sub=[(r,k,c) for r,k,c in tests if prog=='masks' or r[2]==2]
        result,_=run(prog,[plus(r,k) for r,k,c in sub])
        for (r,k,c),v in zip(sub,result):
            assert c==parse(v,len(k)),(prog,r,k,c,v)
            if r[2]!=2: assert additive(r,k)==c,(r,k,c,additive(r,k))
    return dict(cases=len(tests),starts=sum(r[0]-1 for r,k,c in tests))


def features(cnt,rule):
    joint=[0]*16
    main=[0]*13
    longest=0
    best=[]
    prefix=[0]*12
    windows=[0]*12
    count=0
    for m,freq in cnt.items():
        if m>>15!=rule: continue
        count+=1
        word=f'{m&32767:015b}'[::-1]
        run=word[3:]
        joint[word.count('1')]+=freq
        main[run.count('1')]+=freq
        length=max(map(len,run.split('0')))
        longest=max(length,longest)
        for t in range(12):
            if run.startswith('1'*(t+1)): prefix[t]+=freq
            if length>=t+1: windows[t]+=freq
        best.append((run.count('1'),word))
    mx=max(t for t,w in best)
    return dict(distinct_masks=count,main=main,joint=joint,prefix=prefix,longest=longest,
                any_run_at_least=windows,main_max_patterns=sorted(w for t,w in best if t==mx))


def main():
    ctrl=controls()
    print(ctrl,flush=True)
    data,_=wires()
    a,b=data[:2]
    assert [t for t in range(25,50) if a[t-1:t+1]==b[t-1:t+1]]==SITES
    sites=[t-25 for t in SITES]
    rows=layouts(data,decks())
    out=dict(controls=ctrl,sites=SITES,streams={})
    for key in sorted(rows,key=lambda k:rows[k][2]!=2):
        row=rows[key]
        payload=[plus(row,sites)]
        raw,dt=run('masks',payload)
        cnt=parse(raw[0],len(sites))
        print(key,'split traversal',dt,flush=True)
        if row[2]==2:
            ans,sec=run('sparse',payload)
            ref=parse(ans[0],len(sites))
        else:
            import time
            t0=time.monotonic()
            ref=additive(row,sites)
            sec=round(time.monotonic()-t0,4)
        assert cnt==ref,(key,cnt-ref,ref-cnt)
        vals={d:features(cnt,i) for i,d in enumerate(DM)}
        print(key,sec,[(d,v['main'],v['longest']) for d,v in vals.items()],flush=True)
        out['streams'][key]=dict(seconds=[dt,sec],counts_verified=True,**vals)
        # Sparse rows in chronological bit order, first three bits c30..32.
        for i,d in enumerate(DM):
            vals[d]['masks']={f'{m&32767:015b}'[::-1]:v for m,v in sorted(cnt.items()) if m>>15==i}
    save('masks',out)


if __name__=='__main__': main()
