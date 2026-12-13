"""W596 literal joint equality screen. Run from repository root with python3 -B."""
import csv, hashlib, json, random, sys, time, unicodedata
from collections import Counter
from pathlib import Path
sys.path.insert(0, 'scripts')
import corpus

OUT = Path('results/work/W596')
A = 'YOU HAVE ANGERED THE GODS'
B = 'THE GODS ARE VERY CURIOUS'
names = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()


def inputs():
    raw = corpus.load()
    with open('data/derived/trigrams.csv') as f:
        csv_rows = list(csv.reader(f))[1:]
    table, bodies = [], []
    for name in corpus.NAMES:
        m = raw[name]
        rows = m['rows']
        assert corpus.triangles(rows) == m['trigrams']
        # Alternate a forward and a backward triplet in each band.
        vals = []
        for band, (u, d) in enumerate(zip(rows[::2], rows[1::2])):
            for j in range((len(u)+len(d))//3):
                k = j//2 * 3
                digits = (d[k+2],d[k+1],u[k+2]) if j%2 else (u[k],u[k+1],d[k])
                word = ''.join(map(str,digits))
                table.append([name,str(len(vals)),str(band),('up','down')[j%2],word,str(int(word,5))])
                vals.append(int(word,5))
        assert vals == m['values']
        bodies.append(tuple(vals[1:]))
    assert table == csv_rows and sorted(set(sum(bodies,()))) == list(range(83))
    assert sum(map(len,bodies)) == 1027 and all(legal(x) for x in bodies)
    return bodies


def legal(x):
    return x[0] == 66 and all(a != b for a,b in zip(x,x[1:]))


def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W596|{arm}|{i}'.encode()).digest(),'big'))


def null(xs,i):
    r = rng('N',i)
    ys = []
    for x in xs:
        z = list(x[1:])
        while True:
            r.shuffle(z)
            y = (66,*z)
            if legal(y):
                assert sorted(y) == sorted(x)
                ys.append(y)
                break
    return ys


def shuffle(i):
    r = rng('text',i)
    d = {}
    for w in (A+' '+B).split():
        if w not in d:
            chars = list(w)
            r.shuffle(chars)
            d[w] = ''.join(chars)
    return tuple(' '.join(d[w] for w in line.split()) for line in (A,B))


def tokens(s,space):
    t = []
    for c in unicodedata.normalize('NFC',s).upper():
        if c.isalpha():
            t.append(c.lower() if t and t[-1]==c else c)
        elif space and c==' ':
            t.append('_')
    return ''.join(t)


def menu(a=A,b=B):
    for space in (False,True):
        left,right = tokens(a,space),tokens(b,space)
        overlap = len(tokens('THE GODS',space))
        merged = tokens(a+b[8:],space)
        yield ('split','spaced')[space], left,right,0
        yield ('fused','fused_spaced')[space], left,merged[len(left)-overlap:],overlap


def code(t):
    d = {}
    return [d.setdefault(c,i) for i,c in enumerate(t)]


def index(xs,t,required):
    ref = code(t)
    hits = {}
    for p,x in enumerate(xs):
        for j in range(1,len(x)-required+1):
            d = {}
            for k,expected in enumerate(ref):
                if d.setdefault(x[j+k],k) != expected:
                    break
            else:
                hits[p,j] = x[j:j+len(t)]
    return hits


def pairs_ok(t,y):
    return all((t[i]==t[j]) == (y[i]==y[j]) for j in range(len(t)) for i in range(j))


def replay_index(xs,t,n):
    # Necessary equalities first, then all pairs. No first-occurrence encoding.
    eq = [(i,j) for j in range(len(t)) for i in range(j) if t[i]==t[j]]
    i,j = eq[0]
    return {(p,k):x[k:k+len(t)] for p,x in enumerate(xs) for k in range(1,len(x)-n+1)
            if x[k+i]==x[k+j] and all(x[k+a]==x[k+b] for a,b in eq)
            and pairs_ok(t,x[k:k+len(t)])}


def scan(xs,a,b,h,detail=False):
    left,right,short = (index(xs,t,n) for t,n in ((a,len(a)),(b,len(b)),(b[:-7],len(b))))
    for idx,t,n in [(left,a,len(a)),(right,b,len(b)),(short,b[:-7],len(b))]:
        assert idx == replay_index(xs,t,n)
    joined = []
    for col,t in [(short,b[:-7]),(right,b)]:
        src = a+t[h:]
        hits = []
        for (p,i),u in left.items():
            for (q,j),v in col.items():
                if (h and (q!=p or j!=i+len(a)-h)) or (not h and q==p):
                    continue
                wire = u+v[h:]
                ok = code(src)==code(wire)
                assert ok == pairs_ok(src,wire)
                if ok:
                    hits.append((p,i,q,j))
        joined.append(hits)
    train,full = joined
    src = a+b[h:]
    ext = []
    for coord in train:
        p,i,q,j = coord
        wire = xs[p][i:i+len(a)] + xs[q][j+h:j+len(b)]
        if pairs_ok(src,wire):
            ext.append(coord)
    assert ext == full
    ans = [len(left),len(short),len(right),len(train),len(full)]
    if not detail:
        return ans
    n = [len(x)-len(a) for x in xs]
    size = sum(len(x)-len(src) for x in xs) if h else sum(k*(sum(n)-k) for k in n)
    return dict(counts=ans,eligible=size,train=train,full=full,
                bound=[i for i,c in enumerate(src[-7:]) if c in src[:-7]],
                miss=longest(xs,a,b,h),A=list(left),B=list(right),Btrain=list(short))


def longest(xs,a,b,h):
    t = a+b[h:]
    best = None
    def conflict(y):
        for j in range(len(y)):
            for i in range(j):
                if (t[i]==t[j]) != (y[i]==y[j]):
                    return (j,i,t[i]+t[j],y[i],y[j])
    for p,x in enumerate(xs):
        for i in range(1,len(x)-(len(t) if h else len(a))+1):
            u = x[i:i+len(a)]
            bad = conflict(u)
            targets = [(p,i+len(a)-h)] if h else ((q,j) for q,y in enumerate(xs)
                      if p!=q for j in range(1,len(y)-len(b)+1))
            for q,j in targets:
                c = bad or conflict(u+xs[q][j+h:j+len(b)])
                if c and (best is None or c[0]>best[0]):
                    best = (c[0],(p,i,q,j),c[1:])
                if bad:
                    break
    return best


def plants(xs,collect=None):
    checks = []
    for z in range(24):
        r = rng('plant',z+1)
        key,a,b,h = list(menu())[z%4]
        p = z%9
        q = p if h else (p+1+z%8)%9
        def pos(n,k):
            return [1,n,r.randint(1,n)][k%3]
        i = pos(len(xs[p])-len(a)-(len(b)-h if h else 0),z//4)
        j = i+len(a)-h if h else pos(len(xs[q])-len(b),1+z//4)
        coord = (p,i,q,j)
        fault = ['C','U','Y'][z//4%3]
        while True:
            pool = r.sample(range(83),len(set(a+b))+1)
            labels = dict(zip(sorted(set(a+b)),pool))
            packets = []
            for bad in [False,True]:
                yy = list(map(list,xs))
                yy[p][i:i+len(a)] = map(labels.get,a)
                d = labels.copy()
                if bad:
                    d[fault] = labels['N'] if fault=='C' else pool[-1]
                yy[q][j:j+len(b)] = map(d.get,b)
                packets.append(list(map(tuple,yy)))
            if all(legal(x) for y in packets for x in y) and all(len(set(sum(y,())))==83 for y in packets):
                break
        if collect is not None:
            collect.append(packets[0])
            continue
        for bad,y in enumerate(packets):
            s = scan(y,a,b,h,True)
            assert (p,i) in s['A'] and (q,j) in s['B']
            assert (coord in s['full']) == (not bad)
            assert (coord in s['train']) == (not bad or fault!='Y')
        checks.append((key,coord,fault))
    return checks


def main():
    start = time.monotonic()
    xs = inputs()
    checks = plants(xs)
    eye = {key:scan(xs,a,b,h,True) for key,a,b,h in menu()}
    print(eye,flush=True)
    total = sum(v['counts'][-1] for v in eye.values())
    results = dict(eye=eye,plants=checks,order=names)
    for arm in ['N','text']:
        hist = Counter()
        sums = {k:[0]*5 for k,*_ in menu()}
        for i in range(1,1000):
            ys = null(xs,i) if arm=='N' else xs
            m = menu(*shuffle(i)) if arm=='text' else menu()
            count = 0
            for key,a,b,h in m:
                vals = scan(ys,a,b,h)
                sums[key] = [x+y for x,y in zip(sums[key],vals)]
                count += vals[-1]
            hist[count] += 1
        results[arm] = dict(hist=hist,sums=sums,p=(1+sum(v for k,v in hist.items() if k>=total))/1000)
    results['elapsed'] = time.monotonic()-start
    print(results['N'],results['text'],results['elapsed'])
    (OUT/'screen.json').write_text(json.dumps(results,indent=2)+'\n')


if __name__ == '__main__':
    main()
