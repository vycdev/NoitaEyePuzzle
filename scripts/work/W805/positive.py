"""Condition a single planted change to have W785's observed two-change return."""
from common import *
from operator import itemgetter
from time import perf_counter
from conditional_replay import Trace


def conditional(rng,law,size,x,y):
    trace=Trace(rng)
    original=V.make_key(law,size,trace)
    s=trace.original()
    slots=original["slots"]
    h=[s.index(slots[i]) for i in (x,y)]
    swap=rng.randrange(2)
    a,b=(x,y) if not swap else (y,x)
    u,v=rng.sample(sorted(set(range(83))-set(h)),2)
    new={"slots":slots,"U":original["U"][:],"Ulist":original["Ulist"][:]}
    for z,i,j in [(a,*h),(b,u,v)]:
        row=s[:]
        row[i],row[j]=row[j],row[i]
        assert row.index(slots[z])==h[1-swap] and row.index(slots[z]) not in slots
        new["Ulist"][z]=row
        new["U"][z]=itemgetter(*row)
    return original,new,(h[1-swap],u,v)


def quick(key,sites,suffix):
    # To see the simultaneous reprint, visit the common slot. The disjoint
    # second change also requires a visit to one of the other two slots.
    p,q,r=sites
    first=second=False
    for z in suffix:
        here=key["slots"][z]
        first|=here==p
        second|=here in (q,r)
        if first and second:
            return True
        move=key["Ulist"][z]
        p,q,r=move.index(p),move.index(q),move.index(r)
    return False


def local(key,law,pair):
    x,y=[V.encode(law,key,t,W.D[:],W.D,None)[0] for t in pair]
    if not any((x[j],y[j])==(x[29],y[29]) for j in range(30,35)):
        return False
    for l,r in [(x,y),(y,x)]:
        pre=dict(zip(l[:29],r[:29]))
        post=dict(zip(l[30:],r[30:]))
        if selection.changed(pre,post,l[29]):
            return True
    return False


def audit(rows,tx,at,counts):
    hits=scan(rows)
    plain,inside=choose(rows,hits)
    assert (plain,inside)==verify_filter(rows,hits,tx)
    holeset=selection.lags(rows)
    assert holeset==selection.alternate(rows)
    p,a,q,b=at
    present=at in holeset
    counts.update(packets=1,events=len(holeset),at=int(present),
                  hit=int(any((p,q,b-a)==(u,v,t-s) for u,s,v,t,n,r in hits)))
    left={(p,a+j,q,b+j) for j in range(-29,0)}
    right={(p,a+j,q,b+j) for j in range(1,6)}
    assert all(tx[i][k-1]==tx[j][l-1] for i,k,j,l in left|right)
    if present:
        assert tx[p][a-1]!=tx[q][b-1]
        assert not left|right<=inside
    for name,edges in (("plain",plain),("interior",inside)):
        false=sum(tx[i][k-1]!=tx[j][l-1] for i,k,j,l in edges)
        metrics=dict(diag=any((p,q,b-a)==(u,v,t-s) for u,s,v,t in edges),
                     full=left|right<=edges,center=at in edges,both=bool(left&edges and right&edges),
                     left=len(left&edges),right=len(right&edges),nonempty=bool(edges),
                     error=false>0,wrong=false)
        counts.update({name+"_"+k:int(v) for k,v in metrics.items()})
    return present


def run(lang,law):
    start=perf_counter()
    totals={k:Counter() for k in ("positive","continuous","original")}
    rng=stream("positive",lang,law)
    size=len(W.TEXT[lang][1])
    attempts=fast=kept=packets=0
    examples=[]
    for i in range(1000000//32):
        (tx,clean,raw),_,plants,draws,retries=sample(lang,law,i,"positive")
        p,a,q,b,old=draws[0]
        j=rng.randrange(29,34)
        tx[q]=clean[q][:]
        c,d=a+j-1,b+j-1
        x=tx[p][c]
        y=tx[q][d]=(x+1+rng.randrange(size-1))%size
        assert x!=y
        pair=(tx[p][c-29:c+6],tx[q][d-29:d+6])
        assert pair[0][:29]==pair[1][:29] and pair[0][30:]==pair[1][30:]
        site=(p,c+1,q,d+1) if p<q else (q,d+1,p,c+1)
        packets+=1
        for z in range(32):
            orig,key,slots=conditional(rng,law,size,x,y)
            attempts+=1
            ok=quick(key,slots,pair[0][30:])
            if not ok:
                if attempts<=1000:
                    assert not local(key,law,pair)
                continue
            fast+=1
            if not local(key,law,pair):
                continue
            kept+=1
            for name,texts,k in (("positive",tx,key),("continuous",clean,key),("original",tx,orig)):
                rows=encode(law,k,texts,True)
                present=audit(rows,texts,site,totals[name])
                if name=="positive":
                    assert present
                    if len(examples)<3:
                        examples.append(dict(i=i,key_index=z,site=site,
                                             left=rows[p][c-29:c+6].hex(),right=rows[q][d-29:d+6].hex()))
                elif name=="continuous":
                    assert not present
            if kept%100==0:
                print(lang,law,attempts,kept,round(perf_counter()-start,2),flush=True)
            if kept==400:
                break
        if kept==400:
            break
    r=dict(groups=totals,kept=kept,fast=fast,texts=packets,attempts=attempts,quota=kept==400,
           examples=examples,seconds=round(perf_counter()-start,3))
    save("positive-"+lang+"-"+law+".json",r)
    print(lang,law,totals["positive"],flush=True)


if __name__=="__main__":
    for lang,law in CELLS:
        if not sys.argv[1:] or lang in sys.argv[1:]:
            run(lang,law)
