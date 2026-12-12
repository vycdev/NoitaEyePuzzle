"""One-panel robustness of the original binary subset screen."""
from collections import Counter
import json
import time

from screen import OUT, physical, load
from replay import layout, panel_filter, pop
from subsets import columns, direct, count_paths, modes, join


def tolerate(k,lines,heads):
    h = (k+1)//2
    exact = [[(1<<(1<<h))-1]*6 for i in range(1<<(k-h))]
    exact[0] = [z-1 for z in exact[0]]
    one = [[0]*6 for row in exact]
    want = [True]*6
    trace = []
    hits = []
    for j in range(9):
        if any(want):
            for a,b,ok in zip(exact,one,panel_filter(lines[j],k,heads[j],want)):
                for s in range(6):
                    b[s] = a[s] | (b[s] & ok[s])
                    a[s] &= ok[s]
        counts = [sum(pop(z) for z in col if z) for col in zip(*one)]
        trace.append(counts)
        want = list(map(bool,counts))
        if j==5 or j==8:
            records = []
            for group in list(zip(*one))[2:]:
                rec = []
                for i,v in enumerate(group):
                    while v:
                        bit = v & -v
                        rec.append((i<<h)+bit.bit_length()-1)
                        v -= bit
                records.append(rec)
            hits.append(records)
    return trace,hits


def independent(k,xs,cc,goals):
    # A single miss leaves at least two of the three disjoint pairs untouched.
    pool = [set() for _ in range(4)]
    for skip in range(0,6,2):
        take = [i for i in range(6) if i//2!=skip//2]
        for s in range(2):
            sets = join(k,[xs[i] for i in take],[cc[i] for i in take],
                        [[g[i] for i in take] for g in goals],bool(s))
            for t,words in enumerate(sets):
                pool[2*s+t].update(words)
    verified = []
    for length in (6,9):
        result = []
        for slot,words in enumerate(pool):
            g = goals[slot%2]
            s = slot//2+1
            keep = sorted(m for m in words if sum(
                direct(xs[i],cc[i],m)[s]!=g[i] for i in range(length))<=1)
            result.append(keep)
        pool = result
        verified.append(result)
    return verified


def run():
    start = time.perf_counter()
    panels,chart,xs,ws,heads = load()
    px,pw,ph = physical(panels,chart)
    report = []
    goals = list(zip(*heads))
    for mode in modes():
        k = mode[0]
        lines = [layout(x,w,mode) for x,w in zip(px,pw)]
        path,hits = tolerate(k,lines,ph)
        cc = [columns(w,mode) for w in ws]
        assert independent(k,xs,cc,goals)==hits
        for n in (6,9):
            if n==9 and not any(path[5][:2]):
                assert not any(path[8][:2])
                continue
            states = count_paths(k,cc[:n])
            for t,g in enumerate(goals):
                match = sum(num for vec,(num,ex) in states.items()
                            if sum(a!=b for a,b in zip(vec,g))<=1)
                assert path[n-1][t]==match
        report.append([mode,path,hits])
        if len(report)%40==0:
            print(len(report),round(time.perf_counter()-start,2),flush=True)
    for j in range(9):
        print(j+1,[sum(path[j][s] for m,path,hits in report) for s in range(6)])
    total = time.perf_counter()-start
    print(total)
    (OUT/"tolerance.json").write_text(json.dumps(dict(records=report,seconds=total))+"\n")


if __name__=="__main__":
    run()
