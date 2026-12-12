"""Run from repository root with python3 -B. No writes by imported modules."""
import csv
import hashlib
import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path
from statistics import median

sys.path.extend(['scripts/work/W534','scripts'])
import composite as c
import corpus
from five_means import evaluate
from screen import D, LANG, REG

OUT = Path('results/work/W552')
OLD = Path('results/work/W534')
L = c.L
ARMS = c.TYPES
N = 1024


def model(lang):
    return json.loads((OLD/f'composite-{lang}-model.json').read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def eye():
    data = corpus.load()
    raw = []
    with open('data/derived/trigrams.csv') as f:
        reader = csv.reader(f)
        next(reader)
        for name in corpus.NAMES:
            msg = data[name]
            triangles = corpus.triangles(msg['rows'])
            assert triangles == msg['trigrams']
            values = []
            for t in triangles:
                key,i,p,typ,digits,v = next(reader)
                assert [key,int(i),int(p),typ] == [name,t['index'],t['row_pair'],t['type']]
                assert list(map(int,digits)) == t['digits']
                assert int(v)==int(digits,5)==t['value']
                values.append(int(v))
            assert values == msg['values']
            raw.append(values)
        assert next(reader,None) is None
    wires = [x[1:] for x in raw]
    assert list(map(len,wires))==L and len(set(sum(wires,[])))==83
    assert all(w[0]==66 and all(a!=b for a,b in zip(w,w[1:])) for w in wires)
    assert forks(wires)==36
    return wires


def forks(w):
    return sum(w[i][:k]==w[j][:k] and w[i][k]!=w[j][k] for (i,j),k in D.items())


def layers(w):
    visited = [set() for _ in range(5)]
    for x in w:
        for layer in visited:
            if x not in layer:
                layer.add(x)
                break
    sizes = list(map(len,visited))+[0]
    return tuple(a-b for a,b in zip(sizes,sizes[1:]))


def covariance(p):
    # Exact inverse on the exported binary floats, row elimination.
    a = [[Fraction(x) for x in row]+[Fraction(i==j) for j in range(5)]
         for i,row in enumerate(p)]
    for i in range(5):
        a[i] = [x/a[i][i] for x in a[i]]
        for j in range(5):
            if j!=i:
                a[j] = [x-a[j][i]*y for x,y in zip(a[j],a[i])]
    return [list(map(float,row[5:])) for row in a]


def chol(a):
    t = [[0.]*5 for _ in a]
    for i in range(5):
        for j in range(i+1):
            assert abs(a[i][j]-a[j][i])<1e-14
            v = a[i][j]-sum(x*y for x,y in zip(t[i],t[j]))
            t[i][j] = math.sqrt(v) if i==j else v/t[j][j]
    return t


def solve(t,d):
    y = []
    for row,x in zip(t,d):
        y.append((x-sum(a*b for a,b in zip(row,y)))/row[len(y)])
    return sum(x*x for x in y)


class Check:
    def __init__(self,lang):
        self.lang = lang
        self.m = model(lang)
        assert self.m['lengths']==L and tuple(self.m['arms'])==ARMS
        self.params = self.m[lang]
        self.err = 0.
        self.factors = {}
        for arm in ARMS:
            p = self.params[arm]
            t = chol(covariance(p['precision']))
            ld = 2*sum(math.log(t[i][i]) for i in range(5))
            self.factors[arm] = t,ld
            self.compare(ld,p['logdet'])

    def compare(self,a,b):
        self.err = max(self.err,abs(a-b))
        assert abs(a-b)<1e-7

    def score(self,rows,other,means):
        assert rows==other
        score,call = evaluate(self.m,self.lang,rows)
        replay = [float(sum(Fraction(x,n) for x,n in zip(col,L))/9) for col in zip(*other)]
        q,qr,g = {},{},[]
        for arm in ARMS:
            p = self.params[arm]
            t,ld = self.factors[arm]
            d = [x-y for x,y in zip(means,p['mu'])]
            q[arm] = sum(x*sum(y*z for y,z in zip(d,row)) for x,row in zip(d,p['precision']))
            qr[arm] = solve(t,[x-y for x,y in zip(replay,p['mu'])])
            self.compare(q[arm],qr[arm])
            g.append(-.5*(qr[arm]+ld))
        s = g[0]-max(g[1:])
        self.compare(s,score)
        assert call==(s>self.params['cut'])
        return dict(S=score,call=call,Q=q,replayS=s,replayQ=qr)


def holm(tails):
    high = 0
    out = {}
    for i,k in enumerate(sorted(tails,key=tails.get)):
        high = max(high,tails[k]*(len(tails)-i))
        out[k] = min(1.,high)
    return out


def bounds(xs):
    return [min(xs),median(xs),sorted(xs)[math.ceil(.95*len(xs))-1],max(xs)]


def assess(sample,target,arm):
    result = {}
    for k in ('S','Q'):
        def value(x,key):
            return x[key] if k=='S' else x[key][arm]
        xs = [value(x,k) for x in sample]
        flags = [x>=value(target,k) for x in xs]
        assert flags==[value(x,'replay'+k)>=value(target,'replay'+k) for x in sample]
        result[k] = dict(bounds=bounds(xs),ge=sum(flags),tail=(1+sum(flags))/(1+len(xs)))
    return result


def cell(lang,arm,check):
    tag = f'{lang}-20261203552-W552-{arm}'
    texts,par = c.parameters(lang)
    chapters,freq = c.read_book(lang)
    assert chapters==texts and par[0]==freq
    rows = []
    original = c.features
    def capture(wires):
        rows.append(list(map(c.bins,wires)))
        return original(wires)
    c.features = capture
    try:
        values,info = c.sample(tag,texts[14:],par,N,False)
    finally:
        c.features = original
    rule = {'apportioned':c.seats,'matched':lambda w,p,abc:c.allocate(w,'ranked',p,abc,None)}.get(arm)
    h = hashlib.sha256()
    scores = []
    matches = c.Counter()
    for i in range(info['attempts']):
        blob = c.draw(tag,i,chapters[14:],freq,par[1],rule)
        h.update(blob)
        if all(x in blob for x in range(83)):
            w = []
            for n in L:
                w.append(blob[:n])
                blob = blob[n:]
            assert not blob
            matches[forks(w)] += 1
            j = len(scores)
            scores.append(check.score(rows[j],list(map(layers,w)),values[0][j]))
    assert len(scores)==N and h.hexdigest()==info['sha256']
    info.update(calls=sum(x['call'] for x in scores),fork_matches=matches,
                min_cut_gap=min(abs(x['S']-check.params['cut']) for x in scores),
                distinct=bounds([sum(map(sum,r)) for r in rows]),
                means=[bounds(x) for x in zip(*values[0])])
    print(tag,info['calls'],info['fork_matches'],flush=True)
    return info,scores


def main():
    start = time.perf_counter()
    files = [REG,Path('data/derived/messages.json'),Path('data/derived/trigrams.csv')]
    for lang in LANG:
        files.extend([OLD/f'composite-{lang}-model.json',Path('data/reference_texts/kalevala_'+LANG[lang]+'.txt')])
    result = dict(python=sys.version,inputs={str(f):digest(f) for f in files})
    cells = result['cells'] = {}
    refs = {}
    for lang in LANG:
        check = Check(lang)
        for arm in ARMS:
            k = lang+'-'+arm
            cells[k],refs[k] = cell(lang,arm,check)
            assert cells[k]['calls']>=800 if arm=='scaled' else cells[k]['calls']<=55
        result[lang] = dict(max_error=check.err,cut=check.params['cut'])
    w = eye()
    rows = list(map(c.bins,w))
    mu = [sum(x/n for x,n in zip(col,L))/9 for col in zip(*rows)]
    result.update(rows=rows,means=mu)
    support,rival = {},{}
    for lang in LANG:
        check = Check(lang)
        target = check.score(rows,list(map(layers,w)),mu)
        result[lang].update(eye=target,eye_error=check.err)
        for arm in ARMS:
            k = lang+'-'+arm
            stats = assess(refs[k],target,arm)
            cells[k].update(stats)
            support[k] = stats['Q']['tail']
            if arm!='scaled':
                rival[k] = stats['S']['tail']
    result.update(q_holm=holm(support),s_holm=holm(rival),seconds=time.perf_counter()-start)
    result['signal'] = all(result[l]['eye']['call'] and support[l+'-scaled']>.05 for l in LANG) and max(holm(rival).values())<=.05
    (OUT/'primary.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(result['signal'],result['seconds'])


if __name__=='__main__':
    main()
