"""Repeat the choice of maximum feasible minimum length in every packet."""
from common import *
import matching as M
import global_check as G
import swaps
from ctypes import CDLL, c_int, c_char_p, c_ubyte, POINTER
from time import perf_counter
import json

dll=CDLL(str(TMP/"nc.dylib"))
pair=dll.pair_nc
pair.argtypes=[c_char_p,c_char_p,c_int,c_int,c_int,c_int,POINTER(c_ubyte)]
pair.restype=c_int
gap=dll.check_gap
gap.argtypes=[c_char_p,c_char_p,c_int,c_int]
gap.restype=c_int
LABELS=(*ARMS,"vary_edit","vary_exact")


def variable(lang,law,i):
    (edit,clean,raw),key,plants,draws,_=sample(lang,law,i,"adaptive")
    rng=stream("adaptive","length",lang,law,i)
    broad=[row[:] for row in raw]
    broken=[row[:] for row in raw]
    placements=[]
    for p,_,q,_,_ in draws:
        n=rng.randint(25,48)
        a=b=0
        while a==b:
            a=rng.randint(50,L[p]-n+1)
            b=rng.randint(50,L[q]-n+1)
        j=rng.randrange(10,n-10)
        seq=raw[p][a-1:a-1+n]
        broad[q][b-1:b-1+n]=seq
        seq[j]=(seq[j]+1+rng.randrange(len(key["slots"])-1))%len(key["slots"])
        broken[q][b-1:b-1+n]=seq
        if p>q:
            p,a,q,b=q,b,p,a
        placements.append((p,a,q,b,n,j))
    for p,a,q,b,n,j in placements:
        assert broad[p][a-1:a-1+n]==broad[q][b-1:b-1+n]
        assert [k for k in range(n) if broken[p][a+k-1]!=broken[q][b+k-1]]==[j]
    return key,zip(LABELS,(edit,clean,raw,broken,broad),(*ARMS,"interrupted","uninterrupted"),
                   (plants,plants,[],placements,placements))


def graph(rows,m,pad,back=False):
    return {(p,q):1 for p,q in M.PAIRS
            if (pair(rows[q],rows[p],L[q],L[p],m,pad,None) if back else
                pair(rows[p],rows[q],L[p],L[q],m,pad,None))}


def common(rows,p,q,m,pad):
    a,b=(c_ubyte*L[p])(),(c_ubyte*L[q])()
    d=pair(rows[p],rows[q],L[p],L[q],m,pad,a)
    rev=pair(rows[q],rows[p],L[q],L[p],m,pad,b)
    if d==999:
        assert rev==999
        return set()
    assert d and rev==-d
    u={(p,i+1,q,i+1+d) for i,x in enumerate(a) if x}
    assert u=={(p,i+1-d,q,i+1) for i,x in enumerate(b) if x}
    return u


def longest(rows,hits,pad,validate=False):
    lo,hi=24,49
    tried={}
    while hi-lo>1:
        m=(lo+hi)//2
        f=tried[m]=graph(rows,m,pad)
        if M.maximum(set(f))==4:
            lo=m
        else:
            hi=m
    # Check at the two boundary lengths with opposite panel orientation.
    # No feasible minimum above an infeasible one by subwindow inclusion.
    for m in (lo,hi):
        if 25<=m<=48:
            assert tried[m]==graph(rows,m,pad,True)
            cnt,forced,_=G.pairing(tried[m])
            assert (cnt>0)==(m==lo)
            if validate:
                cat,_=swaps.catalog(rows,m,pad)
                assert set(tried[m])=={(p,q) for p,q,d in cat}
    if lo==24:
        return 0,(set(),set())
    _,forced,_=G.pairing(tried[lo])
    allowed=set()
    for p,q in forced:
        keep=common(rows,p,q,lo,pad)
        if validate:
            cat,_=swaps.catalog(rows,lo,pad)
            expected=set.intersection(*(swaps.P.direct_intersect(diag,options,lo)
                                      for diag,options in cat.items() if diag[:2]==(p,q)))
            assert keep==expected
        allowed.update(keep)
    return lo,tuple(long_edges(base&allowed) for base in choose(rows,hits))


