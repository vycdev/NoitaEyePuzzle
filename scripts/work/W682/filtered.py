"""E. Event-specific lists of 82 possibilities. Same interval bound, new sampling."""
from itertools import product
import subprocess
import sys
from time import perf_counter

from cycle import build, order, scan, controls, pack
from screen import scalar, save, I, EN, FI, M, initial, primary

MODES=("omit","last","plus","minus")


def charts(reference):
    ds=[scalar.deck(j) if reference else list(initial(j)[0]) for j in (9,82)]
    return dict(zip(("I","D9","D","inv9","invD"),[I]+ds+[
        [d.index(i) for i in I] for d in ds]))


def list82(d,prev,mode):
    a=d.index(prev)
    if mode=="omit":
        return d[:a]+d[a+1:]
    if mode=="last":
        v=d[:]
        v[a]=v[-1]
        return v[:-1]
    circular=d[a+1:]+d[:a]
    return circular if mode=="plus" else circular[::-1]


def forced(a,b,mode):
    assert a!=b
    if mode=="omit":
        return b-int(b>a)
    if mode=="last":
        return a if b==82 else b
    if mode=="plus":
        return (b-a)%83-1
    return (a-b)%83-1


def setup(reference):
    row=(scalar.rows() if reference else primary())[4]
    for name,d in charts(reference).items():
        for mode in MODES:
            target=[]
            for prev,label in zip(row[15:],row[16:]):
                if reference:
                    target.append(list82(d,prev,mode).index(label))
                else:
                    target.append(forced(d.index(prev),d.index(label),mode))
            for sign in (1,-1):
                yield (name,mode,sign), tuple(target[::sign])


def verify(exe):
    counts, jobs=controls()
    extra=[]
    pairs=0
    repeats=0
    for name,d in charts(True).items():
        assert d==charts(False)[name]
        for mode in MODES:
            for a,x in enumerate(d):
                legal=list82(d,x,mode)
                assert sorted(legal)==[i for i in I if i!=x]
                for b,y in enumerate(d):
                    if x!=y:
                        assert legal[forced(a,b,mode)]==y
                        pairs+=1
            for sample,law,text in product("FR",("eligible","distinct"),(EN,FI)):
                start=9 if "9" in name else 82
                seq=[" ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ".index(c) for c in text]
                raw=[]
                s=scalar.state(start)
                prev=5
                v=[]
                decoded=[]
                for x in seq:
                    seen=set()
                    while True:
                        s=s*16807%M
                        u=(82*s if sample=="F" else 81*s+M//2)//M
                        v.append(u)
                        if law=="distinct" and u in seen:
                            continue
                        seen.add(u)
                        if not x:
                            label=list82(d,prev,mode)[u]
                            raw.append(forced(d.index(prev),d.index(label),mode))
                            decoded.append(label)
                            prev=label
                            break
                        x-=1
                repeats+=sum(i==j for i,j in zip(raw,raw[1:]))
                # The previous raw index is eligible on a new event.
                i=0
                prev=5
                for x,c in zip(seq,decoded):
                    fresh=[]
                    while len(fresh)<=x:
                        i+=1
                        s=scalar.state(start+i)
                        y=round(81*s/M) if sample=="R" else int(82*s/M)
                        if law=="eligible" or y not in fresh:
                            fresh.append(y)
                    assert list82(d,prev,mode)[fresh[-1]]==c
                    prev=c
                assert len(v)==i
                extra.append(f"41 {i} {pack(v)} {pack(raw)} {len(raw)}")
    assert repeats
    n,body=jobs.split("\n",1)
    jobs=str(int(n)+len(extra))+"\n"+body+"\n".join(extra)+"\n"
    subprocess.run([exe],input=jobs,text=True,check=True)
    return dict(standard=counts,pairs=pairs,plants=len(extra),equal_raw=repeats)


def main():
    name=sys.argv[1]
    assert name in ("orbit","reverse")
    t=perf_counter()
    exe=build(name,filtered=True)
    order()
    tests=verify(exe)
    print("verified",tests,flush=True)
    assert list(setup(False))==list(setup(True))
    alt=name=="reverse"
    keys,words=zip(*setup(alt))
    for j,sampler in enumerate("FR"):
        actual=[w[::-1] if alt else w for w in words]
        result=scan(exe,keys,actual,j,82)
        result.update(controls=tests,unique=len(set(words)))
        save(name+"82"+sampler+".json", result)
        print(name,sampler,result["gap"],result["seconds"],
              max(c["depth"] for c in result["cases"]),flush=True)
    print("total",perf_counter()-t)


if __name__=="__main__":
    main()
