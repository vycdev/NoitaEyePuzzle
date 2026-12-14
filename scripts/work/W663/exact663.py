"""Residual graph DP. Pack nonnegative integer histogram as a polynomial at 2**width."""
from trial663 import Counter, detail, inputs, gaps, w, math, time, save, OUT, json, Fraction
from itertools import product


def distribution(s,size):
    edges=Counter(zip(s,s[1:]))
    width=size.bit_length()
    adj=[[] for _ in range(83)]
    repeats=[]
    shift=0
    for (u,v),m in edges.items():
        unit=1<<shift
        mask=((1<<m)-1)<<shift
        adj[u].append((mask,v))
        if m>1: repeats.append(mask)
        shift+=m
    memo={}
    def rec(u,left):
        # Balance and fixed start identify u from left. Skip deterministic runs.
        extra=0
        while left:
            move=None
            for mask,v in adj[u]:
                bits=left&mask
                if bits:
                    if move is not None:
                        if left not in memo:
                            if len(memo)>=500000: raise OverflowError
                            val=0
                            for mask,v in adj[u]:
                                bits=left&mask
                                if bits:
                                    rem=left^(bits&-bits)
                                    open_count=sum(0<rem&m<m for m in repeats)
                                    val+=rec(v,rem)<<(width*open_count)
                            memo[left]=val
                        return memo[left]<<(extra*width)
                    move=(v,bits&-bits)
            if move is None: return 0
            u,bit=move
            left^=bit
            extra+=sum(0<left&m<m for m in repeats)
        assert u==s[-1]
        return 1<<(width*extra)
    try:
        p=rec(s[0],(1<<shift)-1)
        h=Counter()
        i=0
        while p:
            if p%2**width: h[i]=p%2**width
            i+=1
            p>>=width
        assert sum(h.values())==size
        return h,len(memo)
    finally:
        memo.clear()


def power(h,obs):
    n=sum(h.values())
    top=max(h)
    rows={}
    for b in (199,999,0):
        weights=[]
        ge=n
        coeff=[math.comb(b,j) for j in range((b+1)//20)]
        for t in sorted(h):
            q=ge/n
            chance=(sum(coeff[j]*q**j*(1-q)**(b-j) for j in range((b+1)//20))
                    if b else float(20*ge<=n))
            weights.append((1-q,1-(ge-h[t])/n,min(1,chance),t))
            ge-=h[t]
        rows[b]=dict(powers=[math.fsum((r**k-l**k)*p for l,r,p,t in weights)
                                for k in (1,2,4,8,16,32,64,128,256)],
                     oracle=weights[-1][2],observed=next((p for l,r,p,t in weights if t==obs),None))
    return dict(critical=next((str(t) for l,r,p,t in weights if p),None),
                at_top=h[top]/n,achieve_top=1-(1-h[top]/n)**256,
                upper=sum(m for t,m in h.items() if t>=obs)/n,
                mean=str(sum(t*m for t,m in h.items())/n),rows=rows)


def law(seq,local):
    h=Counter({Fraction(0):1})
    out=[]
    for j,s in enumerate(seq):
        if not detail(s):
            assert local[j]==0
            continue
        size=w.support.count(s)
        a=dict(index=j,size=size,observed=local[j])
        out.append(a)
        try:
            d,a['branches']=distribution(s,size)
        except OverflowError:
            a.update(cap=True)
            h=None
            continue
        if size<=100000:
            assert d==Counter(gaps(t) for t in w.support.trails(s))
        assert local[j] in d
        a.update(hist=sorted(d.items()))
        if h is None: continue
        g=Counter()
        for t,m in d.items():
            f=Fraction(t,len(s)-1)
            for x,n in h.items(): g[f+x]+=n*m
        h=g
    obs=sum(Fraction(t,max(1,len(s)-1)) for t,s in zip(local,seq))
    return dict(spans=out,power=None if h is None else power(h,obs))


if __name__=='__main__':
    start=time.monotonic()
    checks=0
    for s in product(range(3),repeat=8):
        if all(a!=b for a,b in zip(s,s[1:])):
            assert distribution(s,w.support.count(s))[0]==Counter(map(gaps,w.old.exact(s)))
            checks+=1
    obs,draw,runs=inputs()
    raw=json.loads((OUT/'trial.json').read_text())
    eye=law(obs,raw['eye']['local'])
    print(eye['power'],eye['spans'][0].get('branches'),flush=True)
    save('exact',dict(eye=eye,checks=checks,seconds=time.monotonic()-start))
    res={}
    for arm,source in [('pos','base'),('neg','neg')]:
        res[arm]=[]
        for i,row in enumerate(raw[arm]):
            value=law(draw(source,i),row['local'])
            res[arm].append(value)
            print(arm,i,[a.get('branches') for a in value['spans']],flush=True)
    save('conditional',dict(**res,seconds=time.monotonic()-start))
