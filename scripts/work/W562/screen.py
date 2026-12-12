"""Run from repo root with python3 -B scripts/work/W562/screen.py."""
import csv, hashlib, json, random, sys, time
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations, permutations, chain
sys.path.insert(0, 'scripts')
import corpus

OUT = Path('results/work/W562')
STEM = 'KOLMISILMÄN'
ENDS = ('APURI','KOIPI','SILMÄ','SYDÄN')
LABEL = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
LENGTH = (98,102,117,101,136,123,118,119,113)

def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W562|{arm}|{i}'.encode()).digest(),'big'))

def load():
    data = corpus.load()
    by = defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for x in csv.DictReader(f):
            v = by[x['message']]
            assert int(x['index']) == len(v)
            assert int(x['digits_base5'],5) == int(x['value'])
            v.append((int(x['row_pair']), x['type'], int(x['value'])))
    assert set(by) == set(data) == set(corpus.NAMES)
    bodies = []
    for n,l in zip(corpus.NAMES,LENGTH):
        m = data[n]
        t = corpus.triangles(m['rows'])
        assert t == m['trigrams']
        # Reconstruct by weaving two opposed rows, including a final up-only triangle.
        rebuilt = []
        for j in range(0,len(m['rows']),2):
            a,b = m['rows'][j:j+2]
            while a:
                rebuilt.append((j//2,'up',25*a[0]+5*a[1]+b[0]))
                if len(a)>2:
                    rebuilt.append((j//2,'down',25*b[2]+5*b[1]+a[2]))
                a,b = a[3:],b[3:]
            assert not b
        assert rebuilt == by[n]
        assert [x[2] for x in rebuilt] == m['values'] == [x['value'] for x in t]
        v = m['values'][1:]
        assert len(v)==l and v[0]==66 and all(a!=b for a,b in zip(v,v[1:]))
        bodies.append(v)
    chart = sorted(set(chain.from_iterable(bodies)))
    assert len(chart)==83
    return chart.index(66),[tuple(map(chart.index,v[1:])) for v in bodies]

def shuffled(head,w,i):
    r = rng('N1',i)
    out = []
    for v in w:
        x = list(v)
        while True:
            r.shuffle(x)
            if x[0]!=head and all(a!=b for a,b in zip(x,x[1:])):
                out.append(tuple(x))
                break
    return out

def text(i):
    r = rng('text',i)
    out = []
    for s in ENDS:
        a = list(s)
        r.shuffle(a)
        out.append(''.join(a))
    return out

def phrases(space,ends):
    return [STEM+' '*space+s for s in ends]

def tokens(s):
    return tuple((c,s[:j].count(c)%2) for j,c in enumerate(s))

def code(v):
    seen = {}
    return tuple(seen.setdefault(x,j) for j,x in enumerate(v))

def direct(w,d,space,ends,panels,ids):
    # Column-major order makes all four stems precede all four endings.
    ts = [tokens(s) for s in phrases(space,ends)]
    a,b = [],[]
    for j in range(16+space):
        for p,i in zip(panels,ids):
            a.append(ts[i][j])
            b.append(w[p][d+j])
    for k,(u,v) in enumerate(zip(code(a),code(b))):
        if u!=v:
            return [k//len(ids),ids[k%len(ids)],min(u,v)//len(ids),ids[min(u,v)%len(ids)]]
    return None

def edges(s):
    odd = set()
    a = []
    for c in s:
        a.append((c,c in odd))
        odd.symmetric_difference_update([c])
    return a

def matrix(a,b):
    # For each symbol record bitset of equal columns in the second row.
    idx = {}
    for j,c in enumerate(b):
        idx[c] = idx.get(c,0) | 1<<j
    return tuple(idx.get(c,0) for c in a)

def cliques(rows,strings):
    """Vertices indexed by (title,panel), restricted to one placement per panel."""
    a = list(map(edges,strings))
    aa = [[matrix(x,y) for y in a] for x in a]
    bb = {(i,j):matrix(x,y) for i,x in rows.items() for j,y in rows.items() if i<=j}
    vertices = [(i,p) for i in range(4) for p in rows if aa[i][i]==bb[p,p]]
    links = set()
    for (i,p),(j,q) in combinations(vertices,2):
        if i!=j and p!=q and (aa[i][j]==bb[p,q] if p<q else aa[j][i]==bb[q,p]):
            links.add(((i,p),(j,q)))
    def extend(path,choices):
        for k,v in enumerate(choices):
            yield path+(v,)
            yield from extend(path+(v,),[u for u in choices[k+1:] if (v,u) in links])
    return set(extend((),vertices))

def groups(w,d):
    g = defaultdict(list)
    for p,x in enumerate(w):
        g[x[d:d+11]].append(p)
    return list(g.values())

def scan(w,ends=ENDS,detail=False):
    totals = [0]*5
    info = []
    for d in range(25):
        for ps in groups(w,d):
            if len(ps)<4 and not detail:
                continue
            for space in (0,1):
                rows = {p:w[p][d:d+16+space] for p in ps}
                got = cliques(rows,phrases(space,ends))
                expected = set()
                fails = Counter()
                for k in range(1 if detail else 4,min(len(ps),4)+1):
                    for ids in combinations(range(4),k):
                        for order in permutations(ps,k):
                            bad = direct(w,d,space,ends,order,ids)
                            if bad is None:
                                expected.add(tuple(zip(ids,order)))
                                totals[k]+=1
                            else:
                                fails[k,bad[0]]+=1
                assert expected == {x for x in got if detail or len(x)==4}
                if detail:
                    info.append(dict(start=d,space=space,panels=ps,
                        hits=sorted(got),fail=[[k,j,n] for (k,j),n in sorted(fails.items())]))
    return totals[1:],info

def plant(head,i):
    r = rng('plant',i)
    space = i%2
    d = (0,24,r.randrange(1,24))[i//2%3]
    order = r.sample(range(9),4)
    table = [x for x in range(83) if x!=head]
    r.shuffle(table)
    chart = {}
    w = []
    for p,l in enumerate(LENGTH):
        a = []
        for j in range(l-1):
            a.append(r.choice([x for x in range(83) if x!=(a[-1] if a else head)]))
        if p in order:
            s = phrases(space,ENDS)[order.index(p)]
            y = [chart.setdefault(t,table[len(chart)]) for t in tokens(s)]
            a[d:d+len(y)] = y
            for j in [d-1,d+len(y)]:
                if j>=0:
                    a[j] = next(x for x in range(83) if x not in [head,a[j-1],a[j+1]])
        assert a[0]!=head and all(x!=y for x,y in zip(a,a[1:]))
        w.append(tuple(a))
    # KOIPI's last I must have the parity of the second I in the stem.
    p = order[1]
    j = d+15+space
    z = w.copy()
    z[p] = w[p][:j]+(next(x for x in table if x not in chart.values() and x!=w[p][j+1]),)+w[p][j+1:]
    return w,z,d,space,order

def main():
    start = time.monotonic()
    head,w = load()
    checks = []
    for i in range(24):
        pos,neg,d,space,order = plant(head,i)
        assert direct(pos,d,space,ENDS,order,range(4)) is None
        bad = direct(neg,d,space,ENDS,order,range(4))
        assert bad == [15+space,1,6,1] or bad == [15+space,1,6,0]
        hits = [scan(x)[0][-1] for x in (pos,neg)]
        assert hits[0]>=1 and not hits[1]
        checks.append([d,space,order,bad,hits])
    totals,info = scan(w,detail=True)
    tails = {}
    for arm in ['N1','text']:
        counts = Counter()
        for i in range(999):
            counts[scan(shuffled(head,w,i))[0][-1] if arm=='N1' else scan(w,text(i))[0][-1]]+=1
        tails[arm]=dict(hist=counts,p=(1+sum(v for k,v in counts.items() if k>=totals[-1]))/1000)
    out = dict(head=head,panels=LABEL,totals=totals,checks=checks,tails=tails,seconds=time.monotonic()-start)
    print(out['seconds'],totals,tails,Counter(len(x['panels']) for x in info if not x['space']))
    print([x for x in info if len(x['panels'])>=3][:4])
    (OUT/'screen.json').write_text(json.dumps(dict(**out,groups=info))+'\n')

if __name__=='__main__':
    main()
