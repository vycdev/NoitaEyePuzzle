"""Cross-panel compatibility of a common verse sample, no decryption."""
from itertools import combinations, product, chain
from time import monotonic
from pathlib import Path
import json
import subprocess
from sun import books, OUT, T, SEG, load, forward, locations, ABC, rng

BIN = Path('generated/work_W579/joint')


def scan(rows,f,K,floor):
    lines = [f'{len(rows)} {len(f)} {len(K)}']
    for v in chain(rows,f,K):
        lines.append(' '.join(map(str,[len(v),*v])))
    out = subprocess.check_output([BIN,str(floor)],input='\n'.join(lines)+'\n',text=True)
    return [list(map(int,r.split())) for r in out.splitlines()]


def pattern(v):
    seen = {}
    return [seen.setdefault(x,i) for i,x in enumerate(v)]


def test(rows,f,legs,src,shared):
    p,q = [],[]
    for i,t in legs:
        p.extend(rows[i][t:t+len(src)])
        q.extend(int(f[t+j,x]) for j,x in enumerate(src))
        if not shared:
            if pattern(p)!=pattern(q):
                return False
            p,q = [],[]
    return pattern(p)==pattern(q)


def tiny():
    gen = rng('joint',0)
    for it in range(12):
        f = forward(SEG)[it%2][:6]
        K = [bytes(gen.randrange(5) for j in range(6)) for _ in range(2)]
        lab = gen.sample(range(83),83)
        rows = [[lab[f[t,x]] for t,x in enumerate(K[0])] for i in range(3)]
        assert test(rows,f,[(i,0) for i in range(3)],K[0],True)
        rows[0][0] = (rows[0][0]+1)%83
        assert not test(rows,f,[(i,0) for i in range(3)],K[0],True)
        if it%2:
            rows = [[gen.randrange(5) for _ in range(6)] for i in range(3)]
        actual = scan(rows,f,K,1)
        for res,(shared,distinct,n) in zip(actual,product(range(2),range(2),(2,3))):
            for m in range(6,0,-1):
                count = sum(test(rows,f,list(zip(ix,starts)),v[s:s+m],shared)
                      for ix in combinations(range(3),n) for starts in product(range(7-m),repeat=n)
                      if not distinct or len(set(starts))==n for v in K for s in range(7-m))
                if count:
                    assert res[:2]==[m,count],(it,res,shared,distinct,n,m,count)
                    break
            else:
                assert res[:2]==[0,0]


def run():
    start = monotonic()
    tiny()
    rows = [r[1:] for r in load().values()]
    results = []
    for bi,K in enumerate(books()):
        for arm,f in enumerate(forward(SEG)):
            independent = locations(SEG)[arm].argsort(axis=1)
            if bi==arm==0:
                legs = [(6,74),(7,77),(8,75)]
                v = K[13][6246:6270]
                print('quoted',test(rows,independent,legs,v,False),test(rows,independent,legs,v,True))
                for i,j in combinations(legs,2):
                    for m in range(1,25):
                        if not test(rows,independent,[i,j],v[:m],True):
                            print(i,j,m)
                            break
            data = scan(rows,f,K,6)
            if any(not x[0] for x in data):
                data = scan(rows,f,K,3)
            print(bi,arm,monotonic()-start,data,flush=True)
            for rec,(shared,distinct,n) in zip(data,product(range(2),range(2),(2,3))):
                m,count,r,s,*offsets = rec
                assert m and count and len(offsets)==2*n
                assert not distinct or len(set(offsets[1::2]))==n
                assert test(rows,independent,list(zip(*[iter(offsets)]*2)),K[r][s:s+m],shared)
            results.append(data)
    (OUT/'joint.json').write_text(json.dumps(dict(seconds=monotonic()-start,
                                            scans=results),indent=1)+'\n')


if __name__=='__main__':
    run()
