"""Last-departure depth, Batch 27. Run with python3 -B."""
import csv, hashlib, itertools, json, math, random, statistics, sys, time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W559'
sys.path.insert(0,str(ROOT/'scripts/work/W533'))
import draws
from model import BODY_NAMES, packet_shape
from samples import EulerSampler
import corpus


def seed(arm, case):
    return int.from_bytes(hashlib.sha256(f'W559|{arm}|{case}'.encode()).digest(),'big')


def rng(arm, case):
    return random.Random(seed(arm, case))


def eyes():
    data = corpus.load()
    rows = []
    wire = []
    for short in BODY_NAMES:
        name = ('east' if short[0]=='E' else 'west') + short[-1]
        m = data[name]
        r = m['rows']
        assert corpus.triangles(r) == m['trigrams']
        # Reconstruct each pair as successive groups consuming 2/1 then 1/2.
        physical = {(g['row'],g['col']):g['orientation'] for g in m['glyphs']}
        assert len(physical)==len(m['glyphs'])==sum(map(len,r))
        vals = []
        for j in range(0,len(r),2):
            a,b = [[physical.pop((k,c)) for c in range(len(r[k]))] for k in (j,j+1)]
            for c in range(0,max(len(a),len(b)),3):
                for kind,d in [('up',a[c:c+2]+b[c:c+1]),('down',b[c+1:c+3][::-1]+a[c+2:c+3])]:
                    if not d:
                        continue
                    assert len(d)==3
                    s = ''.join(map(str,d))
                    rows.append([name,str(len(vals)),str(j//2),kind,s,str(int(s,5))])
                    vals.append(int(s,5))
        assert not physical and vals==m['values']==[x['value'] for x in m['trigrams']]
        wire.append(vals[1:])
    with (ROOT/'data/derived/trigrams.csv').open() as fp:
        assert sorted(list(csv.reader(fp))[1:])==sorted(rows)
    alphabet = sorted(set(itertools.chain.from_iterable(wire)))
    ranked = [[alphabet.index(x) for x in b] for b in wire]
    packet_shape(ranked)
    return ranked


def distances(parent, root):
    child = defaultdict(list)
    for u,v in parent.items():
        child[v].append(u)
    d = {root:0}
    queue = [root]
    for v in queue:
        for u in child[v]:
            d[u] = d[v]+1
            queue.append(u)
    return d


def score(x):
    p = dict(zip(x,x[1:]))
    p.pop(x[-1],None)
    d = distances(p,x[-1])
    assert len(d)==len(p)+1
    # Independent first discoveries from the right, then pointer walks.
    q = {x[-1]:None}
    for i in range(len(x)-2,-1,-1):
        q.setdefault(x[i], x[i+1])
    check = {}
    for u in q:
        v,n = u,0
        while q[v] is not None:
            v,n = q[v],n+1
            assert n<len(q)
        check[u] = n
    assert check==d
    return sum(d.values()),len(p)


def exhaustive(x):
    pairs = Counter(zip(x,x[1:]))
    trails = Counter()
    def visit(path):
        if len(path)==len(x):
            assert path[-1]==x[-1]
            trails[score(path)[0]]+=1
            return
        for e in pairs:
            if e[0]==path[-1] and pairs[e]:
                pairs[e]-=1
                visit(path+[e[1]])
                pairs[e]+=1
    visit([x[0]])
    trees = Counter()
    keys = sorted(set(x)-{x[-1]})
    for ys in itertools.product(*[[v for u,v in zip(x,x[1:]) if u==k] for k in keys]):
        d = distances(dict(zip(keys,ys)),x[-1])
        if len(d)==len(keys)+1:
            trees[sum(d.values())]+=1
    assert all(trails[k]*sum(trees.values())==trees[k]*sum(trails.values()) for k in trails|trees)
    return trails,trees


def tiny():
    rows = []
    for i,s in enumerate(['0123','0120102','01020120','01203102310','012013021032','012031204102341']):
        x = list(map(int,s))
        a,b = exhaustive(x)
        mu = statistics.mean(a.elements())
        sd = statistics.pstdev(a.elements())
        sample = EulerSampler(x)
        g = rng('tiny',i)
        obs = Counter(score(sample.draw(g))[0] for _ in range(4096))
        assert not obs.keys()-a.keys()
        got = statistics.mean(obs.elements())
        assert abs(got-mu)<=6*sd/64
        rows.append(dict(walk=s,trails=a,trees=b,sampled=obs,mean=mu,observed=got))
    return rows


def controls(i,books):
    lang = ['EN','FI'][i%4//2]
    band = draws.DEVELOPMENT[i%2]
    starts = draws.samples.Starts(books[lang],band)
    parts = ['W533',seed('source',i),lang,band.start]
    g = draws.rng_for(*parts,'seeds')
    uv = [g.randrange(16) for _ in range(2)]
    for case in draws.proposals(starts,parts):
        key = [uv,case['plain'][0][0]]
        wire = draws.emit(case['plain'],key)
        if draws.samples.full(wire):
            break
    else:
        raise RuntimeError('source cap')
    packet_shape(wire)
    assert draws.audit.forward(case['plain'],key)==wire
    g = rng('select',i)
    pos,neg = [],[]
    for b in wire:
        e = EulerSampler(b[24:])
        bank = [e.draw(g) for _ in range(64)]
        pos.append(b[:24]+min(bank,key=score))
        neg.append(b[:24]+bank[0])
    return pos,neg,dict(language=lang,start=band.start,proposal=case['proposal'],key=key,
                        digest=hashlib.sha256(bytes(itertools.chain.from_iterable(wire))).hexdigest())


def shuffle(b,g):
    z = b[1:]
    while True:
        g.shuffle(z)
        if b[0]!=z[0] and all(a!=c for a,c in zip(z,z[1:])):
            return z[23:]


def pool(row,skip=-1):
    return Fraction(sum(s for j,(s,n) in enumerate(row) if j!=skip),
                    sum(n for j,(s,n) in enumerate(row) if j!=skip))


def summarize(row,bank):
    v = pool(row)
    vals = sorted(map(pool,bank))
    rank = 1+sum(x<=v for x in vals)
    return dict(p=rank/(1+len(vals)),rank=rank,mean=statistics.mean(map(float,vals)),
                quantiles=[float(vals[int((len(vals)-1)*q)]) for q in (0,.025,.5,.975,1)])


def run(wire,arm,i,n):
    packet_shape(wire)
    x = [b[24:] for b in wire]
    obs = list(map(score,x))
    samplers = list(map(EulerSampler,x))
    g,h = rng(arm+'-Euler',i),rng(arm+'-N1',i)
    eb,nb = [],[]
    unique = [set() for _ in x]
    changed = [[] for _ in x]
    for _ in range(n):
        ys = [e.draw(g) for e in samplers]
        eb.append(list(map(score,ys)))
        nb.append([score(shuffle(b,h)) for b in wire])
        for j,y in enumerate(ys):
            unique[j].add(bytes(y))
            changed[j].append(sum(a!=b for a,b in zip(y,x[j])))
    e,m = summarize(obs,eb),summarize(obs,nb)
    med = [statistics.median(c) for c in zip(*eb)]
    wins = sum(o<t for o,t in zip(obs,med))
    call = min(e['p'],m['p'])<=.025 and max(e['p'],m['p'])<=.05 and wins>=7
    result = dict(terms=obs,score=float(pool(obs)),Euler=e,N1=m,wins=wins,call=call)
    if arm=='eyes':
        panels = {}
        for j,name in enumerate(BODY_NAMES):
            s,k = obs[j]
            a = [r[j][0] for r in eb]
            assert all(r[j][1]==k for r in eb)
            omit = pool(obs,j)
            panels[name] = dict(length=len(x[j]),total=s,vertices=k,median=med[j][0],
                distinct=len(unique[j]),changed=[min(changed[j]),statistics.mean(changed[j]),max(changed[j])],
                depths=len(set(a)),span=[min(a),max(a)],lower=sum(t<=s for t in a),
                omit=[float(omit)]+[float(statistics.median(pool(r,j) for r in bank)) for bank in (eb,nb)])
        result['panels']=panels
        # Audit pooled ranks and median signs with cross products only.
        for bank,res in [(eb,e),(nb,m)]:
            for skip in range(-1,9):
                def pair(r):
                    t = [p for k,p in enumerate(r) if k!=skip]
                    return tuple(map(sum,zip(*t)))
                u,v = pair(obs)
                diffs = [s*v-u*k for s,k in map(pair,bank)]
                if skip<0:
                    assert 1+sum(d<=0 for d in diffs)==res['rank']
                else:
                    z = panels[BODY_NAMES[skip]]['omit']
                    delta = z[1 if bank is eb else 2]-z[0]
                    assert (delta>0)-(delta<0)==(statistics.median(diffs)>0)-(statistics.median(diffs)<0)
    return result


def main():
    start = time.monotonic()
    mode = sys.argv[1]
    if mode=='controls':
        result = dict(tiny=tiny(),cases=[])
        books = draws.samples.load_books()
        assert books==draws.samples.audit_books()
        for i in range(24):
            pos,neg,meta = controls(i,books)
            for name,w in [('positive',pos),('negative',neg)]:
                meta[name]=run(w,name,i,199)
            result['cases'].append(meta)
            print(i,meta['positive']['call'],meta['negative']['call'],flush=True)
        assert len({c['digest'] for c in result['cases']})==24
        result['calls']=[sum(c[k]['call'] for c in result['cases']) for k in ('positive','negative')]
        print(result['calls'])
    else:
        assert mode=='eyes'
        result = run(eyes(),'eyes',0,999)
        print(result)
    result['seconds'] = time.monotonic()-start
    (OUT/(mode+'.json')).write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    main()
