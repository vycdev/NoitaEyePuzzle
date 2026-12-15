"""Quick standalone check of the primary Eye runs and packet decision. No build needed."""
import csv
import json
from collections import Counter
from itertools import combinations,groupby
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
RESULTS=ROOT/"results/work/W805"
NAMES="E1 W1 E2 W2 E3 W3 E4 W4 E5".split()
LABELS=[("east" if p[0]=="E" else "west")+p[1] for p in NAMES]


def get(file):
    return json.loads((RESULTS/(file+".json")).read_text())


def read():
    msgs=json.loads((ROOT/"data/derived/messages.json").read_text())["messages"]
    rows=[[] for _ in NAMES]
    with (ROOT/"data/derived/trigrams.csv").open() as f:
        for record in csv.DictReader(f):
            row=rows[LABELS.index(record["message"])]
            assert int(record["index"])==len(row)
            a,b,c=map(int,record["digits_base5"])
            row.append(25*a+5*b+c)
    assert rows==[msgs[k]["values"] for k in LABELS]
    assert sum(map(len,rows))==1036
    return rows


def intervals(x,y):
    # A conflict at i,j forbids starting at or before i if the end passes j.
    # Enumerate conflicts directly, then the earliest permitted start per end.
    lo=0
    for j in range(len(x)):
        change=max((i+1 for i in range(lo,j) if (x[i]==x[j])!=(y[i]==y[j])),default=lo)
        if change!=lo:
            yield lo,j
            lo=change
    yield lo,len(x)


def rediscover(rows):
    for p,q in combinations(range(9),2):
        for d in range(26-len(rows[p]),len(rows[q])-25):
            if d==0:
                continue
            a=max(1,1-d)
            n=min(len(rows[p]),len(rows[q])-d)-a
            x,y=rows[p][a:a+n],rows[q][a+d:a+d+n]
            for i,j in intervals(x,y):
                r=j-i-len(set(x[i:j]))
                if j-i>=25 and r>=3 and x[i:j]!=y[i:j]:
                    yield [p,a+i,q,a+i+d,j-i,r]


def retain(rows,hits,inside):
    count=Counter()
    approved=set()
    for p,a,q,b,n,r in hits:
        pairs=list(zip(rows[p][a:a+n],rows[q][b:b+n]))
        assert len(set(pairs))==n-r
        for i in range(n):
            key=p,q,b-a,a+i
            count[key]+=1
            if 4<=i<n-4 and (not inside or len(set(pairs[:i])&set(pairs[i+1:]))>=2):
                approved.add(key)
    out=set()
    valid=sorted(e for e in approved if not inside or count[e]==1)
    for (p,q,d,_),g in groupby(enumerate(valid),key=lambda r:(*r[1][:3],r[1][3]-r[0])):
        run=[e[3] for _,e in g]
        if len(run)>=8:
            out.add((p,run[0],q,run[0]+d,len(run)))
    return out


def check():
    rows=read()
    data=get("decision")
    hits=list(rediscover(rows))
    assert hits==data["eye"]["hits"]
    doc=json.loads((ROOT/"results/schedprice_2027_20261128/TIES.json").read_text())
    repaired={(p,a+1,q,b+1) for (p,a),(q,b) in doc["trim_edges"]}
    for kind in ("plain","interior"):
        runs=retain(rows,hits,kind=="interior")
        group=data["eye"][kind]
        expected={(NAMES.index(p),a,NAMES.index(q),b,r["length"]) for r in group["runs"]
                  for p,a,q,b in [r["first"]]}
        assert runs==expected
        cells={(p,a+j,q,b+j) for p,a,q,b,n in runs for j in range(n)}
        assert len(cells)==group["pairs"] and len(cells&repaired)==group["shared"]
        print(kind,len(runs),"runs,",len(cells),"pairs,",len(cells&repaired),"in repair")
    passed=True
    for name in ("EN-NC50","EN-NC100","FI-NC50","FI-NC100"):
        report=get(name)
        arms=report["arms"]
        assert arms["interrupted"]["interior"]["packets"]==1000
        base=arms["interrupted"]["plain"]
        x,y,z=(arms[k]["interior"] for k in ("interrupted","uninterrupted","none"))
        criteria={"use":x["useful"]>=200,"halved":2*x["error"]<=base["error"],
                  "none":z["nonempty"]<=10}
        for key,row in (("interrupted",x),("uninterrupted",y)):
            assert row["error"]+row["clean"]==row["nonempty"]
            criteria[key]=bool(row["nonempty"] and row["error"]/row["nonempty"]<=.05)
        for arm,table in arms.items():
            for field in ("error","nonempty","useful","pairs","wrong","correct_in","useful_copies"):
                assert table["plain"][field]-table["interior"][field]==table["loss"][field]
            assert table["summary"]["physical"]==25
        assert report["tests"]==criteria
        passed &= all(criteria.values())
        print(name,x["error"],"wrong in",x["nonempty"],"nonempty interrupted packets")
    result="NOTHING" if not runs else "TOOL" if passed else "UNCLEAR"
    assert result==data["verdict"] and passed==data["passed"]
    print(result)


if __name__=="__main__":
    check()
