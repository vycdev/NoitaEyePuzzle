"""Conditional aligned-copy check and two period-aligned difference obstructions."""
from collections import defaultdict
import hashlib
from itertools import groupby
import json
import subprocess
from time import monotonic
from extended import ATLAS
from trial import DIGITS, ORDERS, OUT, audit_books, inverse, load, rng


def pair(data,rec):
    rows = []
    for name,(u,v) in zip(rec['bodies'],rec['coordinates']):
        rows.append((u-1,data[name][1:v]))
    return rows


def sample(rows,b,source):
    out = []
    idx = 0
    for start,wire in rows:
        h = 0
        for t,c in enumerate(wire[:start]):
            d = DIGITS[t%6]
            h = next((p*d+h+b*t)//83 for p in range(83) if (p*d+h+b*t)%83==c)
        out.append([start,wire[:start],h])
    for _ in range(len(rows[0][1])-rows[0][0]):
        while True:
            p = source[idx]
            idx += 1
            values = [divmod(p*DIGITS[len(v)%6]+b*len(v)+h,83) for _,v,h in out]
            if all(c!=v[-1] for (_,v,_),(q,c) in zip(out,values)):
                break
        for row,(q,c) in zip(out,values):
            row[1].append(c)
            row[2]=q
    return [(u,v) for u,v,_ in out]


def solve(jobs):
    raw = []
    for b,rows in jobs:
        args = [b,len(rows[0][1])-rows[0][0]]
        for pos,row in rows:
            assert len(row)-pos==args[1]
            args.extend([pos,*row])
        raw.append(' '.join(map(str,args)))
    v = subprocess.check_output(['generated/work_W585/copies'],input='\n'.join(raw)+'\n',text=True)
    return [list(map(int,line.split())) for line in v.splitlines()]


def edges(rows):
    assert rows[1][0]-rows[0][0]==12
    return list(zip(*(v[s:] for s,v in rows)))


def b0_lower(arcs):
    # Four consecutive equal-source steps force the last outputs to coincide.
    return sum(len(list(g))//4 for different,g in groupby(arcs,key=lambda e:e[0]!=e[1]) if different)


def delta_test(groups):
    # b=1. Project the necessary addition-with-carry relation along each path.
    # No assumption of injectivity except for distinct endpoints of observed edges.
    out = defaultdict(set)
    inc = defaultdict(set)
    for arcs in groups:
        for x,y in arcs[1:]:
            out[x].add(y)
            inc[y].add(x)
    collision = any(len(s)>2 for s in list(out.values())+list(inc.values()))
    cycle = False
    for root in list(out):
        layer = {root}
        for length in range(1,7):
            layer = {y for x in layer for y in out[x]}
            if root in layer:   # 0 < 12*length <= sum <= 13*length < 83
                cycle = True
    dom = [set(range(83)) for _ in range(83)]
    deltas = [[set(range(-9,10))]+[{0,1} for _ in arcs] for arcs in groups]
    change = True
    while change:
        change = False
        for g,arcs in enumerate(groups):
            dp = deltas[g]
            for i,(x,y) in enumerate(arcs):
                keep = [set() for _ in range(4)]
                for r in dom[x]:
                    for old in dp[i]:
                        new,s = divmod(r+12+old,83)
                        if s in dom[y] and new in dp[i+1] and (r==s)==(x==y):
                            for subset,z in zip(keep,[r,s,old,new]):
                                subset.add(z)
                if not keep[0]:
                    return [collision,cycle,True]
                for domain,small in zip([dom[x],dom[y],dp[i],dp[i+1]],keep):
                    if domain!=small:
                        change = True
                        domain.intersection_update(small)
    return [collision,cycle,False]


def main():
    start = monotonic()
    data = load()
    atlas = json.loads(ATLAS.read_text())['rows']
    cases = [pair(data,r) for r in atlas]
    books = audit_books()
    jobs = []
    for i,rows in enumerate(cases):
        for b in (0,1):
            for lang in ('EN','FI'):
                w = sample(rows,b,books[lang][i+1])
                jobs.append((b,w))
                if i in (0,6):
                    chart = list(range(83))
                    rng('copy-'+lang,2*i+b).shuffle(chart)
                    arcs = [(chart[a],chart[c]) for a,c in edges(w)]
                    if b:
                        assert not any(delta_test([arcs]))
                    else:
                        assert b0_lower(arcs)==0
    plants = solve(jobs)
    for scores,(_,rows) in zip(plants,jobs):
        assert scores==[len(rows[0][1])-rows[0][0]]*5
    results = solve([(-1,rows) for rows in cases])
    assert len(results)==18*1440
    off = sorted(ORDERS).index(DIGITS)
    info = {}
    for i,rows in enumerate(cases):
        name = atlas[i]['id']
        n = len(rows[0][1])-rows[0][0]
        record = dict(n=n,arms=[])
        for b in (0,1):
            j = i*1440+720*b
            table = results[j:j+720]
            decoded = [inverse(v,DIGITS,b)[s:] for s,v in rows]
            agree = [x==y for x,y in zip(*decoded)]
            run = max((len(list(g)) for ok,g in groupby(agree) if ok),default=0)
            assert table[off][:2]==[sum(agree),run]
            record['arms'].append(dict(printed=table[off],any_order=list(map(max,zip(*table))),
                                       possible=sum(x[-1]==n for x in table)))
        info[name]=record
    a,c = [edges(cases[i]) for i in [0,6]]
    report = dict(cases=info,controls=len(jobs),b0=[b0_lower(a),b0_lower(c)],
                  b1_fixed=[[i for i,(x,y) in enumerate(v) if x==y] for v in [a,c]],
                  b1_checks=[delta_test(g) for g in [[a],[c],[a,c]]],
                  sha256=hashlib.sha256(json.dumps(results).encode()).hexdigest(),
                  seconds=monotonic()-start)
    print(report['b0'],report['b1_fixed'],report['b1_checks'])
    for b in (0,1):
        for key in ['printed','any_order']:
            print(b,key,list(map(max,zip(*(r['arms'][b][key] for r in info.values())))))
    (OUT/'copies.json').write_text(json.dumps(report)+'\n')


if __name__=='__main__':
    main()
