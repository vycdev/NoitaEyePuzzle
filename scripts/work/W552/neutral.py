"""Uniform no-adjacent-repeat nulls, with and without the exact literal tree."""
import json
import hashlib
import time
from functools import lru_cache
from statistics import median
from test_screen import L, LANG, OUT, D, c, eye, forks, layers, model, evaluate, holm

N = 8192
MODELS = {lang:model(lang) for lang in LANG}


@lru_cache(maxsize=256)
def allowed(blocked):
    return [x for x in range(83) if x not in blocked]


def packet(r,tree):
    wires = []
    for j,n in enumerate(L):
        prev = {i:D[i,j] for i in range(j)} if tree else {}
        k = max(prev.values(),default=1)
        w = wires[max(prev,key=prev.get)][:k] if prev else [66]
        while len(w)<n:
            banned = {w[-1]}
            if len(w)==k:
                banned.update(wires[i][k] for i,d in prev.items() if d==k)
            rank = r.randrange(83-len(banned))
            x = rank
            for b in sorted(banned):
                x += b<=x
            assert x==allowed(frozenset(banned))[rank]
            w.append(x)
        wires.append(w)
    if tree:
        assert forks(wires)==36
    return wires


def metrics(w):
    rows = list(map(c.bins,w))
    assert rows==list(map(layers,w))
    means = [sum(x/n for x,n in zip(col,L))/9 for col in zip(*rows)]
    d = sum(len(set(x)) for x in w)
    assert sum(map(sum,rows))==d
    return means+[d]+[evaluate(m,l,rows)[0] for l,m in MODELS.items()]


def main():
    before = time.perf_counter()
    target = metrics(eye())
    out = {'target':target}
    tails = {}
    for arm in ['independent','literal']:
        h = hashlib.sha256()
        samples = []
        for i in range(20000):
            w = packet(c.rng('20261203552-W552-'+arm,i),arm=='literal')
            blob = b''.join(map(bytes,w))
            h.update(blob)
            if len(set(blob))==83:
                samples.append(metrics(w))
            if len(samples)==N:
                break
        assert len(samples)==N
        cells = {}
        for label,values,x in zip(['one','two','three','four','fiveplus','distinct','EN','FI'],zip(*samples),target):
            vals = sorted(values)
            lo,hi = sum(v<=x for v in vals),sum(v>=x for v in vals)
            p = min(1,2*(1+min(lo,hi))/(N+1))
            tails[arm+'-'+label] = p
            cells[label] = dict(le=lo,ge=hi,p=p,summary=[vals[204],median(vals),vals[7987]])
            if label in MODELS:
                cells[label]['calls'] = sum(v>MODELS[label][label]['cut'] for v in vals)
        out[arm] = dict(attempts=i+1,sha256=h.hexdigest(),cells=cells)
        print(arm,i+1,cells,flush=True)
    out.update(adjusted=holm(tails),seconds=time.perf_counter()-before)
    (OUT/'neutral.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
