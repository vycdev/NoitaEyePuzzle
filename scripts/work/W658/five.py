"""56-rank threshold, five by five block certificate."""
from collections import Counter
import json
from itertools import permutations, product
import subprocess
import time
from trial import OUT,eyes,rng,U,V


def census(a,b,grid,cap=56):
    args=[len(a),len(b),cap,*a,*b]
    for row in grid:
        for cell in row:
            args.extend([len(cell),*cell])
    got=subprocess.run(['generated/work_W658/five'],text=True,
        input=' '.join(map(str,args))+'\n',stdout=subprocess.PIPE,check=True)
    counts=list(map(int,got.stdout.split()))
    assert len(counts)==84
    return {i:x for i,x in enumerate(counts) if x}


def check():
    g=rng('five',1)
    for w in [8,18]:
        for phase in range(144):
            assert any(all(len({((start+i*w+j+phase)%144)//w for j in range(5)})==1
                           for i in range(5)) for start in [24,28])
    for n,m in [(5,5),(5,6),(6,5)]:
        a,b=g.sample(range(1,83),n),g.sample(range(1,83),m)
        chart=g.sample(range(83),56)
        grid=[[[(x+a[i]*b[j])%83 for x in g.sample(chart,9)] for j in range(5)]
              for i in range(5)]
        exact=Counter(len({(d-x*y)%83 for i,x in enumerate(p) for j,y in enumerate(q)
                           for d in grid[i][j]})
                      for p in permutations(a,5) for q in permutations(b,5))
        assert census(a,b,grid,83)==exact
        assert census(a,b,grid)=={k:v for k,v in exact.items() if k<=56}
        assert sum(census(a,b,grid).values())>=1


def main():
    start=time.monotonic()
    check()
    rows,h,_=eyes()
    assert h==66
    report={}
    for w,off,s,c in product([8,18],[0,96],[1,-1],[24,28]):
        def values(text):
            return [(ord(x)-64+off)%83 for x in text]
        def obs(t):
            return [(r[t]-r[t-1])%83 for r in rows if t<len(r)]
        slow,fast=(V,U) if w==8 else (U,V)
        grid=[[obs(c+i*w+j) for j in range(5)] for i in range(5)]
        hist=census([(x*s)%83 for x in values(slow)],values(fast),grid)
        print(w,off,s,c,hist,flush=True)
        report[str((w,off,s,c))]=hist
    elapsed=time.monotonic()-start
    print(elapsed)
    (OUT/'five.json').write_text(json.dumps(dict(seconds=elapsed,report=report))+'\n')


if __name__=='__main__':
    main()
