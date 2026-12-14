"""Support histogram over 4 by 4 subrectangles, no key outputs."""
from itertools import product, permutations
from collections import Counter
import math
import time
import subprocess
import json
from trial import OUT,eyes,rng,U,V


def census(a,b,grid):
    args = [len(a),len(b),*a,*b]+[d for row in grid for cell in row for d in cell]
    got = subprocess.run(['generated/work_W658/blocks'],text=True,
        input=' '.join(map(str,args))+'\n',stdout=subprocess.PIPE,check=True)
    counts=list(map(int,got.stdout.split()))
    assert len(counts)==84 and sum(counts)==math.perm(len(a),4)*math.perm(len(b),4)
    return {i:x for i,x in enumerate(counts) if x}


def check():
    g=rng('block',1)
    for n,m in [(4,4),(4,5),(5,4),(5,5)]:
        a,b=g.sample(range(1,83),n),g.sample(range(1,83),m)
        grid=[[[g.randrange(83) for _ in range(9)] for j in range(4)] for i in range(4)]
        exact=Counter(len({(d-x*y)%83 for i,x in enumerate(p) for j,y in enumerate(q)
                           for d in grid[i][j]})
                      for p in permutations(a,4) for q in permutations(b,4))
        assert census(a,b,grid)==exact
    for w in [8,18]:
        for phase in range(144):
            assert any(all(len({((i*w+j+phase)%144)//w for j in range(c,c+4)})==1
                           for i in range(24//w+1,24//w+5)) for c in [0,3])


def main():
    start=time.monotonic()
    check()
    rows,h,_=eyes()
    assert h==66
    report={}
    for w,off,s,c in product([8,18],[0,96],[1,-1],[0,3]):
        def values(text):
            return [(ord(x)-64+off)%83 for x in text]
        def obs(t):
            assert 24<=t<=96
            return [(r[t]-r[t-1])%83 for r in rows]
        slow,fast=(V,U) if w==8 else (U,V)
        grid=[[obs(i*w+j) for j in range(c,c+4)] for i in range(24//w+1,24//w+5)]
        hist=census([(x*s)%83 for x in values(slow)],values(fast),grid)
        print(w,off,s,c,min(hist),flush=True)
        report[str((w,off,s,c))]=hist
    elapsed=time.monotonic()-start
    print(elapsed)
    (OUT/'blocks.json').write_text(json.dumps(dict(seconds=elapsed,report=report))+'\n')


if __name__=='__main__':
    main()
