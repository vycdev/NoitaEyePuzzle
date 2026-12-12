"""Independent CSV and atlas scan. Assign panel distances to original frame pairs."""
import csv
from collections import Counter
import itertools as it
import json
import math
from time import perf_counter
from inputs import OUT, PANELS, CSV_PATH, ATLAS_PATH, NAMES


def read():
    raw = {x:[] for x in NAMES}
    for r in csv.DictReader(CSV_PATH.read_text().splitlines()):
        raw[r['message']].append(int(r['value']))
    frames = [raw[n][0] for n in NAMES]
    bodies = [raw[n][1:] for n in NAMES]
    atlas = json.loads(ATLAS_PATH.read_text())['rows']
    windows = []
    for p,row in zip(PANELS,bodies):
        keep = [True]*len(row)
        for span in atlas:
            for name,(lo,hi) in zip(span['bodies'],span['coordinates']):
                if p==name:
                    keep[lo:hi]=[False]*(hi-lo)
        windows.append([[i for i in r if keep[i]] for r in (range(24,60), range(60,len(row)))])
    chart=sorted(set(it.chain(*bodies)))
    return frames, [[chart.index(x) for x in b] for b in bodies], windows


def js(a,b):
    # KL to mixture, sparse support. No entropy subtraction.
    x,y=Counter(a),Counter(b)
    ans=0.
    for k in x.keys() | y.keys():
        p,q=x[k]/len(a),y[k]/len(b)
        for t in (p,q):
            if t:
                ans+=t*math.log2(2*t/(p+q))
    return math.sqrt(max(ans/2,0))


def matrix(b,w):
    return [[[js([x[t] for t in u[h]],[y[t] for t in v[h]])
              for y,v in zip(b,w)] for x,u in zip(b,w)] for h in (0,1)]


def assignments(f):
    cols = [[v//k%5 for v in f] for k in (25,5,1)]+[f]
    masks=[]
    pairs=list(it.combinations(range(9),2))
    for col in cols:
        selected=[(a,b) for a,b in pairs if col[a]==col[b]]
        if 2<=len(selected)<=34:
            masks.append(selected)
    # Index the within-pair sets for each inverse assignment. Each row is
    # one bijection even when several bijections induce identical partitions.
    bits=[[0]*9 for _ in f]
    for k,(i,j) in enumerate(pairs):
        bits[i][j]=bits[j][i]=1<<k
    indices={}
    rows=[]
    for p in it.permutations(range(9)):
        idx=[]
        for mask in masks:
            key=sum(bits[p[i]][p[j]] for i,j in mask)
            idx.append(indices.setdefault(key,len(indices)))
        rows.append((*idx, all(x%2==0 for x in p[::2])))
    groups=[([ij for k,ij in enumerate(pairs) if (key>>k)&1],
             [ij for k,ij in enumerate(pairs) if not (key>>k)&1]) for key in indices]
    return groups,rows


def replay(m,groups,rows,expected):
    def delta(d,within,between):
        return (sum(d[i][j] for i,j in between)/len(between) -
                sum(d[i][j] for i,j in within)/len(within))
    stats=[[delta(d,*g) for d in m] for g in groups]
    err=max(abs(x-y) for a,b in zip(stats,expected["contrasts"]) for x,y in zip(a,b))
    assert err<1e-12
    vals=list(map(min,stats))
    cut=max(vals[:3])-1e-12
    accept=[v>=cut for v in vals]
    total=side=0
    for i,j,k,s in rows:
        if accept[i] or accept[j] or accept[k]:
            total+=1
            side+=s
    assert total==expected["all"]["num"] and side==expected["side"]["num"]
    return err


if __name__=="__main__":
    start=perf_counter()
    data=json.loads((OUT/"primary.json").read_text())
    f,b,w=read()
    assert [x[-1] for x in data["frames"]]==f
    m=matrix(b,w)
    error=max(abs(m[h][i][j]-data["distances"][h][k]) for h in (0,1)
              for k,(i,j) in enumerate(data["pairs"]))
    assert error<1e-12
    groups,rows=assignments(f)
    assert len(rows)==362880 and sum(r[3] for r in rows)==2880
    errors=[replay(m,groups,rows,data["eye"])]
    from test_frame import draw
    for k,expected in enumerate(data["plants"]):
        case=draw(data["frames"],b,k%3,k)
        errors.append(replay(matrix(case,w),groups,rows,expected))
    out=dict(checked=len(errors),matrix_error=error,contrast_error=max(errors),
             group_masks=len(groups),seconds=perf_counter()-start)
    print(out)
    (OUT/"replay.json").write_text(json.dumps(out,indent=2)+"\n")
