"""Evaluate the surviving arbitrary X replacements with extra restrictions."""
import json
import subprocess
from collections import Counter
from itertools import product
from time import monotonic
from main import ALPHABET, KEYS, OUT, TMP, eyes, books
from distance import PALETTES


def run(jobs):
    cmd="".join(" ".join(map(str,[len(S),len(y),flag,*S,*y]))+"\n" for S,y,flag in jobs)
    raw=subprocess.check_output([str(TMP/"injective")],input=cmd,text=True)
    return [(d,r,(hi<<64)+lo) for d,r,hi,lo in (map(int,line.split()) for line in raw.splitlines())]


def tiny():
    jobs,expected=[],[]
    S=[0,29,(66-11*66)%83]
    # Enumerate every reversible image of this three-symbol state for 2 ticks.
    def extend(p,q,prev,t):
        u,v=[ALPHABET.index(s[t])+1 for s in KEYS[0]]
        raw=[(x+u*p+v*q)%83 for x in S]
        for x,r in zip(S,raw):
            for y in (set(range(83))-set(raw) if r==prev else [r]):
                yield x,y
    valid=set()
    for x,y in extend(66,66,66,0):
        valid.update((y,z) for _,z in extend(66,x,y,1))
    for i,j in product(range(83),repeat=2):
        if i!=66 and j!=i:
            jobs.append((S,[i,j],0))
            expected.append((i,j) in valid)
    assert [r==2 for d,r,b in run(jobs)]==expected
    return len(valid),len(jobs)


def plants():
    count=0
    for _,book in books():
        for S in PALETTES[1:]:
            p=q=prev=66
            wire=[]
            for t,c in enumerate(book[0][:135]):
                a,b=KEYS[0]
                shift=p*(ord(a[t%16])-64)+q*(ord(b[t%14])-64)
                x=ALPHABET.index(c)
                y=(x+shift)%83
                if y==prev:
                    count+=1
                    y=min(set(range(83))-{(x0+shift)%83 for x0 in S})
                wire.append(y)
                p,q,prev=q,x,y
            assert run([(S,wire,0)])[0][1]==len(wire)
    return count


def main():
    start=monotonic()
    report=dict(tiny=tiny(),plant_repairs=plants())
    packet=eyes()[2]
    base=json.loads((OUT/"repair.json").read_text())["rows"]
    for S in PALETTES[1:]:
        data=run([(S,y,1) for y in packet])
        assert len(data)==1792*9
        panels=[data[i:i+1792] for i in range(0,len(data),1792)]
        costs=[]
        rev=0
        fixed=0
        for rows in zip(*panels):
            if all(d<999 for d,r,b in rows):
                costs.append(sum(d for d,r,b in rows))
            rev+=all(r==len(y) for (d,r,b),y in zip(rows,packet))
            common=(1<<83)-2
            for d,r,b in rows:
                common &= b
            fixed+=bin(common).count("1")
        prior=next(r for r in base if r["mode"]==1 and r["X"] and r["size"]==len(S))
        assert [sum(d<999 for d,r,b in group) for group in panels]==[r[1] for r in prior["panels"]]
        summary=dict(minima=[min(d for d,r,b in rows) for rows in panels],
                     joint=len(costs),least=min(costs,default=None),hist=Counter(costs),
                     rev=rev,fixed=fixed,rev_prefix=[max(r for d,r,b in rows) for rows in panels],
                     fixed_count=[sum(bin(b).count("1") for d,r,b in rows) for rows in panels])
        report[len(S)]=summary
        print({k:v for k,v in summary.items() if k!="hist"},flush=True)
    report["seconds"]=monotonic()-start
    print(report["seconds"])
    (OUT/"injective.json").write_text(json.dumps(report)+"\n")


if __name__=="__main__":
    main()
