"""Recount all small menus, check full-menu witnesses with rational arithmetic."""
from itertools import combinations
from math import comb
from source import OUT, TMP
from check import load_cases, tally

def verify():
    cases = load_cases('forced')
    out = []
    for path,n in [(TMP/'tiny.txt',12),(OUT/'exhaust.txt',83)]:
        rows = path.read_text().splitlines()
        assert len(rows)==24
        for i,row in enumerate(rows):
            p,m,_ = cases['forcedP',i]
            segments = [r[l:h] for r,bounds in zip(p[:4],m[:4]) for l,h in bounds]
            def rate(c):
                g,b,e = tally(segments,set(c))
                return (b-e)/g if g>=6 else -2,g if b==g and g>=6 else 0
            tok = row.split()
            j,tests,eligible,better,tied = map(int,tok[:5])
            base,high = map(float,tok[5:7])
            best = list(map(int,tok[7:13]))
            maxg,ntop = map(int,tok[13:15])
            top = list(map(int,tok[15:]))
            assert i==j and tests==comb(n,6)
            assert all(len(set(a))==6 and min(a)>=0 and max(a)<n for a in [best,top])
            true,tg = rate(range(6))
            assert abs(true-base)<1e-13 and abs(rate(best)[0]-high)<1e-13
            assert rate(top)[1]==maxg and tg==25 and maxg>=25 and tied>=1
            if n==12:
                scores,perf = zip(*(rate(c) for c in combinations(range(n),6)))
                assert eligible==sum(s>-2 for s in scores)
                assert better==sum(s>true for s in scores)
                assert tied==scores.count(true)
                assert abs(max(scores)-high)<1e-13
                assert max(perf)==maxg and perf.count(maxg)==ntop
            else:
                out.append((better,tied,high,maxg,ntop,eligible))
    replay = (OUT/'recount.txt').read_text().splitlines()
    assert len(replay)==len(rows)
    for r,o in zip(replay,rows):
        a,b = r.split(),o.split()
        assert a[:5]==b[:5] and a[7:]==b[13:15]
        assert all(abs(float(a[i])-float(b[i]))<1e-13 for i in [5,6])
    for j in zip(*out):
        print(min(j),max(j),sum(j))
    print(sum(a==0 and b==1 for a,b,*_ in out),sum(g==25 and t==1 for _,_,_,g,t,_ in out))

if __name__=='__main__':
    verify()
