"""Rigorous upper bound on two all-letter bodies after acceptance."""
from collections import defaultdict, Counter
from itertools import product,combinations
from math import prod
from fractions import Fraction
import subprocess
import time
from draws import *
import euler_support as support
import trails


def near(items):
    raw = ''.join(' '.join(map(str,[len(b),k,*b]))+'\n' for b,k in items)
    lines = subprocess.check_output([str(BULK/'near')],input=raw,text=True).splitlines()
    result = [tuple(map(int,line.split())) for line in lines]
    assert len(result)==len(items) and all(count>=1 for _,count in result)
    return result


def tiny():
    groups = defaultdict(list)
    for row in product(range(3),repeat=8):
        if all(a!=b for a,b in zip(row,row[1:])):
            groups[row[0],tuple(sorted(zip(row,row[1:])))].append(row)
    data,truth = [],[]
    for cases in groups.values():
        assert len(cases)==support.trail_count(cases[0])
        for case in cases:
            for k in range(7):
                data.append((case,k))
                truth.append(sum(sum(x!=y for x,y in zip(row,case))<=k for row in cases))
    assert truth==[n for _,n in near(data)]
    return len(data)


def study(case):
    bodies = case['wire']
    forward = near([(b[24:],22) for b in bodies])
    reverse = near([(b[24:][::-1],22) for b in bodies])
    assert [n for _,n in forward]==[n for _,n in reverse]
    total = [support.trail_count(b[24:]) for b in bodies]
    lower = prod(t-n for t,(_,n) in zip(total,forward))
    numerator = 0
    letters = []
    for b in bodies:
        allowed = [set((audit.CHART[p].index(c)-x)%82 for x in range(29))
                   for p,c in zip(b,b[1:25])]
        pairs = [(u,v) for u in allowed[0] for v in allowed[1]
                 if all(t in a for t,a in zip(audit.shift((u,v)),allowed))]
        assert pairs==[tuple(case['key'][:2])]
        f,_ = trails.paths(b,audit.shift(pairs[0]),False)
        g,_ = trails.paths(b,running.clock(*pairs[0]),True)
        assert f==g
        letters.append(len(f))
    for i,j in combinations(range(9),2):
        numerator += letters[i]*letters[j]*prod(x for a,x in enumerate(total) if a not in (i,j))
    # Independent union with overlap removed via a generating polynomial.
    none,one = 1,0
    for t,l in zip(total,letters):
        none,one = none*(t-l),one*(t-l)+none*l
    exact = prod(total)-none-one
    assert 0<exact<=numerator<lower-1
    print(lower/prod(total),exact/(lower-1),sum(n for n,_ in forward),flush=True)
    return dict(letters=letters,total=total,near=forward,reverse=reverse,lower=lower,
                numerator=exact,union_bound=numerator,upper=exact/(lower-1))


if __name__=='__main__':
    start = time.process_time()
    trails.deadline = start+300
    checks = tiny()
    cases = generate(samples.load_books(),'development',False)
    data = [study(c) for c in cases]
    write(OUT/'pairbound.json',dict(tiny=checks,data=data,cpu=time.process_time()-start))
