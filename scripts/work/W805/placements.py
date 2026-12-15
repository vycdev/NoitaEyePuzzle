"""Intersection of direct cells over possible copied intervals with zero or one edit."""
from common import *
from time import perf_counter
import main

NAMES2 = ("plain","plain_common","interior_common")


def diags(edges):
    return {(p,q,b-a) for p,a,q,b in edges}


def options(rows,diag,length=44,pad=10,lo=50):
    # A conflict at i<j requires a cut in [i,j], inclusive. Intersect
    # these intervals, and omit any gap pair already printed on the left.
    p,q,d = diag
    first = max(lo,lo-d)
    stop = min(L[p],L[q]-d)+2-length
    x,y = rows[p],rows[q]
    out = set()
    for a in range(first,stop):
        b = a+d
        u,v = x[a-1:a-1+length],y[b-1:b-1+length]
        left,right = pad,length-1-pad
        blocked = set()
        conflict = False
        for j,(g,h) in enumerate(zip(u,v)):
            for i in range(j):
                if (u[i]==g)!=(v[i]==h):
                    conflict = True
                    left,right = max(left,i),min(right,j)
                elif u[i]==g:
                    blocked.add(j)
            if left>right:
                break
        if not conflict:
            out.add((a,-1))
        out.update((a,j) for j in range(left,right+1) if j not in blocked)
    return out


def maps(rows,diag,length=44,pad=10,lo=50):
    p,q,d = diag
    out = set()
    for a in range(lo-1,min(L[p],L[q]-d)-length+1):
        if a+d<lo-1:
            continue
        x,y = rows[p][a:a+length],rows[q][a+d:a+d+length]
        pairs = list(zip(x,y))
        # Direct dictionary: longest compatible prefix and suffix.
        def limit(ordered):
            f,g = {},{}
            for i,(l,r) in enumerate(ordered):
                if f.setdefault(l,r)!=r or g.setdefault(r,l)!=l:
                    return i
            return length
        front = limit(pairs)
        if front==length:
            out.add((a+1,-1))
        back = limit(reversed(pairs))
        for j in range(pad,length-pad):
            if j<=front and j+1>=length-back and pairs[j] not in pairs[:j]:
                out.add((a+1,j))
    return out


def shared(diag,opts,n=44):
    if not opts:
        return set()
    p,q,d = diag
    first = max(a for a,j in opts)
    last = min(a+n for a,j in opts)
    gaps = {a+j for a,j in opts if j>=0}
    return {(p,z,q,z+d) for z in range(first,last) if z not in gaps}


def direct_intersect(diag,opts,n=44):
    if not opts:
        return set()
    p,q,d = diag
    common = set.intersection(*({z for z in range(a,a+n) if z!=a+j} for a,j in opts))
    return {(p,z,q,z+d) for z in common}


def decide(rows,hits,plants,arm,bag,check=True):
    masks = {}
    if arm in ARMS[:2]:
        masks = {(p,q,b-a):(a,j if arm=="interrupted" else -1) for p,a,q,b,n,j in plants}
    hd = diags([w[:4] for w in hits])
    loc = set()
    info = []
    for diag in sorted(hd|masks.keys()):
        opts = maps(rows,diag)
        fixed = shared(diag,opts)
        if check:
            assert opts==options(rows,diag)
            assert fixed==direct_intersect(diag,opts)
        if diag in masks:
            assert masks[diag] in opts
            bag.update(dict(planted=1,discovered=int(diag in hd),
                             unique=int(len(opts)==1),common=len(fixed),options=len(opts),
                             starts=len(set(s for s,j in opts)),
                             possible_by_itself=int(bool(long_edges(fixed)))))
        elif opts:
            bag["other_with_placement"]+=1
        if diag in hd:
            loc.update(fixed)
            if arm=="eye":
                info.append(dict(diag=diag,placements=len(opts),common=list(I.runs(fixed))))
    base,inside = choose(rows,hits)
    return dict(plain=base,plain_common=long_edges(base&loc),interior_common=long_edges(inside&loc)),info


def checks(allcells,n=1000):
    out = {}
    for k in allcells["interrupted"]:
        if k not in NAMES2:
            continue
        g,h,m = [allcells[a][k] for a in ARMS]
        out[k]=dict(use=5*g["useful"]>=n,
                    interrupted=g["nonempty"]>0 and 20*g["error"]<=g["nonempty"],
                    uninterrupted=h["nonempty"]>0 and 20*h["error"]<=h["nonempty"],
                    halved=2*g["error"]<=allcells["interrupted"]["plain"]["error"],
                    none=100*m["nonempty"]<=n)
    return out


def case(lang,law):
    start = perf_counter()
    totals = {a:{k:Counter() for k in (*NAMES2,"diag","holes")} for a in ARMS}
    for i in range(1000):
        texts,key,plants,draws,retries = sample(lang,law,i,"placements")
        for arm,tx in zip(ARMS,texts):
            bag = totals[arm]
            rows = encode(law,key,tx,i<25)
            hits = scan(rows)
            choices,_ = decide(rows,hits,plants,arm,bag["diag"])
            h,_ = holes(rows,hits,choices,tx)
            bag["holes"].update(h)
            for k,edges in choices.items():
                values = score(edges,tx,masks(plants,arm))
                if k!="plain":
                    assert not values["edits"] and not values["side"]
                assert check_score(edges,tx,plants,arm)==tuple(values[j] for j in ("pairs","wrong","useful_copies"))
                bag[k].update(values)
    return dict(arms=totals,checks=checks(totals),seconds=round(perf_counter()-start,3))


def run():
    start = perf_counter()
    results = {}
    for lang,law in CELLS:
        g = results[lang+"-"+law]=case(lang,law)
        print(lang,law,g["seconds"],g["checks"],flush=True)
        for arm in ARMS:
            print(arm, [[g["arms"][arm][k][v] for v in ("useful","nonempty","error","wrong","pairs")]
                       for k in NAMES2],flush=True)
    stats = {k:Counter() for k in NAMES2}
    for i in range(99):
        r = X.sample("N3",stream("placements","N3",i))[0]
        groups,_ = decide(r,scan(r),[],"N3",Counter())
        for name,es in groups.items():
            stats[name].update(packets=1,nonempty=int(bool(es)),pairs=len(es))
    rows = [r[1:] for r in I.E]
    choices,info = decide(rows,scan(rows),[],"eye",Counter())
    eye = {k:main.table(v) for k,v in choices.items()}
    for j in range(16):
        rng = stream("placements","invariance",j)
        order = rng.sample(W.D,83) if j<8 else rng.sample(W.D[:74],74)+W.D[74:]
        perm = dict(zip(W.D,order))
        alt = [[perm[g] for g in r] for r in rows]
        assert decide(alt,scan(alt),[],"eye",Counter())==(choices,info)
    print(stats,info,flush=True)
    save("placements.json",dict(cases=results,n3=stats,eye=eye,options=info,seconds=round(perf_counter()-start,3)))


if __name__=="__main__":
    run()
