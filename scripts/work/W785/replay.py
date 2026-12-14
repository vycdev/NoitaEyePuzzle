"""Rescore stored packets without the diagonal search or bisection-based test."""
import itertools as it
import json
from collections import Counter
import time
from ctypes import CDLL, POINTER, c_int, c_char_p
from inputs import CELLS,E,L,OUT,TMP,digest,save
from experiment import direct

seeds = CDLL(str(TMP/"seed.dylib")).seeds
seeds.argtypes = [c_char_p, POINTER(c_int), POINTER(c_int), c_int]
seeds.restype = c_int
CAP = sum((x-24)*(y-24) for x,y in it.combinations(L,2))
buf = (c_int*(6*CAP))()
size = (c_int*9)(*L)


def check_one(body,record):
    n = seeds(body,size,buf,CAP)
    hits = [buf[i:i+6] for i in range(0,n*6,6)]
    assert sorted(hits) == sorted(record[1])
    counts = direct(hits)
    assert list(counts)==record[0]
    return counts


def check_cell(cell,meta):
    for name,(n,sha) in meta["files"].items():
        assert (TMP/name).stat().st_size==n and digest(TMP/name)==sha
    g = json.loads((TMP/(cell+".json")).read_text())
    width = sum(L)*(1 if cell=="N3" else 2)
    result = {}
    with (TMP/(cell+".bin")).open("rb") as f:
        for part in ("ref","check"):
            values = Counter()
            found = 0
            for row in g[part]:
                data = f.read(width)
                assert len(data)==width
                values[check_one(data[:sum(L)],row)]+=1
                found+=len(row[1])
            result[part] = dict(values=values,hits=found)
        assert not f.read(1)
    return result


def independent(ref):
    cols=[Counter() for _ in range(3)]
    for x,n in ref.items():
        for col,val in zip(cols,x):
            col[val]+=n
    size = sum(ref.values())
    def evaluate(x):
        tails = [[sum(n for v,n in c.items() if v<=s),sum(n for v,n in c.items() if v>=s)]
                 for c,s in zip(cols,x)]
        numerator = 6*(1+min(map(min,tails)))
        return tails, 100*numerator<=size+1, min(1,numerator/(size+1))
    return evaluate


def confirm(data):
    controls = json.loads((OUT/"controls.json").read_text())
    decision = json.loads((OUT/"decision.json").read_text())
    eye = decision["eye"]
    obs = check_one(b"".join(bytes(r[1:]) for r in E),[eye["counts"],eye["hits"]])
    for cell,g in data.items():
        test = independent(g["ref"]["values"])
        tails,reject,p = test(obs)
        main = decision["tests"][cell]
        assert tails==main["tails"] and reject==main["reject"] and abs(p-main["adjusted"])<1e-14
        for other,h in data.items():
            n = sum(n for x,n in h["check"]["values"].items() if test(x)[1])
            assert n == controls[cell]["reject_checks"][other]
            if other==cell:
                assert controls[cell]["valid"]==(n<=6)
    return {cell:{k:dict(n=sum(v["values"].values()),hits=v["hits"],triples=len(v["values"]))
                  for k,v in g.items()} for cell,g in data.items()}


if __name__=="__main__":
    start = time.perf_counter()
    meta = json.loads((OUT/"manifest.json").read_text())
    data = {c:check_cell(c,meta["cells"][c]) for c in CELLS}
    result = confirm(data)
    dt = time.perf_counter()-start
    save("replay.json",dict(cells=result,seconds=dt,comparison_count=len(data)**2,eyes=True))
    print("All checks agree",dt)
