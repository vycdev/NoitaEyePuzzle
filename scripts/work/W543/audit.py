"""Recount decisions, bootstrap and the decisive extremal inequality from receipts."""
from pathlib import Path
import json
from collections import Counter
import math
from statistics import quantiles
import time
from recount543 import stream

DIR = Path("results/work/W543")


def read(name):
    return json.loads((DIR/(name+".json")).read_text())


def main():
    start = time.monotonic()
    report,records,ext = map(read,("screen","packets","extrema"))
    paired = {}
    for j in records:
        cut = quantiles([v[j]["intact"] for v in records[j]["cal"]],n=10,method="inclusive")[0]
        assert abs(cut-report["threshold"][j])<1e-12
        assert sum(v[j]["intact"]>=cut for v in records[j]["cal"])==230
        rows = ext[j+"-rival"]["rows"]
        upper = max(sum(row["by_length"]) for row in rows.values())/(1000*ext["scale"])
        assert upper+1e-10<cut
        assert all(abs(row["total"]-sum(row["by_length"]))==0 for row in rows.values())
        for src in records:
            name = src+"-by-"+j
            cells = {}
            for r in range(26,51):
                group = [v[j] for v in records[src]["test"] if v["r"]==r]
                assert group
                cells[r] = [len(group)]+[sum(v[a]>=cut for v in group)
                                         for a in ("intact","letters","words")]
            paired[name] = cells
            if j!=src:
                assert all(not sum(row[1:]) for row in cells.values())
                for a in ("letters","words"):
                    assert report["contrasts"][j+"-"+a]==dict(
                        adjusted=1,p=1,both=0,intact_only=0,shuffle_only=0,neither=512)
    data = {k:[[] for _ in range(5)] for k in paired}
    for b in range(10000):
        choice = stream("boot",b)
        m = Counter(26+choice(25) for _ in range(25))
        for name,groups in paired.items():
            n,i,l,w = [sum(k*groups[r][a] for r,k in m.items()) for a in range(4)]
            for values,x in zip(data[name],[i,l,w,i-l,i-w]):
                values.append(x/n)
    diff = 0
    for name,samples in data.items():
        for key,vals in zip(("intact","letters","words","I-L","I-W"),samples):
            q = quantiles(vals,n=40,method="inclusive")
            a,b = report["bootstrap"][name][key]
            diff = max(diff,abs(a-q[0]),abs(b-q[-1]))
    assert diff<1e-12
    res = dict(max_interval_error=diff,seconds=time.monotonic()-start)
    print(res)
    (DIR/"audit.json").write_text(json.dumps(res)+"\n")


if __name__=="__main__":
    main()
