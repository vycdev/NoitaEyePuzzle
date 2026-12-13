"""Reconstruct runo counts from row receipts and percentile endpoints by multiplicity."""
from collections import Counter
import json
import time
from replay578 import choose_for, OUT


def read(name):
    return json.loads((OUT/(name+".json")).read_text())


def groups(lang,kind,doc):
    cells = [[] for _ in range(25)]
    if kind=="primary":
        cuts = doc[lang]["cutoffs"]
        for r,starts,n,*scores in read(lang)["test"]:
            v = [int(x>=cut) for pair in scores for x,cut in zip(pair,cuts)]
            cells[r-26].append(v+[v[0]-v[1],v[2]-v[3],v[4]-v[5]])
    elif kind=="center":
        for r,*vals,perbody in read(lang+"_center")["test"]:
            cells[r-26].append([int(x>=doc[lang]["cutoff"]) for x in vals])
    elif kind=="train":
        for r,x,*scores in read(lang+"_train")["traintest"]:
            cells[r-26].append([int(v>=cut) for col,cut in zip(zip(*scores),doc[lang]["cutoffs"])
                                for v in col])
    elif kind=="mask":
        a,b = doc[lang]["thresholds"]
        for i,(scores,ranks,moves,digest) in enumerate(read(lang+"_mask")):
            cells[i//32].append([int(x>=y) for x,y in zip(scores,[a]*3+[b]*3)]
                                +[int(x<=10) for x in ranks])
    else:
        for r,starts,ranks,*_ in read(lang+"_"+kind):
            cells[r-26].append([int(x<=10) for x in ranks])
    assert min(map(len,cells))>0
    return [[len(v),*map(sum,zip(*v))] for v in cells]


def main():
    start = time.monotonic()
    report = {}
    for kind,suffix in (("primary",""),("center","-B"),("rank","-D"),
                        ("scale","-E"),("train","-G"),("mask","-J")):
        doc = read(kind)
        inputs = {l:groups(l,kind,doc) for l in ("EN","FI")}
        values = {l:[[] for _ in doc["ci"][l]] for l in inputs}
        for rep in range(10000):
            g = choose_for("boot"+suffix,rep)
            f = Counter(g(25) for _ in range(25))
            for lang,cells in inputs.items():
                total = [0]*len(cells[0])
                for i,n in f.items():
                    total = [x+n*y for x,y in zip(total,cells[i])]
                assert len(values[lang])==len(total)-1
                for a,b in zip(values[lang],total[1:]):
                    a.append(b/total[0])
        delta = 0
        for lang,tables in values.items():
            for expected,draws in zip(doc["ci"][lang],tables):
                draws.sort()
                # 9999/40 = 249.975, and 9999*39/40 = 9749.025
                a = (draws[249]+39*draws[250])/40
                b = (39*draws[9749]+draws[9750])/40
                delta = max(delta,abs(expected[0]-a),abs(expected[1]-b))
        assert delta<1e-12
        report[kind] = dict(intervals=sum(map(len,values.values())),max_error=delta)
    report["seconds"] = time.monotonic()-start
    print(report)
    (OUT/"audit_intervals.json").write_text(json.dumps(report)+"\n")


if __name__=="__main__":
    main()
