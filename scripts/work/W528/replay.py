"""Standalone audit from rendered digits. No worker parser dependencies."""
from collections import Counter
import csv
import hashlib
from itertools import product
import json
from math import prod
from pathlib import Path
import random
import time

OUT = Path('results/work/W528')
lengths = (98,102,117,101,136,123,118,119,113)


def rebuild():
    data = json.loads(Path('data/derived/messages.json').read_text())['messages']
    with open('data/derived/trigrams.csv') as f:
        csv_rows = list(csv.reader(f))[1:]
    names = [s+str(i) for i in range(1,6) for s in ('east','west')][:9]
    series = []
    for name,n in zip(names,lengths):
        m = data[name]
        rows = m['rendered_stream'].rstrip('5').split('5')
        by_triangle = {}
        for r,line in enumerate(rows):
            for c,x in enumerate(line):
                side,k = r%2,c%3
                down = int(k+side>=2)
                pos = ((0,1,2),(2,1,0))[side][k]
                key = (r//2,2*(c//3)+down)
                by_triangle.setdefault(key,{})[pos] = x
        local = [r for r in csv_rows if r[0]==name]
        assert len(local)==len(by_triangle)==n+1
        vals = []
        for i,((r,j),d) in enumerate(sorted(by_triangle.items())):
            word = ''.join(d[k] for k in range(3))
            val = int(word,5)
            assert local[i]==[name,str(i),str(r),('up','down')[j%2],word,str(val)]
            vals.append(val)
        assert vals==m['values']
        series.append(vals[1:])
    labels = sorted(set(x for row in series for x in row))
    return [bytes(labels.index(x) for x in row[24:]) for row in series]


def parse(s):
    transitions = {}
    state = 0
    for byte in s:
        edge = state*256+byte
        state = transitions.get(edge,0)
        if state==0:
            transitions[edge] = len(transitions)+1
    return len(transitions)+bool(state)


def split(s):
    return parse(s[:32])+parse(s[32:])-parse(s)


def stream(name,i):
    return random.Random(int.from_bytes(hashlib.sha256(('W528|%s|%d'%(name,i)).encode()).digest(),'big'))


def recode(rows,g):
    return [bytes(glyphs[x] for x in s) for s in rows for glyphs in [g.sample(range(83),k=83)]]


def generate(name,i):
    g = stream(name,i)
    cycle = bytes(g.sample(range(83),k=8))
    whole = (cycle*130)[g.randint(0,7):]
    rows = [whole[sum(lengths[:j])+24:sum(lengths[:j+1])] for j in range(9)]
    return rows if name=='continuous' else recode(rows,g)


def audit(name,i,rows,expected):
    cells = [[split(s[j:j+64]) for j in range(len(s)-63)] for s in rows]
    med = [(sorted(v)[len(v)//2]+sorted(v)[(len(v)-1)//2])/2 for v in cells]
    scores = [[split(a[-32:]+b[:32]) for a,b in zip(panel,panel[1:])]
              for panel in [rows,recode(rows,stream(name+'-rename',i))]]
    wins = [sum(a<b for a,b in zip(v,med)) for v in scores]
    tails = []
    for j,d in enumerate(['left','right']):
        g = stream(name+'-'+d,i)
        samples = [sum(v[g.randrange(len(v))] for v in cells[j:j+8]) for _ in range(1999)]
        if name=='eye':
            assert samples==expected['draws'][j] and med==expected['medians'] and cells==expected['bank']
        tails.append([(2000-sum(x>sum(v) for x in samples))/2000 for v in scores])
    raw = [x for pair in zip(*tails) for x in pair]
    adj = [min(1,max(y*sum(z>=y for z in raw) for y in raw if y<=x)) for x in raw]
    assert raw==expected['p'] and adj==expected['holm']
    assert scores==expected['scores'] and wins==expected['wins']
    assert (all(x<=.05 for x in adj[:2]) and wins[0]>=6)==expected['hit']


def exact(bank,med,t):
    dist = {(0,0):1}
    for v,m in zip(bank,med):
        nxt = Counter()
        for (total,wins),count in dist.items():
            for x in v:
                nxt[total+x,wins+(x<m)] += count
        dist = nxt
    hist = Counter()
    for (x,w),n in dist.items():
        hist[x] += n
    halves = [Counter(map(sum,product(*part))) for part in (bank[:4],bank[4:])]
    check = Counter()
    for x,a in halves[0].items():
        for y,b in halves[1].items():
            check[x+y] += a*b
    assert hist==check and sum(hist.values())==prod(map(len,bank))
    size = sum(hist.values())
    return dict(n=size,counts=hist,mean=sum(x*v for x,v in hist.items())/size/8,
                lower=sum(v for x,v in hist.items() if x<=t)/size,
                upper=sum(v for x,v in hist.items() if x>=t)/size,
                six=sum(v for (x,w),v in dist.items() if w>=6)/size)


if __name__=='__main__':
    t = time.perf_counter()
    controls = json.loads((OUT/'controls.json').read_text())
    for name in ['recoded','continuous']:
        for i,r in enumerate(controls[name]):
            audit(name,i,generate(name,i),r)
    e = json.loads((OUT/'eye.json').read_text())
    audit('eye',0,rebuild(),e)
    result = {}
    for i,side in enumerate(['left','right']):
        r = exact(e['bank'][i:i+8],e['medians'][i:i+8],sum(e['scores'][0]))
        result[side] = r
        print(side,{k:v for k,v in r.items() if k!='counts'})
    result['seconds'] = time.perf_counter()-t
    print(result['seconds'])
    (OUT/'exact.json').write_text(json.dumps(result)+'\n')
