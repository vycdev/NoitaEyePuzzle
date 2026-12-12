"""W566. All commands from repository root with python3 -B."""
import csv
import hashlib
import itertools
import json
import random
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.extend(['scripts/work/W510','scripts'])
from unknown import design
from moments import parameters
from screen import L, emit, source
import corpus

OUT = Path('results/work/W566')
ATLAS = Path('results/eye_passage_context_atlas_20261029/ATLAS.json')
P = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
A = json.loads(ATLAS.read_text())['rows']
assert len(A)==18
skip = {p:set(range(24)) for p in P}
for row in A:
    for p,(a,b) in zip(row['bodies'],row['coordinates']):
        assert 0<=a<b<=L[P.index(p)]
        skip[p].update(range(a,b))
FREE = [tuple(i for i in range(n) if i not in skip[p]) for p,n in zip(P,L)]

def rng(arm,i=0):
    return random.Random(int.from_bytes(hashlib.sha256(f'W566|{arm}|{i}'.encode()).digest(),'big'))

def save(name,d):
    (OUT/(name+'.json')).write_text(json.dumps(d,indent=1,allow_nan=False)+'\n')

def legal(w):
    return w[0]==66 and all(a!=b for a,b in zip(w,w[1:]))

def eyes():
    messages=corpus.load()
    with open('data/derived/trigrams.csv') as f:
        rows=list(csv.DictReader(f))
    raw=[]
    for name,n in zip(corpus.NAMES,L):
        m=messages[name]
        strips=[list(map(int,s)) for s in m['rendered_stream'][:-1].split('5')]
        assert strips==m['rows']
        tri=corpus.triangles(strips)
        assert tri==m['trigrams']
        # Pair-major independent physical reading including incomplete tails
        digits=[]
        for u,v in zip(strips[::2],strips[1::2]):
            for x in range(0,len(u),3):
                digits.append([u[x],u[x+1],v[x]])
                if x+2<len(v):
                    digits.append([v[x+2],v[x+1],u[x+2]])
        vals=[int(''.join(map(str,d)),5) for d in digits]
        assert vals==m['values'] and len(vals)==n+1
        for t,d,r in zip(tri,digits,rows):
            assert [name,str(t['index']),str(t['row_pair']),t['type'],''.join(map(str,d)),str(t['value'])]==list(r.values())
        rows=rows[n+1:]
        raw.append(vals[1:])
    chart=sorted(set(itertools.chain(*raw)))
    assert not rows and len(chart)==83 and all(map(legal,raw))
    wires=[bytes(map(chart.index,w)) for w in raw]
    assert all(map(legal,wires))
    for row in A:
        a,b=[wires[P.index(p)][i:j] for p,(i,j) in zip(row['bodies'],row['coordinates'])]
        assert len(a)==len(b) and len(set(zip(a,b)))==len(set(a))==len(set(b))
    return wires

def synthetic(i):
    lang=['EN','FI'][i%2]
    texts,par=parameters(lang)
    r=rng('source',i)
    for k in range(10000):
        words,banks=design(r,texts[14:],'scaled',par)
        wires=[emit(r,w,b) for w,b in zip(words,banks)]
        if len(set(b''.join(wires)))==83:
            assert all(map(legal,wires))
            return wires,k+1
    raise RuntimeError('source cap')

class Panel:
    def __init__(self,w,f,low):
        self.w=w
        self.f=f
        counts=Counter(w)
        self.move=tuple(i for i in f if not low or counts[w[i]]<=3)
        self.edge=[i for i in f if i+1 in f]
        self.mark=bytes(int(counts[x]==1) for x in range(256))
        self.tries=0

    def draw(self,r):
        b=bytearray(self.w)
        v=[b[i] for i in self.move]
        for _ in range(100000):
            self.tries+=1
            r.shuffle(v)
            for i,x in zip(self.move,v):
                b[i]=x
            if legal(b):
                return bytes(b)
        raise RuntimeError('shuffle cap')

    def check(self,w):
        assert Counter(w)==Counter(self.w) and legal(w)
        assert all(w[i]==self.w[i] for i in range(len(w)) if i not in self.move)
        return self.score(w)

    def score(self,w):
        b=w.translate(self.mark)
        return sum(b[i]&b[i+1] for i in self.edge)

def runs(w,j):
    # Rebuild mask from intervals, use count on complete string
    positions=[]
    for i,x in enumerate(w):
        if i<24 or w.count(x)!=1: continue
        if not any(a<=i<b for row in A for p,(a,b) in zip(row['bodies'],row['coordinates']) if p==P[j]):
            positions.append(i)
    groups=itertools.groupby(enumerate(positions),lambda t:t[1]-t[0])
    return [[g[0][1],len(g)] for _,items in groups for g in [list(items)]]

def replay(w,j):
    lengths=[k for i,k in runs(w,j)]
    return sum(lengths)-len(lengths)

def plant(wires,i):
    pos,neg=[],[]
    r=rng('plant',i)
    for j,(w,f) in enumerate(zip(wires,FREE)):
        pan=Panel(w,f,True)
        choices=[pan.draw(r) for _ in range(65)]
        scores=[pan.check(x) for x in choices]
        assert scores==[replay(x,j) for x in choices]
        pos.append(choices[scores.index(max(scores[:64]))])
        neg.append(choices[-1])
    return pos,neg

def test(wires,tag,i,n):
    obs=[replay(w,j) for j,w in enumerate(wires)]
    out=dict(obs=obs,total=sum(obs))
    for arm in ['N','low']:
        r=rng(tag+'-'+arm,i)
        samples=[]
        info=[]
        for j,(w,f) in enumerate(zip(wires,FREE)):
            pan=Panel(w,f,arm=='low')
            assert pan.score(w)==obs[j]
            scores=[]
            for _ in range(n):
                b=pan.draw(r)
                s=pan.score(b)
                assert s==replay(b,j)
                scores.append(s)
            info.append(dict(move=len(pan.move),marks=sum(w.translate(pan.mark)),
                             tries=pan.tries,scoreSum=sum(scores)))
            samples.append(scores)
        dist=list(map(sum,zip(*samples)))
        out[arm]=dict(p=(1+sum(x>=sum(obs) for x in dist))/(1+n),
                      mean=statistics.mean(dist),sd=statistics.stdev(dist),
                      hist=dict(sorted(Counter(dist).items())),panels=info)
    out['breadth']=sum(v*n>x['scoreSum'] for v,x in zip(obs,out['N']['panels']))
    a,b=sorted(out[m]['p'] for m in ['N','low'])
    out['call']=a<=.025 and b<=.05 and out['breadth']>=5
    return out

if __name__=='__main__':
    t=time.perf_counter()
    trials=[]
    for i in range(24):
        wires,k=synthetic(i)
        pos,neg=plant(wires,i)
        d=dict(case=i,attempts=k,pos=test(pos,'pos',i,199),neg=test(neg,'neg',i,199))
        trials.append(d)
        print(i,d['pos']['total'],d['pos']['call'],d['neg']['total'],d['neg']['call'],flush=True)
    calls=[sum(d[tag]['call'] for d in trials) for tag in ('pos','neg')]
    save('controls',dict(calls=calls,trials=trials,seconds=time.perf_counter()-t,
                         inputs={lang:source(lang)[2] for lang in ['EN','FI']}))
    t=time.perf_counter()
    wires=eyes()
    report=test(wires,'eye',0,999)
    report.update(runs=[runs(w,j) for j,w in enumerate(wires)],seconds=time.perf_counter()-t)
    save('eye',report)
    print(calls,report)
