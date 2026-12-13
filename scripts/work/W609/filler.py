"""Finite membership-error bounds. Commands in WORK_W609."""
from collections import Counter
import itertools
import json
import subprocess
import time
from audit609 import read
import screen as sc

SIZES=(30,45,56)


def cost(freq,sizes=SIZES):
    v=sorted(freq,reverse=True)
    return [sum(v[t:]) for t in sizes]


def cover(n,m,stride):
    windows=[[(a+j*stride)%n for j in range(m)] for a in range(n)]
    assert all(len(set(row))==m for row in windows)
    assert Counter(itertools.chain(*windows))==Counter({i:m for i in range(n)})
    return windows


def local(cols,sizes=SIZES):
    best=[10**9]*len(sizes)
    for selected in itertools.product(*cols):
        f=map(sum,zip(*selected))
        best=list(map(min,best,cost(f,sizes)))
    return best


def controls():
    r=sc.rng('filler',1)
    for _ in range(24):
        cols=[[[r.randrange(3) for _ in range(6)] for i in range(2)] for j in range(7)]
        c=min(sum(min(sum(f[x] for x in keep) for f in options) for options in cols)
              for keep in itertools.combinations(range(6),3))
        assert local(cols,[3])==[c]
        for stride in (1,3):
            values=[local([cols[i] for i in win],[3])[0] for win in cover(7,3,stride)]
            assert sum(values)<=3*c


def main():
    start=time.perf_counter()
    controls()
    p=[row[2:] for row in read()]
    inp=''.join(' '.join(map(str,[len(row)]+row))+'\n' for row in p)
    lines=subprocess.check_output(['generated/work_W609/filler'],input=inp.encode()).decode().splitlines()
    print('native and controls',time.perf_counter()-start,flush=True)
    assert len(lines)==83
    v=list(map(int,lines[0].split()))
    assert len(v)==144
    pieces=[v[i:i+3] for i in range(0,len(v),3)]
    result=json.loads((sc.OUT/'screen.json').read_text())
    actual=[cost(Counter(''.join(t)).values()) for a,b,t in result['actual']]
    for j,c in enumerate(actual):
        assert all(u>=b for u,b in zip(c,pieces[(j%2)*24+(j//2%2)*12]))
    windows=cover(26,5,1)+cover(26,5,5)
    records=[]
    for line in lines[1:]:
        perm,s,*v=line.split()
        costs=[list(map(int,v[t:t+3])) for t in range(0,len(v),3)]
        assert len(costs)==52
        bounds=[max((sum(col[:26])+4)//5,(sum(col[26:])+4)//5) for col in zip(*costs)]
        records.append([perm,int(s),bounds,costs])
    assert len({(a,b) for a,b,c,d in records})==82
    for i,c in enumerate(pieces):
        perm='012345' if (i//6)%2 else '234501'
        bounds=next(b for a,s,b,_ in records if a==perm and s==(1 if i<24 else -1))
        assert all(x>=y for x,y in zip(c,bounds))
    low=list(map(min,zip(*(r[2] for r in records))))
    print('literal',actual,'piece',list(map(min,zip(*pieces))),'global',low,flush=True)
    # Verify a minimizing map per width by independent counters, sorted frequencies.
    indices=sorted({next(i for i,row in enumerate(records) if row[2][j]==v) for j,v in enumerate(low)})
    for index in indices:
        perm,s,_,costs=records[index]
        cols=[]
        for t in range(26):
            data=[]
            for init in range(6):
                f=Counter()
                for row in p:
                    q=init
                    for a in range(0,len(row)-25,26):
                        f[(row[a+t]-s*sc.CUT[q])%83]+=1
                        q=int(perm[q])
                data.append([f[x] for x in range(83)])
            cols.append(data)
        for w,expected in zip(windows,costs):
            assert local([cols[t] for t in w])==expected
    print('indices',indices,'total',time.perf_counter()-start)
    (sc.OUT/'filler.json').write_text(json.dumps(dict(actual=actual,pieces=pieces,
            records=records,replayed=indices),separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
