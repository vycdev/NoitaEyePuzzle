"""Run one whole-cycle calculation and compare with direct starts on tiny inputs."""
import hashlib
import itertools
import json
import random
import subprocess
import sys
import time
from rewind import OUT, P, S, G, ROOT, SIZES, save

BULK = ROOT/'generated/work_W695'


def full_order(p,g):
    assert pow(g,p-1,p)==1
    x=p-1
    factors=[]
    for d in range(2,1+int(x**.5)):
        if x%d==0:
            factors.append(d)
            while x%d==0:
                x//=d
    if x>1:
        factors.append(x)
    powers={d:pow(g,(p-1)//d,p) for d in factors}
    assert 1 not in powers.values()
    return powers


def naive(p,g,n,sizes):
    out={x:[0]*16 for x in range(1,p)}
    for initial in out:
        for i,(stride,inv) in enumerate(itertools.product([n-1,n],[False,True])):
            s=initial
            got={0}
            for _ in range(p):
                d=list(range(n))
                for k in range(n-1,n-1-stride,-1):
                    s=s*g%p
                    j=(s*k+p//2)//p
                    d[j],d[k]=d[k],d[j]
                r=d.index(0) if inv else d[0]
                if r not in got:
                    got.add(r)
                    if len(got)-1 in sizes:
                        out[s][i*4+sizes.index(len(got)-1)]+=1
                    if len(got)==n:
                        break
            else:
                return None
    return out


def run(binary,p,g,n,sizes,probes,warm):
    args = [p,g,n,*sizes,1,p-1,warm,6]
    proc=subprocess.run([str(BULK/binary),*map(str,args)],
                        input='\n'.join(map(str,probes))+'\n',text=True,
                        timeout=2100,check=True,capture_output=True)
    rows=proc.stdout.splitlines()
    read={}
    while rows[0].startswith('probe'):
        k,*y=map(int,rows.pop(0).split()[1:])
        assert k not in read
        read[k]=y
    assert set(probes)==set(read)
    table=[list(map(int,r.split())) for r in rows[:21]]
    assert len(rows)==22 and all(a[1]==p-1 for a in table[:16])
    assert table[16][1]==16*(p-1)
    assert sum(table[19])==sum(table[20])==p-1
    assert sum(a[0] for a in table[:16])==table[17][1]
    masks={int(h):int(v) for h,v in (s.split(':') for s in rows[21].split())}
    assert sum(masks.values())==p-1
    for i in range(16):
        assert sum(v for h,v in masks.items() if h>>i&1)==table[i][0]
    info=dict(command=[binary,*args],runtime=proc.stderr.strip(),
              cell_and_joint=table[:18],upper_and_squares=table[18],
              active_hist=table[19],sum_hist_127plus=table[20],masks=masks,
              probe_sha=hashlib.sha256(json.dumps(sorted(read.items())).encode()).hexdigest())
    return read,info


def main(name):
    t=time.perf_counter()
    small=[]
    for p,g in ((251,6),(509,2),(1009,11),(2039,7)):
        if len({pow(g,i,p) for i in range(p-1)})!=p-1:
            continue
        for n in (6,7,9):
            sizes=[2,3,n-2,n-1]
            trial=naive(p,g,n,sizes)
            if trial is None:
                continue
            got,info=run(name,p,g,n,sizes,trial,n*(p+1))
            assert trial==got
            small.append([p,g,n,len(got)])
    print('full tiny cycles',small,flush=True)
    assert len(small)>=2
    powers=full_order(P,G)
    rng=random.Random(695)
    probes=[S]+[rng.randrange(1,P) for _ in range(999)]
    print('start',powers,flush=True)
    got,info=run(name,P,G,83,SIZES,probes,830000)
    assert sum(got[S])==6
    info.update(tiny=small,powers=powers,seconds=time.perf_counter()-t)
    save(name,info)
    truth=json.loads((OUT/'uniform.json').read_text())
    assert not truth['cap']
    assert got=={S:truth['obs'], **{x:v for x,*v in truth['terminal_counts']}}
    print(info['runtime'],info['cell_and_joint'],info['upper_and_squares'],flush=True)


if __name__=='__main__':
    main(sys.argv[1])
