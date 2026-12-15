"""Fixed W819 practice triples, full-menu comparisons and decision."""
from base import *
from collections import Counter
import time

def sample(lang,law,i,batch='W819-main',length=44):
    (changed,copy,tx),key,plants,draws,retries=C.sample(lang,law,i,batch,length)
    size=len(W.TEXT[lang][1])
    red=rng(batch,'redraw',lang,law,i)
    redraw=0
    assert len({row[0] for row in tx})==1
    while key['slots'][tx[0][0]]==0:
        key=V.make_key(law,size,red)
        redraw+=1
    altered=C.encode(law,key,changed)
    plain=C.encode(law,key,tx)
    assert all(row[0]!=D[0] for row in plain+altered)
    return (changed,copy,tx),key,plants,redraw,altered,plain

def source_check(lang,law,i,records,batch='W819-main',length=44):
    (changed,copy,tx),key,plants,redraw,altered,plain=records
    r=random.Random(':'.join(map(str,(805,batch,lang,law,i))))
    tx2,ks,_=SR.letters(r,'N',SR.BOOK[lang])
    assert list(map(bytes,tx))==tx2
    pos=r.getstate()
    size=len(W.TEXT[lang][1])
    p2=SR.emit(r,law,size,tx2)
    order=r.sample(range(9),8)
    alt=list(tx2)
    for k in range(0,8,2):
        p,q=order[k:k+2]
        while True:
            a,b=(r.randrange(49,L[v]-length+1) for v in (p,q))
            if a!=b: break
        seg=bytearray(tx2[p][a:a+length])
        j=r.randrange(10,length-10)
        seg[j]=(seg[j]+r.randrange(1,size))%size
        alt[q]=tx2[q][:b]+seg+tx2[q][b+length:]
        assert (*sum(sorted([(p,a+1),(q,b+1)]),()),length,j)==plants[k//2]
    assert alt==list(map(bytes,changed))
    other=rng(batch,'redraw',lang,law,i)
    n=0
    while p2[0]==D[0]:
        n+=1
        pos=other.getstate()
        p2=SR.emit(other,law,size,tx2)
    assert n==redraw and p2==b''.join(plain)
    r.setstate(pos)
    assert SR.emit(r,law,size,alt)==b''.join(altered)

def overlaps(hits,plants):
    best=[]
    cells=[I.expand([w[:5]]) for w in hits]
    for p,a,q,b,n,j in plants:
        k=max([0]+[min(a+n,x+w)-max(a,x) for u,x,v,y,w,_ in hits
                      if (p,q,b-a)==(u,v,y-x)])
        block={(p,a+t,q,b+t) for t in range(n)}
        assert k==max([0]+[len(c&block) for c in cells])
        best.append(k)
    return best

def practice(lang,law,i):
    records=sample(lang,law,i)
    source_check(lang,law,i,records)
    _,_,plants,redraw,altered,plain=records
    true=i%4
    unrelated=rng('unrelated',lang,law,i).randrange(1,M)
    stats=[]
    for internal,state in [(altered,BASE),(altered,unrelated),(plain,BASE)]:
        wire=convert(internal,D,state,MENU[true])
        assert I.breakpoints(wire)==W.SPRE
        found=search(wire,extra=i<2)
        stats.append([s for s,h in found])
        if len(stats)==1:
            kk=overlaps(found[true][1],plants)
            assert (stats[0][true],found[true][1])==find(internal)
    return [true,redraw,kk,*stats]

def summarize(data):
    t,rr,ov,true,other,none=zip(*data)
    det=[sum(v>=20 for v in row) for row in ov]
    good=sum(v>=3 for v in det)
    bad=[sum(max(x)>=3 for x in group) for group in (other,none)]
    hit=[v[i] for i,v in zip(t,true)]
    wins=sum(h==max(v) and v.count(h)==1 for h,v in zip(hit,true))
    return dict(n=len(t),redraws=sum(rr),detected=Counter(det),truth=Counter(hit),
                maxima=[Counter(map(max,g)) for g in (true,other,none)],unique_wins=wins,
                power=good,controls=bad,
                # The fixed decision applies to a whole language/law group only.
                passed=(good>=400 and max(bad)<=10) if len(t)==500 else None)

def comparison(tag,i):
    r=rng('null',tag,i)
    d,state=D,BASE
    if tag=='head':
        d=bytes(r.sample(D[:74],74))+D[74:]
    else:
        assert tag=='stream'
        state=r.randrange(1,M)
    return d,state

def eyes():
    rows=[bytes(x[1:]) for x in I.E]
    printed=find(rows)
    assert sorted(X.scan(rows,True))==printed[1]
    obs=search(rows,extra=True)
    threshold=max(s for s,h in obs)
    null={}
    for tag in ('head','stream'):
        t=time.perf_counter()
        vals=[]
        for i in range(1999):
            d,state=comparison(tag,i)
            vals.append([s for s,h in search(rows,d,state)])
        save(tag+'.json',vals)
        hist=Counter(map(max,vals))
        tail=1+sum(n for v,n in hist.items() if v>=threshold)
        null[tag]=dict(hist=hist,tail=tail,p=tail/2000,seconds=time.perf_counter()-t)
        print(tag,null[tag],flush=True)
    return dict(printed=printed,settings=obs,maximum=threshold,null=null)

if __name__=='__main__':
    start=time.perf_counter()
    meta=check()
    save('inputs.json',meta)
    practice_stats={}
    for lang,law in C.CELLS:
        t=time.perf_counter()
        vals=[practice(lang,law,i) for i in range(500)]
        name=lang+'-'+law
        save(name+'.json',vals)
        stats=summarize(vals)
        stats['settings']=[summarize(vals[j::4]) for j in range(4)]
        stats['seconds']=time.perf_counter()-t
        practice_stats[name]=stats
        print(name, {k:v for k,v in stats.items() if k!='settings'},flush=True)
    power=all(g['passed'] for g in practice_stats.values())
    eye=eyes()
    hit=eye['maximum']>=3 and max(c['p'] for c in eye['null'].values())<=.01
    decision=('SIGNAL' if hit else 'NOTHING') if power else 'UNCLEAR'
    result=dict(groups=practice_stats,power=power,eye=eye,verdict=decision,seconds=time.perf_counter()-start)
    save('main.json',result)
    print(eye,decision,result['seconds'],flush=True)