def checks(data):
    result={}
    for pattern,edit,exact in (("fixed",ARMS[0],ARMS[1]),("variable","vary_edit","vary_exact")):
        summary={}
        for name in ("adaptive","nested"):
            g,h,z=(data[k][name] for k in (edit,exact,"none"))
            summary[name]=dict(use=g["useful"]>=200,interrupted=g["nonempty"]>0 and
                               20*g["error"]<=g["nonempty"],uninterrupted=h["nonempty"]>0 and
                               20*h["error"]<=h["nonempty"],
                               halved=2*g["error"]<=data[edit]["plain"]["error"],none=z["nonempty"]<=10)
        result[pattern]=summary
    return result


def test(lang,law,deadline):
    t0=perf_counter()
    totals={pad:{k:{n:Counter() for n in ("adaptive","nested","plain","minimum")} for k in LABELS} for pad in (0,10)}
    for i in range(1000):
        if perf_counter()>=deadline:
            raise TimeoutError
        key,samples=variable(lang,law,i)
        for tag,tx,arm,places in samples:
            rows=encode(law,key,tx,i<25)
            h=scan(rows)
            oracle=masks(places,arm)
            true=min((n for p,a,q,b,n,j in places),default=0)
            for pad in (0,10):
                out=totals[pad][tag]
                width,options=longest(rows,h,pad,i==0)
                assert width>=true
                out["minimum"][width]+=1
                out["plain"].update(score(choose(rows,h)[0],tx,oracle))
                for name,edges in zip(("adaptive","nested"),options):
                    r=score(edges,tx,oracle)
                    assert check_score(edges,tx,places,arm)==tuple(r[k] for k in ("pairs","wrong","useful_copies"))
                    if true and width<=true:
                        assert r["wrong"]==0 and r["correct_in"]==len(edges)
                    r.update(over=int(0<true<width),over_nonempty=int(0<true<width and bool(edges)),
                             over_error=int(0<true<width and bool(r["wrong"])))
                    out[name].update(r)
        if i in (0,99,499):
            print(lang,law,i+1,round(perf_counter()-t0,2),flush=True)
    stats=dict(totals=totals,tests={p:checks(totals[p]) for p in (0,10)},seconds=round(perf_counter()-t0,3))
    save("adaptive-"+lang+"-"+law+".json",stats)
    print(lang,law,stats["seconds"],stats["tests"],flush=True)


def control():
    # Exhaustive comparison to W785 on arbitrary legal flank maps.
    rng=stream("adaptive","controls")
    hist=Counter()
    for _ in range(1000):
        n=rng.randint(25,48)
        j=rng.randrange(n)
        x=bytes(rng.choices(range(83),k=n))
        a=list(range(83))
        rng.shuffle(a)
        b=a[:]
        for _ in range(rng.randrange(7)):
            s,t=rng.sample(range(83),2)
            b[s],b[t]=b[t],b[s]
        y=bytes([a[z] for z in x[:j]]+[rng.randrange(83)]+[b[z] for z in x[j+1:]])
        left=dict(zip(x[:j],y[:j]))
        right=dict(zip(x[j+1:],y[j+1:]))
        hole=x[j],y[j]
        d=swaps.gaps.distance(swaps.gaps.allowed(left,right,hole,83))
        assert gap(x,y,n,j)==gap(y,x,n,j)==(d<=2)
        hist[d]+=1
    return hist


def run():
    start=perf_counter()
    status={"bridge":control(),"completed":[]}
    try:
        for lang,law in CELLS:
            test(lang,law,start+1500)
            status["completed"].append(lang+"-"+law)
        n3={pad:Counter() for pad in (0,10)}
        for i in range(99):
            r=[bytes(row) for row in X.sample("N3",stream("adaptive","N3",i))[0]]
            for pad,rec in n3.items():
                m,(a,b)=longest(r,scan(r),pad)
                rec.update(packets=1,feasible=int(m>0),adaptive=int(bool(a)),nested=int(bool(b)))
        status["n3"]=n3
        r=[bytes(row[1:]) for row in I.E]
        prev=json.loads((OUT/"shorter.json").read_text())
        eye={}
        for pad in (0,10):
            m,(a,b)=longest(r,scan(r),pad,True)
            expected=next(x for cell in prev["cells"] if cell["lo"]==50 and cell["pad"]==pad
                          for x in cell["group"] if x["n"])
            assert expected["m"]==m and I.expand(expected["runs"])==a
            eye[pad]=dict(m=m,adaptive=list(I.runs(a)),nested=list(I.runs(b)))
        status["eye"]=eye
        print(eye,n3,flush=True)
    except TimeoutError:
        status["timeout"]=True
    save("adaptive.json",dict(status,seconds=round(perf_counter()-start,3)))


if __name__=="__main__":
    run()
