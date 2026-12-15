"""Regenerate the rare range events with card positions and exhaustive gap tests."""
from common import *
import source_replay as SR
import gaps
import verify
import placements as P
import json
from time import perf_counter

TARGET=1,2,10
COLUMNS=("matching","matching_error","matching_inside","matching_wrong_pairs","same_start","same_start_error")


def draws(lang,law,i):
    g=stream("range",lang,law,i)
    raw,ks,retries=SR.letters(g,"N",SR.BOOK[lang])
    abc=len(W.TEXT[lang][1])
    state=g.getstate()
    SR.emit(g,law,abc,[])
    def emit(tx,full=False):
        r=random.Random(0)
        r.setstate(state)
        if full:
            return selection.split(bytes(SR.emit(r,law,abc,tx)))
        flat=bytes(SR.emit(r,law,abc,tx[1:3]))
        return [None,flat[:L[1]],flat[L[1]:]]
    src=1+g.randrange(2)
    dst=3-src
    short=25+g.randrange(3)
    around=28+g.randrange(6)
    for n,labels in [(short,("short",)),(around,("exact","in_range","double")),(44,("long",))]:
        a=50+g.randrange(L[1]-48-n)
        u=a-1+(src-1)*10
        v=a-1+(dst-1)*10
        ref=raw[src][u:u+n]
        places=g.sample(range(10,n-10),2)
        alts=[]
        for k in places:
            x=ref[k]
            alts.append(g.choice(bytes(range(x+1,abc))+bytes(range(x))))
        for tag in labels:
            tx=raw.copy()
            part=bytearray(ref)
            for k,new in list(zip(places,alts))[:{"exact":0,"double":2}.get(tag,1)]:
                part[k]=new
            tx[dst]=raw[dst][:v]+bytes(part)+raw[dst][v+n:]
            yield tag,tx,emit,a,n
    yield "none",raw,emit,0,0


def options(rows,diag,m):
    p,q,d=diag
    for a,j in P.maps(rows,diag,m,10,50):
        if j<0:
            yield a,j
            continue
        x=rows[p][a-1:a-1+m]
        y=rows[q][a+d-1:a+d-1+m]
        left=dict(zip(x[:j],y[:j]))
        right=dict(zip(x[j+1:],y[j+1:]))
        if gaps.exhaustive(left,right,(x[j],y[j]),83)<3:
            yield a,j


def local_blocks(rows):
    x=rows[1]
    y=rows[2][10:10+len(x)]
    hits=[]
    for a,b in verify.intervals(x,y):
        r=b-a-len(set(x[a:b]))
        if b-a>=25 and r>=3 and x[a:b]!=y[a:b]:
            hits.append((1,a+1,2,a+11,b-a,r))
    return {i for p,a,q,b,n in verify.retain([None,b" "+x,b" "+rows[2]],hits,True)
            for i in range(a,a+n-7)}


def could_match(rows):
    starts=local_blocks(rows)
    if not starts:
        return False
    if next(options(rows,TARGET,33),None) is None or next(options(rows,TARGET,34),None) is not None:
        return False
    for m in (28,27):
        opts=list(options(rows,TARGET,m))
        assert opts
        retained={a for p,a,q,b in P.direct_intersect(TARGET,opts,m)}
        cover={a for a in starts if set(range(a,a+8))<=retained}
        starts=cover if m==28 else starts-cover
        if not starts:
            return False
    return True


def full_rank(rows):
    framed=[b" "+r for r in rows]
    hits=list(verify.rediscover(framed))
    runs=verify.retain(framed,hits,True)
    spans=defaultdict(list)
    for p,a,q,b,n in runs:
        spans[p,q,b-a].extend(range(a,a+n-7))
    scores=defaultdict(list)
    for diag,starts in spans.items():
        p,q,d=diag
        for m in range(25,49):
            opts=list(options(rows,diag,m))
            here={a for _,a,_,_ in P.direct_intersect(diag,opts,m)}
            for s in starts:
                if set(range(s,s+8))<=here:
                    scores[p,s,q,s+d].append(m)
    winner=min(scores,key=lambda w:(-len(scores[w]),min(scores[w]),w))
    return winner,scores[winner]


def run(lang,law,deadline):
    start=perf_counter()
    name=lang+"-"+law
    check=json.loads((OUT/("range-"+name+".json")).read_text())["totals"]
    records=[]
    totals={k:Counter() for k in check}
    candidates=0
    for i in range(10000):
        if perf_counter()>=deadline:
            raise TimeoutError
        for tag,tx,emit,a,n in draws(lang,law,i):
            rows=emit(tx)
            if not could_match(rows):
                continue
            candidates+=1
            r=emit(tx,True)
            assert r[1:3]==rows[1:3]
            (p,u,q,v),support=full_rank(r)
            if (p,q,v-u)!=TARGET or support!=list(range(28,34)):
                continue
            wrong=[u+j for j in range(8) if tx[p][u-1+j]!=tx[q][v-1+j]]
            totals[tag].update(matching=1,matching_error=int(bool(wrong)),
                matching_inside=int(a<=u and u+8<=a+n),matching_wrong_pairs=len(wrong),
                same_start=int(u==71),same_start_error=int(u==71 and bool(wrong)))
            records.append([i,tag,a,n,u,wrong])
        if i in (99,2499,4999,7499):
            print(name,i+1,round(perf_counter()-start,1),candidates,len(records),flush=True)
    for tag in check:
        for key in COLUMNS:
            assert totals[tag][key]==check[tag].get(key,0),(tag,key,totals[tag],check[tag])
    seconds=round(perf_counter()-start,3)
    print(name,seconds,candidates,len(records),flush=True)
    save("replay-"+name+".json",dict(candidates=candidates,matching=records,seconds=seconds))


if __name__=="__main__":
    end=perf_counter()+(int(sys.argv[2]) if len(sys.argv)>2 else 900)
    for lang,law in CELLS:
        if len(sys.argv)<2 or lang==sys.argv[1]:
            run(lang,law,end)
