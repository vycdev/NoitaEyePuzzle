"""Finite best thresholds and paired vs independent separation."""
import json
from pathlib import Path
import time
from bisect import bisect_left, bisect_right

OUT = Path("results/work/W578")


def compare(x,y,r):
    grid = sorted(set(x))
    ties = sum(a==b for a,b in zip(x,y))
    pos = sum(a>b for a,b in zip(x,y))
    pairs = [(sum(a>=t for a in x),sum(b>=t for b in y)) for t in grid]+[(0,0)]
    smallest = min(b for a,b in pairs if a>=410)
    most = max(a for a,b in pairs if b<=51)
    xx,yy = sorted(x),sorted(y)
    assert smallest==len(y)-bisect_left(yy,xx[-410])
    assert most==len(x)-bisect_right(xx,yy[-52])
    # half-tie AUC in all and same-runo comparisons
    sub = {k:sorted(b for b,j in zip(y,r) if k==j) for k in set(r)}
    auc = lambda v,a: (bisect_left(v,a)+bisect_right(v,a))/2
    total = sum(auc(yy,a) for a in x)
    within = sum(auc(sub[k],a) for a,k in zip(x,r))
    assert total==sum((a>b)+.5*(a==b) for a in x for b in y)
    return dict(min_false=smallest,max_native=most,wins=pos,ties=ties,
                auc=total/(len(x)*len(y)),within=within/sum(len(v)**2 for v in sub.values()),
                thresholds=1+len(grid))


def main():
    t = time.monotonic()
    report = {}
    for lang in ("EN","FI"):
        rows = json.loads((OUT/(lang+".json")).read_text())["test"]
        for j,name in enumerate(("full","join")):
            for a,arm in enumerate(("shuffle","reverse"),4):
                res = compare([x[3][j] for x in rows],[x[a][j] for x in rows],[x[0] for x in rows])
                report[lang+"-"+name+"-"+arm] = res
    report["seconds"] = time.monotonic()-t
    print(report)
    (OUT/"frontier.json").write_text(json.dumps(report)+"\n")


if __name__=="__main__":
    main()
