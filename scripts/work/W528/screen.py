"""Run from repository root with -B. No corpus regeneration."""
import csv
import hashlib
import importlib.util
import json
import random
import statistics
import sys
import time
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, 'scripts/work/W507')
from sample import checked, L, reg
sys.path.pop(0)
spec = importlib.util.spec_from_file_location('physical', 'scripts/corpus.py')
physical = importlib.util.module_from_spec(spec)
spec.loader.exec_module(physical)
OUT = Path('results/work/W528')
N = 1999


def rng(arm, case=0):
    return random.Random(int(hashlib.sha256(f'W528|{arm}|{case}'.encode()).hexdigest(), 16))


def eyes():
    j = Path('data/derived/messages.json')
    c = j.with_name('trigrams.csv')
    data = json.loads(j.read_text())['messages']
    with c.open() as f:
        it = iter(list(csv.DictReader(f)))
    bodies = []
    assert physical.NAMES == reg['panel_order']
    for name, length in zip(physical.NAMES, L, strict=True):
        m = data[name]
        rows = m['rows']
        assert physical.triangles(rows) == m['trigrams']
        values = []
        for i, t in enumerate(m['trigrams']):
            record = next(it)
            r = 2*int(record['row_pair'])
            k = 3*sum(x['row_pair']==r//2 for x in m['trigrams'][:i])//2
            # Every previous complete pair of triangles consumes three columns.
            k = k//3*3
            a,b = rows[r:r+2]
            digits = a[k:k+2]+b[k:k+1] if record['type']=='up' else b[k+1:k+3][::-1]+a[k+2:k+3]
            s = ''.join(map(str,digits))
            assert (record['message'],int(record['index']),record['type'],r//2)==(name,i,t['type'],t['row_pair'])
            assert len(s)==3 and s==record['digits_base5'] and digits==t['digits']
            assert int(s,5)==int(record['value'])==t['value']
            values.append(int(s,5))
        assert values==m['values'] and len(values)==length+1 and values[1]==66
        bodies.append(values[1:])
    assert next(it,None) is None
    alphabet = sorted(set(sum(bodies,[])))
    assert len(alphabet)==83
    return [''.join(chr(alphabet.index(x)) for x in row[24:]) for row in bodies]


def rename(rows,g):
    return [s.translate(dict(enumerate(g.sample(range(83),83)))) for s in rows]


def motif(arm,case):
    g = rng(arm,case)
    word = ''.join(map(chr,g.sample(range(83),8)))
    p = g.randrange(8)
    rows = []
    for n in L:
        rows.append((word*20)[p+24:p+n])
        p = (p+n)%8
    return rename(rows,g) if arm=='recoded' else rows


@lru_cache(maxsize=16384)
def phrases(s):
    return checked(s)[1]


def loss(a,b):
    return phrases(a)+phrases(b)-phrases(a+b)


def interiors(rows,w=32):
    return [[loss(s[i-w:i],s[i:i+w]) for i in range(w,len(s)-w+1)] for s in rows]


def joins(rows,w=32):
    return [loss(a[-w:],b[:w]) for a,b in zip(rows,rows[1:])]


def holm(p):
    adjusted = [0]*len(p)
    high = 0
    for i,k in enumerate(sorted(range(len(p)),key=p.__getitem__)):
        high = max(high,min(1,(len(p)-i)*p[k]))
        adjusted[k] = high
    return adjusted


def screen(rows,arm,case):
    renamed = rename(rows,rng(arm+'-rename',case))
    bank = interiors(rows)
    assert bank==interiors(renamed)
    scores = [joins(rows),joins(renamed)]
    med = list(map(statistics.median,bank))
    wins = [sum(x<m for x,m in zip(v,med)) for v in scores]
    totals = []
    for side,subset in zip(['left','right'],[bank[:-1],bank[1:]]):
        g = rng(arm+'-'+side,case)
        totals.append([sum(g.choice(row) for row in subset) for _ in range(N)])
    raw = [(1+sum(x<=sum(v) for x in draws))/(N+1) for v in scores for draws in totals]
    adj = holm(raw)
    result = dict(scores=scores,wins=wins,p=raw,holm=adj,hit=max(adj[:2])<=.05 and wins[0]>=6)
    if arm=='eye':
        result.update(bank=bank,medians=med,draws=totals)
    return result


def save(name,result,t):
    result['seconds'] = time.perf_counter()-t
    (OUT/(name+'.json')).write_text(json.dumps(result,separators=(',',':'))+'\n')
    print(name,result['seconds'])


if __name__=='__main__':
    start = time.perf_counter()
    controls = {}
    for arm in ['recoded','continuous']:
        controls[arm] = [screen(motif(arm,i),arm,i) for i in range(24)]
        print(arm,sum(r['hit'] for r in controls[arm]),controls[arm][0])
    save('controls',controls,start)
    start = time.perf_counter()
    result = screen(eyes(),'eye',0)
    save('eye',result,start)
    print({k:v for k,v in result.items() if k not in ('bank','draws')})
