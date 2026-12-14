"""Obtain prices by LP. Every proof check below uses integer units."""
from common import core,build,line,run,Random,perf_counter,save,eyes,FRAMES,Counter
from origins import scan,members
from covers import size,verify,cover
from math import ceil


def lp(n,legal):
    sets=[1<<i for i in range(n)]+sorted(g for g in legal if size(g)>1)
    assert set(sets)==set(legal)
    text=line([n,len(sets)])+''.join(line([size(g),*members(g)]) for g in sets)
    piv,y,v=run(text,'price')
    shadow=list(map(float,y.split()))
    values=dict(zip(sets,map(float,v.split())))
    assert int(piv)<5000 and len(shadow)==n and len(values)==len(legal)
    denom=1_000_000
    price=[max(0,ceil(x*denom-1e-6)) for x in shadow]
    # Repair any roundoff with an upward correction.
    for g in sets:
        excess=(size(g)-1)*denom-sum(price[i] for i in members(g))
        if excess>0:
            price[members(g)[0]]+=excess
    slack={g:sum(price[i] for i in members(g))-(size(g)-1)*denom for g in sets}
    assert min(slack.values())>=0 and min(price)>=0
    assert all(sum(price[i] for i in range(n) if g>>i&1)>=denom*(size(g)-1) for g in legal)
    info=dict(pivots=int(piv),denom=denom,total=sum(price),floor=n-sum(price)//denom,
              prices=price,tight=sum(x==0 for x in slack.values()),
              integral=sum(x>1-1e-7 for x in values.values()),
              fractional=sum(1e-7<x<1-1e-7 for x in values.values()))
    return info,slack,values


def survey():
    start=perf_counter()
    data={}
    for c in FRAMES:
        f=core.frame(eyes(),c)
        a,z=scan(0,83,f,4,83)
        b,w=scan(1,83,f,4,83)
        assert not a['capped'] and not b['capped'] and z==w
        entry=dict(scans=[a,b])
        for d in range(1,5):
            legal={g for g,v in z.items() if v<=d}
            info,slack,values=lp(83,legal)
            entry[str(d)]=info
            print(c,d,{k:v for k,v in info.items() if k!='prices'},flush=True)
        data[str(c)]=entry
    data['seconds']=round(perf_counter()-start,6)
    save('prices',data)


if __name__=='__main__':
    build('price')
    survey()
