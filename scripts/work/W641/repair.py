"""Paired-title predecessor avoidance, no traceback."""
from itertools import product
from time import monotonic
import json
import subprocess
from main import TMP, OUT, eyes, KEYS, ALPHABET, books
from distance import PALETTES


def run(jobs):
    data=subprocess.check_output([str(TMP/"repair")],text=True,input="\n".join(jobs)+"\n")
    return [list(map(int,r.split())) for r in data.splitlines() if r!="reset"]


def submit(mode,X,y,S,kind=1):
    return " ".join(map(str,[mode,int(X),len(y),len(S),kind,*y,*S]))


def image(x,mode,X):
    u,v=KEYS[0]
    p=q=prev=66
    base=83 if mode<2 else 82
    support={()}
    for t,c in enumerate(x):
        new=set()
        for row in support:
            prev=row[-1] if row else 66
            if X:
                p,q=([66,66]+list(x[:t]))[-2:]
            else:
                h=[66,66]
                for last,val in zip((66,)+row,row):
                    pool=[i for i in range(83) if i!=last]
                    if mode>=4:
                        pool=pool[last:]+pool[:last]
                    h.append(pool.index(val) if mode in (3,5) else val%base)
                p,q=h[-2:]
            z=(c+(ord(u[t%16])-64)*p+(ord(v[t%14])-64)*q)%base
            if mode<2:
                choices=[z] if z!=prev else ([(prev+1)%83] if mode==0 else
                            [i for i in range(83) if i!=prev])
            else:
                pool=[i for i in range(83) if i!=prev]
                if mode>=4:
                    pool=pool[prev:]+pool[:prev]
                choices=[pool[z]]
            new.update(row+(y,) for y in choices)
        support=new
    return support


def tests():
    jobs,expected=[],[]
    # Include exactly the symbol forcing repair at t=0.
    hit=(66-66*(3+8))%83
    for mode,X in product(range(6),[0,1]):
        S=[0,hit,29]
        outputs=set().union(*(image(x,mode,X) for x in product(S,repeat=2)))
        assert mode>=2 or (67 in {row[0] for row in outputs})
        for row in sorted(outputs|{(40,3),(15,19),(2,5)}):
            jobs.append(submit(mode,X,row,S,2))
            expected.append(int(row in outputs))
    tinies=len(jobs)
    for _,book in books():
        for mode,X in product(range(6),[0,1]):
            x=[ALPHABET.index(c) for c in book[0][:135]]
            # The +1 plant also lies inside the arbitrary-collision law.
            y=next(iter(image(x,0 if mode==1 else mode,X)))
            jobs.append(submit(mode,X,y,list(range(30)),2))
            expected.append(1)
    result=run(jobs)
    assert [r[1] for r in result]==expected and not any(r[-1] for r in result)
    return tinies,len(result)-tinies


def main():
    start=monotonic()
    report=dict(tests=tests(),rows=[])
    packet=eyes()[2]
    for mode,X in product(range(6),[0,1]):
        if X and mode in (3,5):
            continue
        for S in PALETTES:
            allowed=[v for v in S if mode<2 or v<82]
            result=run([submit(mode,X,[],[],0)]+[submit(mode,X,y,allowed) for y in packet])
            report["rows"].append(dict(mode=mode,X=X,size=len(allowed),panels=result))
            print(mode,X,len(allowed),[r[0] for r in result],sum(r[1] for r in result),
                  result[-1][-2:],flush=True)
    report["seconds"]=monotonic()-start
    print(report["seconds"])
    (OUT/"repair.json").write_text(json.dumps(report)+"\n")


if __name__=="__main__":
    main()
