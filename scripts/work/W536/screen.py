"""W536 primary. Run from repository root with python3 -B."""
import csv, hashlib, itertools, json, math, random, sys, time
from collections import Counter
from pathlib import Path

OUT = Path('results/work/W536')
ATLAS = Path('results/eye_passage_context_atlas_20261029/ATLAS.json')
E = Path('data/derived')
NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
LENGTH = [98,102,117,101,136,123,118,119,113]
K = range(83)

def seed(arm, case=0):
    return random.Random(int.from_bytes(hashlib.sha256(f'W536|{arm}|{case}'.encode()).digest(),'big'))

def load():
    msgs = json.loads((E/'messages.json').read_text())['messages']
    with (E/'trigrams.csv').open() as f:
        rows = list(csv.DictReader(f))
    atlas = json.loads(ATLAS.read_text())
    assert len(atlas['rows']) == 18
    body, holes = [], []
    for short,n in zip(NAMES,LENGTH):
        name = ('east' if short[0]=='E' else 'west')+short[1]
        m = msgs[name]
        data = [r for r in rows if r['message']==name]
        assert [int(r['index']) for r in data] == list(range(n+1))
        assert [int(r['value']) for r in data] == m['values']
        assert all(int(r['digits_base5'],5)==int(r['value']) for r in data)
        body.append(m['values'][1:])
        mask = set()
        for row in atlas['rows']:
            for key,(a,b) in zip(row['bodies'],row['coordinates']):
                if key==short:
                    assert 0<=a<b<=n
                    mask.update(range(a,b))
        assert len(mask)==atlas['overlap']['unique_endpoint_coverage'][short]
        holes.append(mask | set(range(24)))
    values = sorted(set(itertools.chain.from_iterable(body)))
    assert len(values)==83
    x = [[values.index(v) for v in m] for m in body]
    assert all(m[0]==66 for m in x)
    for row in atlas['rows']:
        a,b = [x[NAMES.index(k)][i:j] for k,(i,j) in zip(row['bodies'],row['coordinates'])]
        assert sorted(set(zip(a,b))) == list(map(tuple,row['forward_map']))
    return x, holes, values

def graph(values):
    digits = [(v//25,v//5%5,v%5) for v in values]
    edges = [[[],[]] for _ in range(3)]
    for i,j in itertools.combinations(K,2):
        diff = [k for k in range(3) if digits[i][k]!=digits[j][k]]
        if len(diff)==1:
            k = diff[0]
            edges[k][int(digits[i][k]!=0)].append((i,j))
    return edges

def runs(x, holes):
    for p,m in enumerate(x):
        for free, cells in itertools.groupby(range(len(m)),lambda i:i not in holes[p]):
            if free:
                c = list(cells)
                yield p,c[0],c[-1]+1

def plant(x,holes,edges,arm,case):
    rng = seed(arm,case)
    pool = sorted(e for z,_ in edges for e in z)
    rng.shuffle(pool)
    pairs, used = [],set()
    for i,j in pool:
        if not used.intersection((i,j)):
            pairs.append((i,j))
            used.update((i,j))
            if len(pairs)==16:
                break
    assert len(pairs)==16
    outside = sorted(set(K)-used)
    draw = lambda: (rng.choice(outside),rng.choice(outside))
    flank = {}
    for i,j in pairs:
        flank[i] = draw()
        flank[j] = flank[i] if arm=='positive' else draw()
    y = [m[:] for m in x]
    rejects = 0
    for p,a,b in runs(x,holes):
        m = y[p]
        while a<b:
            if b-a>=3:
                v = rng.choice(rng.choice(pairs))
                l,r = flank[v]
                block = [l,v,r]
            else:
                block = [rng.choice(outside)]
            if block[0]==m[a-1] or (a+len(block)==b<len(m) and block[-1]==m[b]):
                rejects+=1
                assert rejects<10000
                continue
            m[a:a+len(block)] = block
            a+=len(block)
    assert all(all(i!=j for i,j in zip(m,m[1:])) for m in y)
    return y,dict(pairs=pairs,rejects=rejects,flanks=flank)

def profiles(x,holes):
    h = [[[[0]*83 for _ in K] for _ in range(2)] for _ in range(2)]
    count = [0]*83
    for p,a,b in runs(x,holes):
        m = x[p]
        for i in range(a,b):
            count[m[i]]+=1
            if i>a:
                h[0][p>=5][m[i]][m[i-1]]+=1
                h[1][p>=5][m[i-1]][m[i]]+=1
    return h,count

def matrices(h):
    mats = []
    for left,right in h:
        def unit(row):
            norm = math.sqrt(sum(x*x for x in row)) or 1
            return [x/norm for x in row]
        b = list(map(unit,right))
        dot = [[sum(x*y for x,y in zip(row,col)) for col in b] for row in map(unit,left)]
        mats.append([[(dot[i][j]+dot[j][i])/2 for j in K] for i in K])
    return mats

def quartiles(count):
    order = sorted(K,key=count.__getitem__)
    return [[v for i,v in enumerate(order) if i*4//83==q] for q in range(4)]

def permute(groups,rng):
    idx = list(K)
    for group in groups:
        shuffled = group[:]
        rng.shuffle(shuffled)
        for i,j in zip(group,shuffled):
            idx[i]=j
    return idx

def detail(mat,edges,idx=K):
    return [[math.fsum(mat[idx[i]][idx[j]] for i,j in group)/len(group)
             for group in digit] for digit in edges]

def score(mat,edges,idx=K):
    return math.fsum(len(z)*(a-b) for (a,b),(z,_) in zip(detail(mat,edges,idx),edges))/sum(len(z) for z,_ in edges)

def test(obs,null):
    p = [(1+sum(s[d]>=v-1e-13 for s in null))/(1+len(null)) for d,v in enumerate(obs)]
    adj = [min(1,max(max(p) if v==max(p) else v,2*min(p))) for v in p]
    return dict(observed=obs,p=p,holm=adj,hit=min(obs)>0 and max(adj)<=.05)

def run(x,holes,edges,arm,case,n):
    h,count = profiles(x,holes)
    groups = quartiles(count)
    mats = matrices(h)
    rng = seed(arm+'-null',case)
    def both(idx):
        return [score(m,edges,idx) for m in mats]
    null = [both(permute(groups,rng)) for _ in range(n)]
    result = test(both(K),null)
    result.update(count=count,groups=groups,digit_means=[detail(m,edges) for m in mats],
                  nonempty=[[sum(any(row) for row in half) for half in side] for side in h])
    return result,null

if __name__=='__main__':
    start = time.perf_counter()
    x,holes,values = load()
    edges = graph(values)
    result = dict(lengths=LENGTH,runs=list(runs(x,holes)),edges=[[len(g) for g in digit] for digit in edges],
                  python=sys.version)
    for arm in ['positive','negative']:
        controls = []
        for case in range(24):
            y,receipt = plant(x,holes,edges,arm,case)
            row,_ = run(y,holes,edges,arm,case,199)
            controls.append(dict(receipt=receipt,**row))
        result[arm]=controls
        print(arm,sum(r['hit'] for r in controls))
    result['eye'],result['null'] = run(x,holes,edges,'eye',0,999)
    result['seconds'] = time.perf_counter()-start
    (OUT/'primary.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
    print(result['seconds'],result['runs'],result['edges'])
    print({k:v for k,v in result['eye'].items() if k not in ('groups','count')})
