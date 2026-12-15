"""What can be retained without assuming a particular shift is planted?"""
from common import *
import placements as P
import matching as M
import main
from time import perf_counter
import json

BIT={t:1<<j for j,t in enumerate(M.PAIRS)}
MASKS=[sum(BIT[e] for e in p) for p in M.ALL]
FULL=(1<<36)-1
RULES=("plain","local","global")


def sample_var(lang,law,i,batch="variable",low=36,high=48):
    rng=stream(batch,lang,law,i)
    raw,ks,retries=W.plaintext(rng,lang,"N")
    size=len(W.TEXT[lang][1])
    key=V.make_key(law,size,rng)
    clean=[t[:] for t in raw]
    broken=[t[:] for t in raw]
    panels=iter(rng.sample(range(9),8))
    plants=[]
    for p,q in zip(panels,panels):
        n=rng.randint(low,high)
        a=b=0
        while a==b:
            a=rng.randint(50,L[p]-n+1)
            b=rng.randint(50,L[q]-n+1)
        j=rng.randrange(n)
        seq=raw[p][a-1:a+n-1]
        clean[q][b-1:b+n-1]=seq
        seq[j]=(seq[j]+1+rng.randrange(size-1))%size
        broken[q][b-1:b+n-1]=seq
        if p>q:
            p,a,q,b=q,b,p,a
        plants.append((p,a,q,b,n,j))
    for p,a,q,b,n,j in plants:
        assert clean[p][a-1:a-1+n]==clean[q][b-1:b-1+n]
        assert [k for k in range(n) if broken[p][a+k-1]!=broken[q][b+k-1]]==[j]
    return (broken,clean,raw),key,plants


def pairing(flags,check=True):
    ok={e for e,f in flags.items() if f}
    mask=sum(BIT[e] for e in ok)
    yes=no=count=0
    for v in MASKS:
        if v & mask == v:
            yes |= v
            no |= FULL^v
            count+=1
    forced={e for e,b in BIT.items() if b & yes and not b & no}
    possible={e for e,b in BIT.items() if b & yes}
    if check:
        assert (M.maximum(ok)==4)==bool(count)
        assert not count or {e for e in ok if M.maximum(ok-{e})<4}==forced
    return count,forced,possible


def valid_shifts(rows,p,q,m,pad,lo,verify):
    opts=[]
    for d in range(m+lo-1-L[p],L[q]-m-lo+2):
        if not d:
            continue
        result=M.dll.marks(rows[p],rows[q],L[p],L[q],d,m,pad,lo,None,None)
        if verify:
            assert bool(result)==bool(P.maps(rows,(p,q,d),m,pad,lo))
        if result:
            opts.append(d)
    return opts


def select(rows,hits,plants,m=36,pad=0,lo=50,verify=False):
    flags=M.links(rows,m,pad,lo)
    if verify:
        assert M.direct(rows,m,pad,lo)==flags
    count,forced,possible=pairing(flags)
    truth={(p,q):b-a for p,a,q,b,n,j in plants}
    if plants:
        assert forced<=truth.keys()<=possible
    unique=set()
    for p,q in forced:
        shifts=valid_shifts(rows,p,q,m,pad,lo,verify)
        assert shifts and (not plants or truth[p,q] in shifts)
        if len(shifts)==1:
            unique.add((p,q,shifts[0]))
    baseline=long_edges(I.expand((p,a+4,q,b+4,n-8) for p,a,q,b,n,r in hits))
    local,glob=set(),set()
    for d in P.diags(baseline):
        here,_=M.fixed(rows,d,m,pad,lo,verify)
        local.update(here)
        if d in unique:
            glob.update(here)
    choices=dict(plain=baseline,local=long_edges(baseline&local),
                 **{"global":long_edges(baseline&glob)})
    off=sum((p,q) not in possible for p,a,q,b in choices["local"])
    unsupported=sum(truth.get((p,q))!=b-a for p,a,q,b in choices["local"])
    rec=dict(packets=1,feasible=int(count>0),matchings=count,one=int(count==1),
             mandatory=len(forced),unique_shift=len(unique),
             local_outside_matching=off,local_unplanted=unsupported)
    return choices,rec,sorted(forced),sorted(unique)


def case(lang,law,n=2000):
    start=perf_counter()
    totals={arm:{k:Counter() for k in (*RULES,"coverage")} for arm in ARMS}
    for i in range(n):
        texts,key,plants=sample_var(lang,law,i)
        for tx,arm in zip(texts,ARMS):
            r=encode(law,key,tx,i<25)
            hits=scan(r)
            choices,rec,*_=select(r,hits,plants if arm!="none" else [],verify=i<5)
            totals[arm]["coverage"].update(rec)
            for name,edges in choices.items():
                answer=score(edges,tx,masks(plants,arm))
                assert check_score(edges,tx,plants,arm)==tuple(answer[j] for j in ("pairs","wrong","useful_copies"))
                if arm!="none" and name!="plain":
                    assert not answer["side"] and not answer["edits"]
                    if name=="global":
                        assert not answer["wrong"] and answer["pairs"]==answer["correct_in"]
                totals[arm][name].update(answer)
    tests={}
    for k in RULES:
        g,h,m=[totals[a][k] for a in ARMS]
        tests[k]=dict(use=5*g["useful"]>=n,
                      interrupted=g["nonempty"]>0 and 20*g["error"]<=g["nonempty"],
                      uninterrupted=h["nonempty"]>0 and 20*h["error"]<=h["nonempty"],
                      halved=2*g["error"]<=totals["interrupted"]["plain"]["error"],
                      none=100*m["nonempty"]<=n)
    return dict(arms=totals,tests=tests,seconds=round(perf_counter()-start,3))


def eyes():
    rows=[bytes(r[1:]) for r in I.E]
    hits=scan(rows)
    out=[]
    prev=json.loads((OUT/"matching.json").read_text())
    for item in prev["menu"]:
        m,pad,lo=[item[k] for k in ("m","pad","lo")]
        c,r,f,u=select(rows,hits,[],m,pad,lo,verify=True)
        assert r["matchings"]==item["perfect"]
        assert c["local"]==I.expand(item["plain"])
        out.append(dict(m=m,pad=pad,lo=lo,counts=r,required=f,unique=u,
                        runs=list(I.runs(c["global"]))))
    return out


if __name__=="__main__":
    start=perf_counter()
    data={}
    for lang,law in CELLS:
        res=data[lang+"-"+law]=case(lang,law)
        print(lang,law,res["seconds"],res["tests"],flush=True)
        for arm in ARMS:
            print(arm, [[res["arms"][arm][k][v] for v in ("useful","nonempty","error","wrong","pairs")]
                       for k in RULES],flush=True)
    menu=eyes()
    print("nonempty",[(t["m"],t["pad"],t["lo"],t["runs"]) for t in menu if t["runs"]],flush=True)
    save("global.json",dict(cases=data,eye=menu,seconds=round(perf_counter()-start,3)))
