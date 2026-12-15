"""A single window whose eight ties survive the widest range of minimum lengths."""
from common import *
import placements as P
import shorter
from ctypes import CDLL, POINTER, c_int, c_char_p, c_ubyte
from time import perf_counter

native=CDLL(str(TMP/"single.dylib")).local_marks
native.argtypes=[c_char_p,c_char_p,c_int,POINTER(c_ubyte)]
native.restype=c_int
TAGS=(*ARMS,"vary_edit","vary_exact","unprotected","two")


def samples(lang,law,i):
    (edit,clean,raw),key,plants,draws,_=sample(lang,law,i,"single")
    rng=stream("single","length",lang,law,i)
    extra=stream("single","stress",lang,law,i)
    abc=len(key["slots"])
    broad=[row[:] for row in raw]
    broken=[row[:] for row in raw]
    anypos=[row[:] for row in raw]
    two=[row[:] for row in edit]
    placements=[]
    unprotected=[]
    for p0,a0,q0,b0,j0 in draws:
        q,p=q0,p0
        n=rng.randint(25,48)
        a=b=0
        while a==b:
            a=rng.randint(50,L[p]-n+1)
            b=rng.randint(50,L[q]-n+1)
        j=rng.randrange(10,n-10)
        seq=raw[p][a-1:a-1+n]
        broad[q][b-1:b-1+n]=seq
        broken[q][b-1:b-1+n]=seq
        anypos[q][b-1:b-1+n]=seq
        broken[q][b-1+j]=(seq[j]+1+rng.randrange(abc-1))%abc
        h=extra.randrange(n)
        anypos[q][b-1+h]=(seq[h]+1+extra.randrange(abc-1))%abc
        second=extra.choice([z for z in range(10,34) if z!=j0])
        t=b0+second-1
        two[q][t]=(two[q][t]+1+extra.randrange(abc-1))%abc
        assert sum(u!=v for u,v in zip(two[q][b0-1:b0+43],two[p][a0-1:a0+43]))==2
        if p>q:
            p,a,q,b=q,b,p,a
        placements.append((p,a,q,b,n,j))
        unprotected.append((p,a,q,b,n,h))
    return key,zip(TAGS,(edit,clean,raw,broken,broad,anypos,two),
                   (plants,plants,[],placements,placements,unprotected,plants))


def verify(rows,diag):
    p,q,d=diag
    labels=defaultdict(list)
    for m in range(25,49):
        opts=set()
        for a,j in P.maps(rows,diag,m,10,50):
            b=a+d
            if j<0 or shorter.distance(rows[p][a-1:a-1+m],rows[q][b-1:b-1+m],j)<=2:
                opts.add((a,j))
        for _,k,_,_ in P.direct_intersect(diag,opts,m):
            labels[k].append(m)
    return labels


def rank(rows,edges,verify_all=False):
    candidates=[]
    masks={}
    for p,a,q,b,n in I.runs(edges):
        diag=p,q,b-a
        start=max(50,50+a-b)
        if diag not in masks:
            x,y=rows[p][start-1:],rows[q][start-1+b-a:]
            length=min(len(x),len(y))
            low=(c_ubyte*length)()
            high=native(x,y,length,low)
            masks[diag]=(high,low)
            if verify_all:
                labels=verify(rows,diag)
                assert {i+start:list(range(z,high+1)) for i,z in enumerate(low) if z}==dict(labels)
        high,low=masks[diag]
        for c in range(max(a,start),a+n-7):
            block=low[c-start:c-start+8]
            if not all(block):
                continue
            assert len(block)==8
            first=max(block)
            candidates.append((-(high-first+1),first,p,c,q,c+b-a))
    return sorted(candidates)


def packet(lang,law,i,counts,verified):
    key,sets=samples(lang,law,i)
    for tag,tx,plants in sets:
        rows=encode(law,key,tx,i<25)
        hits=scan(rows)
        base,edges=choose(rows,hits)
        candidates=rank(rows,edges)
        def wrong(e):
            p,a,q,b=e
            return tx[p][a-1]!=tx[q][b-1]
        g=counts[tag]
        g["plain_error"]+=int(any(map(wrong,base)))
        g["interior_error"]+=int(any(map(wrong,edges)))
        g["interior_nonempty"]+=int(bool(edges))
        g["packets"]+=1
        if not candidates:
            continue
        neg,first,p,a,q,b=candidates[0]
        if not verified[tag]:
            labels=verify(rows,(p,q,b-a))
            assert set.intersection(*(set(labels[t]) for t in range(a,a+8)))==set(range(first,first-neg))
            verified[tag]+=1
        chosen={(p,a+k,q,b+k) for k in range(8)}
        assert chosen<=edges
        nerr=sum(map(wrong,chosen))
        plant=next(((s,n) for u,s,v,t,n,j in plants if (p,q,b-a)==(u,v,t-s)),None)
        short=bool(plant and plant[1]<first)
        inside=bool(plant and a>=plant[0] and a+8<=plant[0]+plant[1])
        if plant and not short and tag not in ("unprotected","two"):
            assert inside and nerr==0
        for threshold in (1,8):
            if -neg<threshold:
                continue
            measures=dict(nonempty=1,useful=int(inside and nerr==0),wrong=nerr,error=int(nerr>0),
                          other=int(nerr>0 and not plant),short_error=int(nerr>0 and short),
                          shorter=int(short),other_diag=int(not plant),span=-neg)
            g.update({str(threshold)+"_"+k:v for k,v in measures.items()})


def summary(totals):
    ans={}
    for k in ("1_","8_"):
        z=totals["none"][k+"nonempty"]
        table=ans[k]={"none":z<=20}
        for tag in TAGS:
            if tag=="none":
                continue
            t=totals[tag]
            n,e=t[k+"nonempty"],t[k+"error"]
            table[tag]=dict(enough=t[k+"useful"]>=400,precision=n>0 and 20*e<=n,
                            halved=2*e<=t["plain_error"])
    return ans


def main():
    start=perf_counter()
    res={}
    for lang,law in CELLS:
        t=perf_counter()
        counts={k:Counter() for k in TAGS}
        verified=Counter()
        for i in range(2000):
            packet(lang,law,i,counts,verified)
            if i in (0,199,999):
                print(lang,law,i+1,round(perf_counter()-t,2),flush=True)
        s=summary(counts)
        res[lang+"-"+law]=dict(counts=counts,verified=verified,tests=s,seconds=round(perf_counter()-t,3))
        print(lang,law,res[lang+"-"+law]["seconds"],flush=True)
        for tag,g in counts.items():
            print(tag,[[g[k+v] for v in ("useful","nonempty","error")] for k in ("1_","8_")],flush=True)
    n3=Counter()
    for i in range(99):
        rows=[bytes(r) for r in X.sample("N3",stream("single","N3",i))[0]]
        candidates=rank(rows,choose(rows,scan(rows))[1])
        n3.update(packets=1,selected=int(bool(candidates)),eight=int(bool(candidates and -candidates[0][0]>=8)))
    rows=[bytes(r[1:]) for r in I.E]
    candidates=rank(rows,choose(rows,scan(rows))[1],True)
    print("eye",candidates,n3,flush=True)
    save("single.json",dict(cases=res,n3=n3,eye=candidates,seconds=round(perf_counter()-start,3)))


if __name__=="__main__":
    main()
