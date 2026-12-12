"""Count accepted periodic images over the same universal mixture grid."""
from time import perf_counter
from math import prod
import subprocess
import json
import sys

joint = sys.argv[1:]==["joint"]
from mix import inputs, t, ns, books


def stream():
    m = iter(inputs())
    for _ in range(13):
        yield next(m)
    for i in range(16):
        rd = t.rng('Joint' if joint else 'Period',i)
        a,b,d,e,s = rd.choices(range(1,83),k=5)
        yield [a,b,d,e,s]
        f = rd.choices(range(83),k=33)
        text = books[i%2]
        g = rd.choices(range(83),k=4) if joint else [0]*4
        for j,n in enumerate(ns):
            pos = rd.randrange(len(text)-500)
            p,c = [],[]
            for k in range(n):
                y = s*a*(c[k-4] if k>=4 else 24)+s*b*(c[k-33] if k>=33 else 24)
                y += d*(p[k-4] if k>=4 else 24)+e*(p[k-33] if k>=33 else 24)+f[k%33]+g[k%4]
                while True:
                    z = text[pos]
                    pos += 1
                    w = ((y+z)*pow(s,-1,83))%83
                    if w!=(c[-1] if c else 66):
                        break
                c.append(w)
                p.append(z)
            if j==4:
                ref = p[66:]
            assert t.base558.legal(c)
            yield c
        yield ref
    yield from m


start = perf_counter()
data = '\n'.join(' '.join(map(str,row)) for row in stream())+'\n'
out = subprocess.check_output(['generated/work_W564/'+('joint' if joint else 'period')],input=data,text=True)
detail,again = [list(map(int,row.split())) for row in out.splitlines()]
base = json.loads((t.DEST/'relax.json').read_text())
assert len(again)==110 and prod(again[:69])==base['combinations'] and again[74:]==base['periods']
assert len(detail) in [3,59]
result = dict(fixed=detail[:2],free=prod(detail[2:]),seconds=perf_counter()-start)
if joint:
    del result['free']
print(result)
(t.DEST/('joint.json' if joint else 'period.json')).write_text(json.dumps(result)+'\n')
