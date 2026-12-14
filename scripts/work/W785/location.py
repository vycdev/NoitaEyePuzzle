"""Follow-up 17. Score the hits actually discovered on the joint U examples."""
from collections import Counter
from ctypes import c_int, c_ubyte
from itertools import combinations
import json
from time import perf_counter

from inputs import E, P, W, OUT, expand, runs, save, rng_for
from necessity import LATE, components, fast, implied, precheck, restoration, text
from rare_replay import audit
from rediscover import test

TARGET = {(p,q,b-a):(a,a+n) for p,a,q,b,n in runs(expand(P))}
TRIPLE = {(6,7,3), (6,8,1), (7,8,-2)}
assert len(TARGET) == 12


def locate(hits):
    seen = covered = overlapping = 0
    peak = 0
    for d, (lo,hi) in TARGET.items():
        spans = [(a,a+n) for p,a,q,b,n,_ in hits if (p,q,b-a)==d]
        seen += bool(spans)
        long = any(min(y,hi)-max(x,lo)>=25 for x,y in spans)
        ov = any(min(y,v)-max(x,u)>=12 for (x,y),(u,v) in combinations(spans,2))
        depth = max((sum(x<=u<y for x,y in spans) for u,v in spans),default=0)
        cells = [set(range(x,y)) for x,y in spans]
        assert long == any(len(z & set(range(lo,hi)))>=25 for z in cells)
        assert ov == any(len(z & w)>=12 for z,w in combinations(cells,2))
        assert depth == max(Counter(c for z in cells for c in z).values(),default=0)
        covered += long
        if d in TRIPLE:
            overlapping += ov
        if d == (6,8,1):
            peak = depth
    return seen, covered, overlapping, peak


def run():
    start = perf_counter()
    precheck()
    expected = json.loads((OUT/"rare_replay.json").read_text())["cells"]
    observed = json.loads((OUT/"decision.json").read_text())["eye"]["hits"]
    times = [0.,0.]
    info = Counter()
    assert locate(observed)==(12,12,3,4) and test(E,observed,None,times,info)
    info.clear()
    totals = Counter()
    examples = []
    lab = components(LATE)
    arrows = implied(lab)
    buf = (c_ubyte*(256*144))()
    for name in sorted(expected):
        tag, lang = name.split("-")
        rules = restoration(tag)
        A = len(W.TEXT[lang][1])
        rng = rng_for("restoration",tag,lang)
        streams = {a:rng_for("restoration",tag,lang,a) for a in (50,100)}
        n_case = Counter()
        for i in range(4096):
            tx = text(tag,lang,rng)
            data = b"".join(bytes(t) for t in tx)
            for act,rs in streams.items():
                hist = (c_int*20)()
                n = fast(data,A,act,int(tag[1]),rs.getrandbits(64),2,hist,buf)
                assert n==hist[17]
                cases = [j for j in range(n) if buf[144*j+143]&16]
                assert len(cases)==hist[19]
                n_case[act] += len(cases)
                for j in cases:
                    raw, hits = audit(buf[144*j:144*(j+1)],tx,A,act,rules,lab,arrows)
                    seen, covered, overlapping, peak = locate(hits)
                    match = covered==12 and overlapping==3 and peak>=4
                    four = test(raw,hits,tx,times,info) if max(times)<60 else None
                    totals.update(dict(all_diagonals=int(seen==12),all_covered=int(covered==12),
                                       all_overlaps=int(overlapping==3),peak=int(peak>=4),
                                       location=int(match),cut=int(bool(four)),unknown=int(four is None),
                                       both=int(bool(match and four))))
                    examples.append([name,i,act,j,seen,covered,overlapping,peak,four])
        assert all(n_case[a]==expected[name][str(a)]["visible_redetect"] for a in streams)
        print(name,n_case,flush=True)
    totals["texts"] = len({(r[0],r[1]) for r in examples})
    totals["draws"] = len(examples)
    report = dict(totals=totals,threshold=info,search_seconds=times,seconds=perf_counter()-start,
                  fields="mask-language, text index, activity, visible index, diagonals, covered, overlaps, peak, need four",
                  rows=examples)
    save("location.json",report)
    print(totals,times,report["seconds"])


if __name__=="__main__":
    run()
