"""Select the smallest denominators and independently replay all three phases."""
import json
from fractions import Fraction as F
from math import gcd,lcm
from model import S,M,P,OUT,Budget,base,save,pm,sha,holds
from prescribed import TABLE
from deal_domain import indices
from coverage import interval


def reader(pt):
    a,b=pt
    den=lcm(a.denominator,b.denominator)
    u,v=int(a*den),int(b*den)
    return lambda n,x: ((den*(n-1)+u)*x+v*P)//(den*P)


def compatible(pt):
    read=reader(pt)
    states,idx,*_=base.deal(S)
    ans=all(read(83-i,x)==idx[i] for i,x in enumerate(states[:9]))
    assert ans==(indices(*pt)==idx[:9])
    return ans


def boundaries(pt,k,pol):
    read=reader(pt)
    lo,hi=0,0
    seq=[]
    x=TABLE
    def cut(t,h):
        nonlocal x
        seen={h} if h is not None else set()
        out=[]
        for i in range(t,t+4096):
            while len(seq)<=i:
                seq.append(read(83,x))
                x=x*1407677000%P
            s=len(seen)
            seen.add(seq[i])
            if len(seen)!=s:
                if h is None and len(seen)==81:
                    out.append(i+1)
                if len(seen)==82:
                    return (out+[i+1]) if h is None else i+1
        raise TimeoutError('eligibility')
    hist=[]
    for h in ([None]*k if pol=='free' else holds(k,pol)[::-1]):
        left,right=cut(lo,h),cut(hi+1,h)
        pair=interval(left,right) if pol=='free' else ((left,right-1) if left<right else None)
        if not pair:
            break
        lo,hi=pair
        hist.append(pair)
    return hist


def free_path(pt,d,k):
    read=reader(pt)
    seq=[]
    x=TABLE
    last=[-1]*83
    reach=[1]
    edges=[None]
    for i in range(d):
        j=read(83,x)
        x=x*1407677000%P
        last[j]=i
        order=sorted(range(83),key=last.__getitem__)
        nxt=0
        row=[]
        for z,h in [(2,order[0]),(1,order[2])]:
            u=last[order[z]]
            if u>=0:
                nxt|=reach[u]<<1
                row.append((u,h))
        reach.append(nxt)
        edges.append(row)
    pos=d
    result=[]
    for i in range(k,0,-1):
        assert reach[pos]>>i&1
        pos,h=next((v,h) for v,h in edges[pos] if reach[v]>>(i-1)&1)
        result.append(h)
    assert pos==0
    return result


def exchange(pt,x,m,s):
    read=reader(pt)
    idx=list(range(m))
    js=[]
    for j in range(m-1,-s,-1):
        x=x*M%P
        t=read(j+1,x)
        js.append(t)
        idx[j],idx[t]=idx[t],idx[j]
    return x,idx,js


def removed(pt,start,m,s):
    a,b=pt
    rem=list(range(m))
    out=[]
    x=start
    while len(rem)>1-s:
        x=pm(x)
        j=int((len(rem)-1+a)*x/P+b)
        out.append(rem[j])
        rem[j]=rem[-1]
        rem.pop()
    return x,rem+out[::-1]


def verify(pt,k,pol,d):
    seed=TABLE*pow(M,-d,P)%P
    hs=free_path(pt,d,k) if pol=='free' else holds(k,pol)
    x=seed
    orders=[]
    lengths=[]
    read=reader(pt)
    for h in hs:
        t,steps,row=base.forward(x,83,pt,1,h)
        used={h}
        seq=[]
        for _ in range(steps):
            assert len(used)<82
            x=pm(x)
            v=read(83,x)
            if v not in used:
                used.add(v)
                seq.append(v)
        missing,=set(range(83))-used
        seq.append(missing)
        assert seq==row and x==t
        orders.append(bytes(v-(v>h) for v in row))
        lengths.append(steps)
    assert x==TABLE and sum(lengths)==d
    u,perm,calls=exchange(pt,x,30,1)
    assert u==S and removed(pt,x,30,1)==(S,perm)
    v,deck,js=exchange(pt,S,83,0)
    assert removed(pt,S,83,0)==(v,deck)
    _,expected,d9,ref=base.deal(S)
    assert v==278659395 and js[:9]==expected[:9] and deck[74:]==d9[74:]
    return dict(k=k,policy=pol,point=list(map(str,pt)),seed=seed,total=d+30,holds=hs,
        lengths=lengths,rank_sha256=sha(b''.join(orders)),shuffle=perm,shuffle_sha256=sha(bytes(perm)),
        swaps=calls,deal_indices=js[:9],deal_sha256=sha(bytes(deck)),different=[i+1 for i,(l,r)
        in enumerate(zip(js,expected)) if l!=r],different_slots=sum(u!=v for u,v in zip(deck,ref)))


def run():
    b=Budget()
    base.check_deal()
    rows=json.loads((OUT/'dates.json').read_text())['results']
    samples=[(r['cell'][0],r['cell'][1]) for r in rows if r['full']]+[(30,'free'),(31,'free')]
    found={}
    tried=admitted=0
    for d in range(1,257):
        for i in range(d+1):
            for j in range(d-i+1):
                if gcd(d,i,j)>1:
                    continue
                pt=F(i,d),F(j,d)
                tried+=1
                if not compatible(pt):
                    continue
                admitted+=1
                for cell in samples:
                    if cell in found:
                        continue
                    k,h=cell
                    hist=boundaries(pt,k,h)
                    if len(hist)==k:
                        result=verify(pt,k,h,hist[-1][0])
                        found[cell]=dict(trial=tried,admitted=admitted,denom=d,interval=hist[-1],**result)
                        print(cell,found[cell],flush=True)
                b.report()
                if len(found)==len(samples):
                    save('shared_witness',dict(tried=tried,admitted=admitted,
                        examples=list(found.values()),time=b.report()))
                    return
    raise TimeoutError('denominator')


if __name__=='__main__':
    run()
