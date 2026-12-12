"""Line-ordinal x within-line masks. Run once with join and once with bits."""
from itertools import product
from collections import Counter
import json
import sys
import time

from screen import OUT, load, physical
from subsets import join, count_paths, direct
from replay import replay


def coords(w,key,k):
    mask,edge,keep = key
    out = []
    for j,length in enumerate(w):
        low = 2 if not j else 0
        for r in range(low,length):
            if (mask>>j)&1 and (keep or length==k):
                out.append({"native":r,"left":r-low,"right":length-r-1}[edge])
            else:
                out.append(-1)
    return out


def rebuild(x,w,key,k):
    mask,edge,keep = key
    cells = []
    for i,v in enumerate(x):
        j,r = divmod(i+2,k)
        if not (1<<j)&mask or not keep and k*(j+1)>len(x)+2:
            continue
        if edge=="right":
            r = min(k*(j+1),len(x)+2)-3-i
        if edge=="left" and j==0:
            r = i
        cells.append((r,v))
    return cells


def calculate(xs,ws,heads,key,k):
    cc = [coords(w,key,k) for w in ws]
    rows = []
    goals = list(zip(*heads))
    for n in (6,9):
        counts = [0,0]
        if n==6 or any(rows[0][:2]):
            states = count_paths(k,cc[:n])
            for t,g in enumerate(goals):
                if n==6 or rows[0][t]:
                    counts[t] = states.get(g[:n],(0,None))[0]
        rows.append(counts)
    # No selected cells in an elimination panel forces zero for all three stats.
    assert all(v for pair in heads[:6] for v in pair)
    if any(max(c)<0 for c in cc[:6]):
        return [r+[[],[],[],[]] for r in rows]
    for s in (1,2):
        hit = join(k,xs[:4],cc[:4],[g[:4] for g in goals],s==2)
        for group,g in zip(hit,goals):
            six = sorted(m for m in group if all(
                direct(xs[i],cc[i],m)[s]==g[i] for i in range(6)))
            nine = [m for m in six if all(direct(xs[i],cc[i],m)[s]==g[i] for i in range(6,9))]
            rows[0].append(six)
            rows[1].append(nine)
    return rows


def bitsets(xs,ws,heads,key,k):
    lines = [rebuild(x,w,key,k) for x,w in zip(xs,ws)]
    trace,hits = replay(lines,k,heads)
    return [trace[n-1][:2]+hits[n] for n in (6,9)]


def validate():
    k = 6
    ws = [[6]*q+[t] for q,t in zip((3,3,4,3,5,4,4,4,4),(1,5,2,4,3,4,3,1,1))]
    xs = [[(i*i+2*j+5*i+8)%83 for i in range(sum(w)-2)] for j,w in enumerate(ws)]
    cases = 0
    for key in product((7,13,31,63),("native","left","right"),(True,False)):
        cc = [coords(w,key,k) for w in ws]
        assert all(rebuild(x,w,key,k)==[(r,v) for r,v in zip(c,x) if r>=0]
                   for x,w,c in zip(xs,ws,cc))
        values = {m:[direct(x,c,m) for x,c in zip(xs,cc)] for m in range(1,1<<k)}
        for s in range(3):
            word = next(m for m,row in values.items() if all(v[s] for v in row))
            heads = [(v[s],1+v[s]%82) for v in values[word]]
            brute = []
            for n in (6,9):
                record = []
                for stat,t in product(range(3),range(2)):
                    match = [m for m,v in values.items() if all(
                        v[j][stat]==heads[j][t] for j in range(n))]
                    record.append(match if stat else len(match))
                brute.append(record)
            assert calculate(xs,ws,heads,key,k)==bitsets(xs,ws,heads,key,k)==brute
            cases += 1
    return cases


def run(method):
    start = time.perf_counter()
    plants = validate()
    mid = time.perf_counter()
    panels,chart,xs,ws,heads = load()
    if method=="bits":
        xs,ws,heads = physical(panels,chart)
    driver = {"join":calculate,"bits":bitsets}[method]
    results = []
    for key in product(range(1,64),("native","left","right"),(True,False)):
        results.append([key,driver(xs,ws,heads,key,26)])
        if len(results)%60==0 or len(results)==378:
            print(method,len(results),round(time.perf_counter()-mid,1),flush=True)
            data = dict(records=results,plants=plants,validation_seconds=mid-start,
                        seconds=time.perf_counter()-mid)
            (OUT/("lines_"+method+".json")).write_text(json.dumps(data)+"\n")


def verify():
    a,b = [json.loads((OUT/("lines_"+s+".json")).read_text()) for s in ("join","bits")]
    assert len(a["records"])==378 and a["records"]==b["records"]
    print([(d["plants"],d["validation_seconds"],d["seconds"]) for d in (a,b)])
    print("masks",378*((1<<26)-1))
    for j in (0,1):
        for edge in ("native","left","right"):
            for keep in (True,False):
                rows = [r[j] for (mask,e,f),r in a["records"] if e==edge and f==keep]
                print(j,edge,keep,[sum(v if i<2 else len(v) for v in col)
                                   for i,col in enumerate(zip(*rows))])
    print("active variable",[(key,r) for key,r in a["records"] if any(r[1][2:])][:5])


if __name__=="__main__":
    if sys.argv[1]=="verify":
        verify()
    else:
        run(sys.argv[1])
