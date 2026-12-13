"""Necessary conditions only. No selector or alternative key/text recovery."""
import itertools
from pathlib import Path
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check
import once as o


def ceiling(bits,w):
    # Check every interval. It is feasible iff it never uses more than
    # a block's supply. Grow the right edge until that fails.
    pools = [1]+[sum(bits[i:i+w]) for i in range(0,len(bits),w)]
    longest = 0
    for start in range(len(bits)+1):
        left = pools.copy()
        for stop in range(start,len(bits)+1):
            k = (stop+w-1)//w
            left[k] -= 1
            if left[k]<0:
                break
            longest = max(longest,stop-start+1)
    # Independent optimum for any permutation. A mixed block can put its
    # full supply at either end but cannot connect both adjacent blocks.
    best = suffix = 1
    for i in range(0,len(bits),w):
        group = bits[i:i+w]
        best = max(best,suffix+sum(group))
        suffix = suffix+len(group) if all(group) else sum(group)
    assert longest==best
    return best


def distance(b,n,m=83):
    # For proposed y, any predecessor below y gives index y-1.
    # Any predecessor above gives y. Prefix/suffix minima exclude equality.
    inf = len(b)+1
    d = [inf]*m
    d[b[0]] = 0
    impossible = 0
    for t,target in enumerate(b[1:],1):
        below = list(itertools.accumulate([inf]+d,min))
        above = list(itertools.accumulate([inf]+d[::-1],min))[::-1]
        new = []
        for y in range(m):
            lo = y>0 and (y-1-17*t)%(m-1)<n
            hi = y<m-1 and (y-17*t)%(m-1)<n
            if target==y and not (lo or hi):
                impossible += 1
            new.append((target!=y)+min(below[y] if lo else inf,
                                       above[y+1] if hi else inf))
        d = new
    return min(d),impossible


def reverse(b,n,m=83):
    alphabet = [[y for y in range(m) if y!=prev] for prev in range(m)]
    d = [0]*m
    fixed = 0
    for tick in range(len(b)-1,0,-1):
        charges = [cost+(y!=b[tick]) for y,cost in enumerate(d)]
        indices = [(x+17*tick)%(m-1) for x in range(n)]
        d = [min(charges[pool[i]] for i in indices) for pool in alphabet]
        fixed += all(pool[i]!=b[tick] for pool in alphabet for i in indices)
    return d[b[0]],fixed


def tiny():
    cases = 0
    for m in (4,5,6):
        for n in range(1,m):
            possible = []
            for seq in itertools.product(range(m),repeat=4):
                if all(x!=y and (y-(y>x)-t*17)%(m-1)<n
                       for t,(x,y) in enumerate(zip((1,)+seq,seq),1)):
                    possible.append(seq)
            assert len(possible)==n**4
            for b in itertools.product(range(m),repeat=4):
                actual = min(sum(x!=y for x,y in zip(b,c)) for c in possible)
                assert actual==distance((1,)+b,n,m)[0]==reverse((1,)+b,n,m)[0]
                cases += 1
    return cases


def main():
    before = time.monotonic()
    gate,_,_,wire,out = check.load()
    assert o.read(o.OUT/'replay.json')['seal']==o.pin(o.OUT/'seal.json')
    report = dict(utc=o.utc(),tiny=tiny(),panels={},synthetic=0)
    for n in (26,29,30):
        for w,a in gate.running.PAIRS:
            body = [0]+[(j*j+a*j+w)%n for j in range(135)]
            b,trace = check.encode(body,(w,a,0))
            assert distance(b,n)==reverse(b,n)==(0,0)
            report['synthetic'] += 1
    for name,b,txt in zip(o.NAMES,wire,out['offer']['text']):
        ranks = check.rank_stream(b)
        tests = report['panels'][name] = {}
        for n in (26,29,30):
            cost,fixed = distance(b,n)
            assert (cost,fixed)==reverse(b,n)
            outside = sum(x>=n for x in ranks)
            assert fixed<=cost<=len(ranks) and outside<=2*cost
            assert outside==sum(x>=n for x in txt[1:])
            tests[str(n)] = dict(outside=outside,forced=fixed,distance=cost)
        bits = [x<30 for x in ranks]
        bounds = [ceiling(bits,w) for w in range(5,13)]
        actual = max((len(list(g)) for ok,g in itertools.groupby(txt,lambda x:x<30)
                      if ok),default=0)
        assert actual<=bounds[out['offer']['key'][0]-5]
        tests['run'] = dict(selected=actual,ceilings=bounds,maximum=max(bounds))
        print(name,tests)
    for n in (26,29,30):
        print(n,{k:sum(panel[str(n)][k] for panel in report['panels'].values())
                 for k in ('outside','forced','distance')})
    report['wall'] = time.monotonic()-before
    o.save('bounds.json',report)
    print(report['tiny'],report['synthetic'],report['wall'])


if __name__=='__main__':
    main()
