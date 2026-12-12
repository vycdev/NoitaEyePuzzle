"""Independent row construction, ordered run composition and bitset intersections."""
from collections import defaultdict
from itertools import groupby
import json
import time

from screen import OUT, physical, load


def layout(x, w, mode):
    k, kind, edge, tail = mode
    # Cut explicit groups from either edge, restore source order by index.
    lines = []
    it = iter(range(-2,len(x)))
    for size in w:
        lines.append([next(it) for i in range(size)])
    if kind == "stream":
        lines = [sum(lines,[])]
    pairs = []
    for line in lines:
        if kind != "native":
            line = [i for i in line if i>=0]
        if edge == "right":
            line.reverse()
        while line:
            group,line = line[:k],line[k:]
            if len(group) == k or tail != "full":
                pairs.extend((i,r) for r,i in enumerate(group) if i>=0)
    return [(r,x[i]) for i,r in sorted(pairs)]


def compose(run, start, width):
    # Fold all subsets of a contiguous monotone stretch as ordered triples.
    table = [(0,0,0)]
    vals = {r-start:v for r,v in run}
    assert len(vals) == len(run)
    backwards = run[0][0] > run[-1][0]
    for r in range(width):
        if r not in vals:
            table *= 2
        elif backwards:
            v = vals[r]
            table += [(n+1,s+v,v-a) for n,s,a in table]
        else:
            v = vals[r]
            table += [(n+1,s+v,a-v if n%2 else a+v) for n,s,a in table]
    return table


def summarize(segments, side, h, k):
    stop = h if side == 0 else k-h
    p = [(i,compose(run,side*h,stop)) for i,(tag,run) in enumerate(segments) if tag == side]
    rows = []
    for m in range(1<<stop):
        count = total = parity = 0
        parts = []
        for i,tab in p:
            n,s,a = tab[m]
            parts.append((i,-a if count%2 else a))
            count += n
            total += s
            parity |= (n%2)<<i
        rows.append((count%83,total%83,parity,parts))
    return rows


def signed(parts, parity):
    acc = 0
    for i,a in parts:
        acc += -a if bin(parity & ((1<<i)-1)).count("1")%2 else a
    return acc


def panel_filter(line, k, goal, want):
    # Output six bitsets of low-half assignments per high-half assignment.
    h = (k+1)//2
    # Split at a wrap even where a whole group uses just one side.
    segments = []
    for side,grp in groupby(line,key=lambda rv:int(rv[0]>=h)):
        run = []
        step = None
        for r,v in grp:
            if run:
                d = r-run[-1][0]
                if abs(d)!=1 or step is not None and d!=step:
                    segments.append((side,run))
                    run,step = [],None
                else:
                    step = d
            run.append((r,v))
        if run:
            segments.append((side,run))
    a,b = (summarize(segments,s,h,k) for s in (0,1))
    by_count,by_total = [[0]*83 for _ in range(2)]
    for m,(n,s,p,parts) in enumerate(a):
        by_count[n] |= 1<<m
        by_total[s] |= 1<<m
    signed_tables = {}
    if want[4] or want[5]:
        for q in set(row[2] for row in b):
            index = defaultdict(lambda:[0]*83)
            for m,(n,s,p,parts) in enumerate(a):
                index[p][signed(parts,q)%83] |= 1<<m
            signed_tables[q] = index
    for n,s,q,parts in b:
        u,v = goal
        res = [by_count[(u-n)%83], by_count[(v-n)%83],
               by_total[(u-s)%83], by_total[(v-s)%83],0,0]
        if signed_tables:
            for p,table in signed_tables[q].items():
                t = signed(parts,p)
                res[4] |= table[(u-t)%83]
                res[5] |= table[(v-t)%83]
        yield res


def pop(z):
    return bin(z).count("1")


def replay(lines,k,goals):
    h = (k+1)//2
    init = (1<<(1<<h))-1
    live = [[init]*6 for _ in range(1<<(k-h))]
    live[0] = [init-1]*6
    want = [True]*6
    trace = []
    snapshots = {}
    for j in range(len(goals)):
        if any(want):
            filters = panel_filter(lines[j],k,goals[j],want)
            seen = 0
            for row,ok in zip(live,filters):
                seen += 1
                for s in range(6):
                    row[s] &= ok[s]
            assert seen == len(live)
        counts = [sum(pop(z) for z in col if z) for col in zip(*live)]
        want = list(map(bool,counts))
        trace.append(counts)
        if j in (5,8):
            snap = []
            for col in list(zip(*live))[2:]:
                found = []
                for i,z in enumerate(col):
                    while z:
                        bit = z & -z
                        found.append((i<<h) + bit.bit_length()-1)
                        z ^= bit
                snap.append(found)
            snapshots[j+1] = snap
    return trace,snapshots


def main():
    start = time.perf_counter()
    panels,chart,_,_,_ = load()
    xs,ws,heads = physical(panels,chart)
    report = []
    for width in range(1,27):
        for kind in (["rows","stream","native"] if width==26 else ["rows","stream"]):
            for edge in (["left"] if kind=="native" else ["right","left"]):
                for tail in ["full","all"]:
                    mode = (width,kind,edge,tail)
                    lines = [layout(x,w,mode) for x,w in zip(xs,ws)]
                    trace,snap = replay(lines,width,heads)
                    report.append(dict(mode=mode,trace=trace,snap=snap))
        if width%5==0:
            print(width,round(time.perf_counter()-start,2),flush=True)
    t = time.perf_counter()-start
    (OUT/"replay.json").write_text(json.dumps(dict(records=report,seconds=t))+"\n")
    print("seconds",t)


if __name__ == "__main__":
    main()
