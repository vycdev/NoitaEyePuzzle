"""Ambiguous header/endpoint conventions and stricter controls for W474."""
from collections import Counter, defaultdict
import json
import random
import time

from screen import OUT, SEED, load, physical


def variants(w):
    n = sum(w)
    result = {}
    for orig in (0,1):
        for mode in ("all","raw","payload"):
            for side in ("first","last"):
                hits = []
                lo = 0
                for length in w:
                    a = lo if orig else max(lo,2)
                    b = lo+length
                    use = mode=="all" or (length if mode=="raw" else b-max(lo,2))==26
                    idx = a if side=="first" else b-1
                    if use and idx >= 2:
                        hits.append(idx-2)
                    lo = b
                result[f"rows.{orig}.{mode}.{side}"] = tuple(hits)
    for k in (3,4,5):
        for start in range(3):
            for mode in ("all","raw","payload"):
                for r in range(k):
                    result[f"{k}.{start}.{mode}.{r}"] = tuple(
                        i-2 for i in range(start+r,n,k)
                        if i>=2 and (mode=="all" or (i-r+k<=n and (mode=="raw" or i-r>=2))))
    return result


def slices(w, label):
    typ,start,mode,pos = label.split(".")
    all_cells = list(range(-2,sum(w)-2))
    hits = []
    if typ=="rows":
        width = 26
        chunks = [all_cells[j:j+26] for j in range(0,len(all_cells),26)]
        col = 0 if pos=="first" else -1
    else:
        width = int(typ)
        chunks = [all_cells[j:j+width] for j in range(int(start),len(all_cells),width)]
        col = int(pos)
    for group in chunks:
        surviving = [j for j in group if j>=0]
        if mode=="raw" and len(group)<width or mode=="payload" and len(surviving)<width:
            continue
        if typ=="rows" and start=="0":
            group = surviving
        if col < len(group) and group[col]>=0:
            hits.append(group[col])
    return tuple(hits)


def evaluate(x,ix):
    vals = [x[j] for j in ix]
    a = sum(vals[::2])-sum(vals[1::2])
    b = sum(-x[i] if i%2 else x[i] for i in ix)
    return (len(ix)%83,sum(vals)%83,a%83,(-a)%83,b%83,(-b)%83)


def ref(x,ix):
    z = [0]*6
    for j,i in enumerate(ix):
        s,t = (-1)**j,(-1)**i
        for a,b in enumerate((1,x[i],s*x[i],-s*x[i],t*x[i],-t*x[i])):
            z[a] = (b+z[a])%83
    return tuple(z)


def filter_rows(mat,heads):
    live = [(m,s,t) for m in range(len(mat[0])) for s in range(6) for t in (0,1)]
    history = []
    for row,h in zip(mat,heads):
        live = [(m,s,t) for m,s,t in live if row[m][s]==h[t]]
        history.append(live)
    return history


def run():
    start = time.perf_counter()
    panels,chart,xs,ws,heads = load()
    px,pw,ph = physical(panels,chart)
    declared = [variants(w) for w in ws]
    groups = defaultdict(list)
    for label in declared[0]:
        key = tuple(v[label] for v in declared)
        assert all(tuple(slices(w,label))==ix for w,ix in zip(pw,key))
        groups[key].append(label)
    keys = sorted(groups)
    positions = list(zip(*keys))
    fixed = {v for pair in heads for v in pair}
    fixed.update(chart.index(int(p[0]["value"])) for p in panels if int(p[0]["value"]) in chart)
    free = sorted(set(range(83))-fixed)
    gen = random.Random(SEED)
    sx = [[(i*9+j*13+1)%83 for i in range(len(x))] for j,x in enumerate(xs)]
    fake = [[evaluate(x,ix) for ix in row] for x,row in zip(sx,positions)]
    for s in range(6):
        t = [ref(x,row[-1])[s] for x,row in zip(sx,positions)]
        assert (len(keys)-1,s,0) in filter_rows(fake,[(u,1) for u in t])[-1]
    report = dict(labels=[groups[key] for key in keys], fixed=sorted(fixed),plants=6)
    for mode in ("eyes","rank","positions"):
        hist = Counter()
        for rep in range(1 if mode=="eyes" else 999):
            ys,pp = xs,positions
            if mode=="rank":
                shuffled = free.copy()
                gen.shuffle(shuffled)
                d = dict(zip(free,shuffled))
                ys = [[d.get(a,a) for a in x] for x in xs]
            if mode=="positions":
                pp = [[sorted(gen.sample(range(len(x)),len(ix))) for ix in row]
                      for x,row in zip(xs,positions)]
            mat = [[evaluate(x,ix) for ix in row] for x,row in zip(ys,pp)]
            path = filter_rows(mat,heads)
            if mode=="eyes":
                for m,key in enumerate(keys):
                    for s in range(6):
                        for t in range(2):
                            stop = next((p for p,(x,h,w) in enumerate(zip(px,ph,pw))
                                         if ref(x,slices(w,groups[key][0]))[s]!=h[t]),9)
                            assert all(((m,s,t) in live)==(j<stop) for j,live in enumerate(path))
                report["live"] = path
            hist[tuple(sum(s!=0 for m,s,t in live) for live in path)] += 1
        report[mode] = [[list(a),b] for a,b in sorted(hist.items())]
        print(mode,len(keys),[sum(b for a,b in hist.items() if a[j]) for j in range(9)])
    report["seconds"] = time.perf_counter()-start
    print(report["fixed"],report["seconds"])
    (OUT/"conventions.json").write_text(json.dumps(report,indent=1)+"\n")


if __name__=="__main__":
    run()
