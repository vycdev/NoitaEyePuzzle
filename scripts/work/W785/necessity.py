"""Restoration test on new U texts, then a certified cost threshold on survivors."""
from collections import Counter, defaultdict
from ctypes import CDLL, POINTER, c_char_p, c_int, c_ubyte, c_uint64
from functools import lru_cache
from itertools import combinations
from operator import itemgetter
from time import perf_counter

from triangles import MASKS, precheck
from experiment import prepared, replay, scan, metrics
from extend import BLOCK,LATE,PARTS,implied
from inputs import E, TMP, V, W, SOURCES, conflicts, rng_for, runs, save
from surgery import components, verify_minimum
from replay import check_one

fast=CDLL(str(TMP/"necessity.dylib")).experiment
fast.argtypes=[c_char_p,c_int,c_int,c_int,c_uint64,c_int,POINTER(c_int),POINTER(c_ubyte)]
fast.restype=c_int
BASE=list(runs(implied(BLOCK)))


def restoration(tag):
    edges=LATE-set(MASKS[tag])
    unchanged=set(runs(implied(components(edges))))
    tests=[]
    for e in MASKS[tag]:
        new=set(runs(implied(components(edges|{e}))))-unchanged
        if new not in tests:
            tests.append(new)
    assert len(tests)==3
    return tests


def restored(rows,tests):
    return sum((1<<j) for j,group in enumerate(tests) if any(conflicts(rows,r) for r in group))


def visible(rows,tests):
    result=[]
    for group,z in zip(tests,(67,71,max(n for p,a,q,b,n in tests[0])+65)):
        # tests[0] includes E4/W4 c65..100 or c65..101
        changed=False
        for p,a,q,b,n in group:
            k=z+(3 if p==7 else 0)
            changed|=any(u[0]<k<v[0] for u,v in conflicts(rows,(p,a,q,b,n)))
        result.append(changed)
    return result


def needs_for(rows):
    needs=[]
    for r in BASE:
        p,a,q,b,n=r
        for (c,d,_,_),(u,v,_,_) in conflicts(rows,r):
            needs.append(tuple((p,t,q,t+d-c) for t in range(c,u+1)))
    return tuple(needs)


def local_options():
    # Every relevant choice removes up to three links within one component.
    options=[]
    for part in PARTS:
        edges={e for e in LATE if e[:2] in part}
        original=implied(components(edges))
        for cost in (1,2,3):
            for removed in combinations(edges,cost):
                lose=original-implied(components(edges-set(removed)))
                if lose:
                    options.append((cost,lose))
    return options


OPTIONS=local_options()


def can_save_one(needs):
    # A union of masks of total cost <=3 suffices. Conversely a deletion
    # splits by original connected component and each part is in OPTIONS.
    reach=defaultdict(int)
    for j,span in enumerate(needs):
        for e in span:
            reach[e]|=1<<j
    target=(1<<len(needs))-1
    choices={0:0}
    for cost,lost in OPTIONS:
        mask=0
        for e in lost:
            mask|=reach.get(e,0)
        if mask and choices.get(mask,4)>cost:
            choices[mask]=cost
    dp={0:0}
    for change,c in choices.items():
        for prior,old in list(dp.items()):
            if old+c<=3:
                state=prior|change
                dp[state]=min(dp.get(state,4),old+c)
                if state==target:
                    return True
    return target in dp


@lru_cache(maxsize=2048)
def requires_four(needs):
    possible=can_save_one(needs)
    # Independent separation search on explicit vertex bipartitions.
    used={BLOCK[e[:2]] for span in needs for e in span}
    active={e for e in LATE if BLOCK[e[:2]] in used}
    answers,_=verify_minimum(needs,active,3)
    assert bool(answers)==possible
    return not possible


def text(tag,lang,rng):
    W.ATLAS=SOURCES[tag]
    for trial in range(500):
        rows,ks,_=W.plaintext(rng,lang,"P")
        eq,ne=prepared(tag,ks)
        assert all(rows[p][i]==rows[q][j] for p,i,q,j in eq)
        assert all(rows[p][i]!=rows[q][j] for p,i,q,j in ne)
        if all(rows[p][i-1]!=rows[q][j-1] for p,i,q,j in MASKS[tag]):
            return rows
    raise RuntimeError("exhausted")


def verify(buf,A,act,tx,tests,control):
    s=buf[:83]
    assert sorted(s)==list(range(83)) and min(s[:A])>=A
    moves=[]
    for i,j in zip(buf[83:83+A],buf[113:113+A]):
        assert i!=j or act==50
        u=s[:]
        u[i],u[j]=s[j],s[i]
        moves.append(u)
    key={"Ulist":moves,"slots":list(range(A)),"U":[itemgetter(*u) for u in moves]}
    rows=[V.encode("NC"+str(act),key,t,W.D[:],W.D,None)[0] for t in tx]
    if control:
        replay(tx,key,rows)
    raw=[[-1]+r for r in rows]
    assert restored(raw,tests)==buf[-1]%8
    if buf[-1]%8!=7:
        return False,False
    assert not any(V.has_double(row) for row in rows)
    force=requires_four(needs_for(raw))
    hit=False
    if force:
        hits=scan(rows)
        obs=metrics(hits)
        assert check_one(b"".join(map(bytes,rows)),[list(obs),list(map(list,hits))])==obs
        hit=all(x>=b for x,b in zip(obs,(12,3,4)))
    assert int(force)+2*int(hit)==buf[-1]//8
    return force,hit


def group(tag,lang):
    tests=restoration(tag)
    assert restored(E,tests)==7 and requires_four(needs_for(E))
    A=len(W.TEXT[lang][1])
    rng=rng_for("restoration",tag,lang)
    streams={a:rng_for("restoration",tag,lang,a) for a in (50,100)}
    out={a:Counter() for a in streams}
    per={a:Counter() for a in streams}
    buf=(c_ubyte*(256*144))()
    start=perf_counter()
    for i in range(4096):
        tx=text(tag,lang,rng)
        data=b"".join(bytes(t) for t in tx)
        assert len(data)==1027
        for act,rs in streams.items():
            hist=(c_int*20)()
            n=fast(data,A,act,int(tag[1]),rs.getrandbits(64),i<50,hist,buf)
            assert sum(hist[:8])==256
            out[act].update({str(k):v for k,v in enumerate(hist[:8])})
            assert sum(hist[10:18])==256
            out[act].update({"v"+str(k):v for k,v in enumerate(hist[10:18])})
            out[act].update(dict(visible_need4=hist[18],visible_redetect=hist[19],
                                 texts_visible=int(hist[17]>0)))
            total,redetect=hist[8:10]
            for j in range(n):
                vals=buf[144*j:144*(j+1)]
                verify(vals,A,act,tx,tests,i<50 and j==0)
            per[act][total]+=1
            out[act].update(dict(need4=total,texts_need4=int(total>0),texts_all=int(hist[7]>0),
                                 redetect=redetect))
    answer={str(a):dict(counts=dict(out[a]),per_text=dict(per[a])) for a in streams}
    print(tag,lang,dict(out),perf_counter()-start,flush=True)
    return answer


if __name__=="__main__":
    start=perf_counter()
    precheck()
    for tag in ("U0","U1"):
        assert all(visible(E,restoration(tag)))
    results={tag+"-"+lang:group(tag,lang) for tag in ("U0","U1") for lang in ("EN","FI")}
    elapsed=perf_counter()-start
    save("necessity.json",dict(cells=results,seconds=elapsed,texts=4096,keys=256))
    print("seconds",elapsed)
