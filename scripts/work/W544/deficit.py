import json
import random
import subprocess
import time
from screen import BULK, OUT, digest, eyes, write


def brute(ys,demands):
    result=[1000]*5
    for m in range(512):
        if any(m>>y[-1]&1 for y in ys):
            continue
        if any((m>>a)&(m>>b)&1 for y in ys for a,b in zip(y,y[1:])):
            continue
        for i,d in enumerate(demands):
            result[i]=min(result[i],sum(max(0,n-sum(m>>x&1 for x in y)) for n,y in zip(d,ys)))
    return result


if __name__=='__main__':
    tic=time.perf_counter()
    data=[]
    ref=[]
    for i in range(25):
        if i<24:
            rng=random.Random(int(digest(f'W544|deficit|{i}'.encode()),16))
            ys=[[rng.randrange(4) if j%2==0 else rng.randrange(4,9) for j in range(10)] for _ in range(9)]
            d=[[rng.randrange(7) for _ in ys] for a in range(5)]
            ref.append(brute(ys,d))
        else:
            ys=eyes()
            demands=json.loads((OUT/'demand.json').read_text())
            d=[[a[0] for a in v] for v in demands.values()]
            d.append(list(map(min,zip(*d))))
        data.extend([[len(y)]+y for y in ys]+d)
    wire='\n'.join(' '.join(map(str,row)) for row in data)+'\n'
    out=subprocess.check_output([BULK/'deficit'],input=wire,text=True)
    rows=[list(map(int,r.split())) for r in out.splitlines()]
    assert [r[3:] for r in rows[:-1]]==ref
    print(rows[-1],time.perf_counter()-tic)
    write('deficit',dict(order=list(demands)+['minimum'],demands=d,result=rows[-1]))
