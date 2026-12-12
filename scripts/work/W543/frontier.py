"""Empirical necessary conditions. No threshold is adopted."""
import bisect
import json
import math
from fractions import Fraction
from pathlib import Path
import time

OUT = Path("results/work/W543")


def analyze(groups):
    n = len(groups[0])
    assert all(len(g)==n for g in groups)
    need = math.ceil(.8*n)
    events = sorted(((s,i) for i,g in enumerate(groups) for s in g),reverse=True)
    tally = [0]*5
    best = None
    minimum = None
    eligible = 0
    for k,(value,i) in enumerate(events):
        tally[i] += 1
        if k+1<len(events) and events[k+1][0]==value:
            continue
        if tally[0]<need:
            continue
        if minimum is None:
            minimum = tally.copy()
        if tally[2]<10:
            continue
        eligible += 1
        ratio = Fraction(tally[2],max(tally[3:])) if max(tally[3:]) else math.inf
        if best is None or ratio>best[0]:
            best = ratio,tally.copy()
    # Direct order statistics. Within a plateau of intact foreign counts,
    # highest attainable cut minimizes both foreign shuffle counts.
    cut = sorted(groups[0],reverse=True)[need-1]
    direct = lambda t: [sum(s>=t for s in g) for g in groups]
    assert minimum==direct(cut)
    ratios = []
    for value in {min(s,cut) for s in groups[2]}:
        a,b,c,d,e = direct(value)
        if c>=10:
            ratios.append(Fraction(c,max(d,e)) if d+e else math.inf)
    assert best[0]==max(ratios)
    return dict(n=n,required=need,minimum_counts=minimum,max_ratio=str(best[0]),
                counts_at_max=best[1],eligible_steps=eligible,distinct_steps=len(set(x for x,i in events)))


def main():
    start = time.monotonic()
    p = json.loads((OUT/"packets.json").read_text())
    b = json.loads((OUT/"hard.json").read_text())
    res = {}
    for j,rival in (("EN","FI"),("FI","EN")):
        for name,rows in [("primary",{k:v["test"] for k,v in p.items()}),("B",b)]:
            groups = [[x[j][a] for x in rows[src]] for src,a in
                      ((j,"intact"),(j,"words"),(rival,"intact"),(rival,"letters"),(rival,"words"))]
            res[j+"-"+name] = analyze(groups)
    res["seconds"] = time.monotonic()-start
    print(res)
    (OUT/"frontier.json").write_text(json.dumps(res)+"\n")


if __name__=="__main__":
    main()
