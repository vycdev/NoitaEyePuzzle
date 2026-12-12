"""Generate one legal affine control for each law and collect only universal counts."""
from itertools import combinations
from time import perf_counter
import subprocess
import json
import trial as t

skips = []
pairs = list(combinations(range(1,41),2))


def samples():
    for x in t.base558.packet()[2]:
        yield [len(x), *x]
    texts = list(t.base558.verse())
    for i,(mode,a,b) in enumerate(t.M):
        for j,(s,l) in enumerate(pairs):
            rd = t.rng('Affine',780*i+j)
            text = texts[(i+j)%2]
            u = rd.randrange(1,83)
            v = rd.randrange(83)
            inv = pow(u,-1,83)
            for _ in range(10000):
                k = rd.randrange(len(text)-134)
                p = text[k:k+135]
                hist = rd.choices(range(83),k=l)
                c = []
                for idx,z in enumerate(p):
                    h = c if mode=='C' else p
                    m = a*(hist[idx-s] if idx<s else h[idx-s])+b*(hist[idx-l] if idx<l else h[idx-l])
                    w = ((z-v)*inv+m if mode=='C' else (z+m-v)*inv)%83
                    if w==(c[-1] if c else 66):
                        break
                    c.append(w)
                if len(c)==135:
                    break
            if len(c)<135:
                assert mode=='P'
                p,c = [],[]
                for k,z in enumerate(text):
                    h = hist+p
                    w = ((z+a*h[-s]+b*h[-l]-v)*inv)%83
                    if w!=(c[-1] if c else 66):
                        p.append(z)
                        c.append(w)
                    if len(c)==135:
                        break
                skips.append([i,s,l,k+1-135])
            assert len(c)==135 and t.base558.legal(c), (i,j,s,l,mode,a,b,len(c),len(text))
            yield [u,v,len(c),*c]


start = perf_counter()
data = '\n'.join(' '.join(map(str,row)) for row in samples())+'\n'
print('plants',skips,perf_counter()-start,flush=True)
lines = subprocess.check_output(['generated/work_W564/affine'],input=data,text=True).splitlines()
assert len(lines)==8
rows = []
for rule,line in zip(t.M,lines):
    val = list(map(int,line.split()))
    assert len(val)==1560
    byregion = [val[::2],val[1::2]]
    sums = [[sum(col),sum(x>0 for x in col),col[pairs.index(t.D)]] for col in byregion]
    print(rule,sums)
    rows.append(byregion)
seconds = perf_counter()-start
print(seconds)
(t.DEST/'affine.json').write_text(json.dumps(dict(skips=skips,metrics=rows,seconds=seconds),separators=(',',':'))+'\n')
