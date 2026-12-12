"""Motif controls with and without a change of inventory."""
from itertools import product
from statistics import mean
import time
from margins import inspect
from replay import lengths, rebuild, parse
from screen import rng, save, loss


def packets(mode,j,i):
    arm = f'F-{mode}-{j}'
    g = rng(arm,i)
    base = g.sample(range(83),8)
    start = g.randrange(8)
    rows = []
    for n in lengths:
        p = start if mode=='continuous' else g.randrange(8)
        word = base
        if mode=='same':
            word = g.sample(base,8)
        elif mode=='new':
            word = g.sample(range(83),8)
        s = bytearray()
        for k in range(n):
            x = word[(p+k)%8]
            if g.random()<j/4 or (s and s[-1]==x):
                x = g.randrange(83)
                while s and x==s[-1]:
                    x = g.randrange(83)
            s.append(x)
        rows.append(bytes(s[24:]))
        start = (start+n)%8
    return arm,rows


def support(rows):
    return [mean(len(set(s)) for s in rows),mean(len(set(zip(s,s[1:]))) for s in rows),
            len(set(b''.join(rows)))]


if __name__=='__main__':
    t = time.perf_counter()
    out = {'eye':support(rebuild())}
    def cycle(p):
        return (bytes(range(8))*5)[p:p+32]
    phases = []
    for a,b in product(range(8),repeat=2):
        x,y = cycle(a),cycle(b)
        v = parse(x)+parse(y)-parse(x+y)
        assert v==loss(x.decode(),y.decode())
        phases.append(v)
    out['phase_losses'] = phases
    print(out)
    for mode in ['continuous','phase','same','new']:
        for j in range(5):
            records = []
            for i in range(24):
                arm,rows = packets(mode,j,i)
                _,hit,p = inspect(rows,arm,i)
                records.append([hit,p,support(rows)])
            out[arm] = records
            print(arm,sum(r[0] for r in records),list(map(mean,zip(*(r[2] for r in records)))))
    save('power',out,t)
