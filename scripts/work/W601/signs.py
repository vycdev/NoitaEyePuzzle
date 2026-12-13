"""Run from repo root with python3 -B scripts/work/W601/signs.py"""
import hashlib, importlib.util, itertools, json, random, time
from collections import Counter
from pathlib import Path
spec = importlib.util.spec_from_file_location('w596_screen','scripts/work/W596/screen.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)

OUT = Path('results/work/W601')
A = ['BRING THE TREASURE HERE','SEEK THE END']
B = ['TELEPORT','CONVERGE THE EDGES']
C = ['YOUR REWARD','NOT A MIMIC']
R = ['REFRESHIMG']
WORDS = list(dict.fromkeys(' '.join(A+B+C+R).split()))


def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W601|{arm}|{i}'.encode()).digest(),'big'))


def null(xs,i):
    r = rng('N',i)
    ys = []
    for x in xs:
        z = list(x[1:])
        while True:
            r.shuffle(z)
            y = (66,*z)
            if base.legal(y):
                assert sorted(y)==sorted(x)
                ys.append(y)
                break
    return ys


def wordmap(i):
    r = rng('text',i)
    d = {}
    for w in WORDS:
        z = list(w)
        r.shuffle(z)
        d[w] = ''.join(z)
    return d


def menu(d=None,diag=False):
    for order in ['ABC','ARBC']:
        for a,b,c,j in itertools.product(range(2),repeat=4):
            words = dict(A=A[a],B=B[b],C=C[c],R=R[0])
            pieces = {k:''.join(d[w] for w in s.split()) if d else s.replace(' ','')
                      for k,s in words.items()}
            for perm in itertools.permutations(order):
                p = ''.join(perm)
                if (order==p)==diag:
                    continue
                t, spans = '', []
                for letter in p:
                    if t and j:
                        t+='#'
                    start = len(t)
                    t+=pieces[letter]
                    spans.append((start,len(t)))
                flagged = '#'.join(base.tokens(z,False) for z in t.split('#'))
                yield f'{p}-{a}{b}{c}{j}',flagged,spans


def first(t,y):
    # All pair constraints in earliest-right, earliest-left order.
    return next(([i,j,t[i]+t[j],y[i],y[j]] for j in range(len(t)) for i in range(j)
                 if (t[i]==t[j])!=(y[i]==y[j])),None)


def placements(xs,n):
    for p,x in enumerate(xs):
        for i in range(1,len(x)-n+1):
            yield p,i,x[i:i+n]


def scan(xs,key,t,spans):
    m = spans[-1][0]
    ref = base.code(t)
    best, hits, train, cross, local, n = None, [], [], [], 0, 0
    for p,i,x in placements(xs,len(t)):
        n+=1
        loc = [base.names[p],i]
        obs = base.code(x)
        l = next((k for k in range(len(t)) if ref[k]!=obs[k]),len(t))
        if l>=m:
            train.append(loc)
        if l==len(t):
            hits.append(loc)
        elif best is None or l>best[0]:
            best = [l,loc,first(t,x)]
        if all(base.code(x[a:b])==base.code(t[a:b]) for a,b in spans):
            local+=1
            if l<len(t):
                cross.append([loc,first(t,x)])
    return dict(id=key,text=t,spans=spans,starts=n,train=train,hits=hits,local=local,
                cross=cross,best=best,bound=[i for i in range(m,len(t)) if t[i] in t[:m]])


class PairIndex:
    """Index equal rank pairs by lag and test remaining inequalities explicitly."""
    def __init__(self,xs):
        self.xs = xs
        self.lags = {}

    def starts(self,t,n):
        req = [(i,j-i) for j in range(len(t)) for i in range(j) if t[i]==t[j]]
        if not req:
            return [(base.names[p],i) for p,i,y in placements(self.xs,n) if base.pairs_ok(t,y)]
        a,h = req[0]
        if h not in self.lags:
            self.lags[h] = [(p,k) for p,x in enumerate(self.xs) for k in range(1,len(x)-h)
                            if x[k]==x[k+h]]
        out = []
        for p,k in self.lags[h]:
            i = k-a
            x = self.xs[p]
            if i>=1 and i+n<=len(x) and all(x[i+j]==x[i+j+delta] for j,delta in req[1:]):
                if base.pairs_ok(t,x[i:i+len(t)]):
                    out.append([base.names[p],i])
        return out


def checks(xs,patterns):
    log = []
    for z in range(32):
        key,t,spans = patterns[z]
        r = rng('plant',z+1)
        p = z%9
        y = list(xs[p])
        i = [1,len(y)-len(t),r.randrange(2,len(y)-len(t))][z%3]
        excluded = {y[i-1],*y[i+len(t):i+len(t)+1]}
        ranks = r.sample(sorted(set(range(83))-excluded),len(set(t))+1)
        mp = dict(zip(dict.fromkeys(t),ranks))
        y[i:i+len(t)] = [mp[c] for c in t]
        m = spans[-1][0]
        c = next(c for c in t[m:] if c in t[:m])
        for bad in (False,True):
            if bad:
                y[i+m:i+len(t)] = [ranks[-1] if u==c else mp[u] for u in t[m:]]
            assert base.legal(y)
            loc = [base.names[0],i]
            row = scan([y],key,t,spans)
            assert loc in row['train'] and (loc in row['hits'])!=bad
            assert (loc in PairIndex([y]).starts(t,len(t)))!=bad
            assert (loc in [w[0] for w in row['cross']])==bad
        log.append([key,base.names[p],i,c])
    return log


def controls(xs):
    rows = []
    eye = PairIndex(xs)
    for i in range(1,1000):
        row = []
        for ind,d in [(PairIndex(null(xs,i)),None),(eye,wordmap(i))]:
            counts = [0]*4
            for key,t,spans in menu(d):
                j = 2*int('R' in key)
                n = len(t)
                counts[j]+=len(ind.starts(t[:spans[-1][0]],n))
                counts[j+1]+=len(ind.starts(t,n))
            row.extend(counts)
        rows.append(row)
    return rows


if __name__=='__main__':
    start = time.monotonic()
    xs = base.inputs()
    patterns = list(menu())
    log = checks(xs,patterns)
    ind = PairIndex(xs)
    rows = []
    for key,t,spans in patterns+list(menu(diag=True)):
        row = scan(xs,key,t,spans)
        assert row['hits']==ind.starts(t,len(t))
        assert row['train']==ind.starts(t[:spans[-1][0]],len(t))
        rows.append(row)
    assert len(rows)==480
    print('plants, screen, diagnostic',time.monotonic()-start,flush=True)
    (OUT/'primary.json').write_text(json.dumps(dict(plants=log,rows=rows[:32])))
    (OUT/'orders.json').write_text(json.dumps(rows[32:],separators=(',',':')))
    draws = controls(xs)
    print('total',time.monotonic()-start)
    (OUT/'controls.json').write_text(json.dumps(draws))
    for j in range(8):
        print(j,Counter(x[j] for x in draws))
