"""Weighted last-return screen. Run at repository root with -B."""
import csv
import hashlib
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.path[:0] = ['scripts/work/W459', 'scripts']
import plants
import corpus

OUT = Path('results/work/W472')
ARMS = 'ADV'
W = (5,4,3,2,1)
AT = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
assert len(AT['rows']) == 18
MASK = []
for name,n in zip(plants.NAMES,plants.L):
    skip = set()
    for r in AT['rows']:
        for b,(i,j) in zip(r['bodies'],r['coordinates']):
            if b == name:
                skip.update(range(i,j))
    assert len(skip) == AT['overlap']['unique_endpoint_coverage'][name]
    MASK.append([int(i in skip) for i in range(n)])


def stream(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W472|{arm}|{i}'.encode()).digest(),'big'))


def eye():
    data = corpus.load()
    values = defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for t in csv.DictReader(f):
            v = values[t['message']]
            assert int(t['index']) == len(v)
            v.append(int(t['value']))
    rows = []
    for name,n in zip(corpus.NAMES,plants.L):
        m = data[name]
        assert [x['value'] for x in corpus.triangles(m['rows'])] == m['values'] == values[name]
        row = values[name][1:]
        assert len(row)==n and row[0]==66 and legal(row)
        rows.append(row)
    assert len(set(sum(rows,[]))) == 83
    return rows


def legal(row):
    return all(x!=y for x,y in zip(row,row[1:]))


def draw(strings,key,base,rng,variety,reasons,arm):
    inventory = Counter(sum(base,[]))
    for _ in range(256):
        counts = inventory.copy()
        rows = []
        for s in strings:
            last = {66:-1}
            row = []
            for t,c in enumerate(s):
                options = key[c]
                weights = []
                for x in options:
                    lag = t-last.get(x,-20)
                    factor = 0 if lag==1 else 3*(lag-1) if variety and lag<=6 else 20
                    weights.append(counts[x]*factor)
                total = sum(weights)
                if total == 0:
                    break
                u = rng.randrange(total)
                for x,w in zip(options,weights):
                    u -= w
                    if u < 0:
                        break
                counts[x] -= 1
                last[x] = t
                row.append(x)
            if len(row) != len(s):
                break
            rows.append(row)
        if len(rows)==9:
            assert Counter(sum(rows,[]))==inventory and all(legal([66]+p) for p in rows)
            return rows
        reasons[arm+'Restart'] += 1
    reasons[arm+'Replace'] += 1


def triple(src,top,phase,i):
    rng = stream(phase+'source',i)
    streams = {a:stream(phase+a,i) for a in ARMS}
    reasons = Counter()
    for _ in range(4096):
        result = plants.draw(rng,src,top)
        if isinstance(result,str):
            reasons[result] += 1
            continue
        meta,panels = result
        data = {}
        for arm in ARMS:
            k = 0 if arm=='D' else 2
            strings = [''.join(w[k] for w in src[j:j+n])[:n]
                       for j,n in zip(meta['offsets'],plants.L)]
            rows = draw(strings,meta['keys'][k],panels[k],streams[arm],arm=='V',reasons,arm)
            if rows is None:
                break
            data[arm] = rows
        if len(data)==3:
            return data,dict(reject=reasons,starts=meta['offsets'])
    raise RuntimeError('source cap')


def shuffle(rows,rng,fixed,log):
    out = []
    for panel in rows:
        part = panel[fixed:]
        initial = panel[fixed-1] if fixed else 66
        for t in range(1,100001):
            rng.shuffle(part)
            if part[0] != initial and legal(part):
                break
        else:
            raise RuntimeError('null cap')
        log['max'] = max(log['max'],t)
        log['tries'] += t
        out.append(panel[:fixed]+part)
    return out


def events(rows):
    # Last occurrence, accumulating separately for two panel groups and masks.
    hits = [0]*20
    for p,row in enumerate(rows):
        last = {}
        blocked = -1
        half = 5*(p>=4)
        for t,x in enumerate(row):
            if MASK[p][t]:
                blocked = t
            j = last.get(x,-20)
            d = t-j
            if j>=24 and 2<=d<=6:
                hits[half+d-2] += 1
                if j>blocked:
                    hits[10+half+d-2] += 1
            last[x] = t
    return hits


def replay(rows):
    hist = [0]*20
    for p,row in enumerate(rows):
        occ = defaultdict(list)
        for j in range(24,len(row)):
            occ[row[j]].append(j)
        for sites in occ.values():
            for a,b in zip(sites,sites[1:]):
                if b-a in range(2,7):
                    k = (0 if p<4 else 5)+b-a-2
                    hist[k] += 1
                    if not any(MASK[p][a:b+1]):
                        hist[k+10] += 1
    return hist


def score(rows,rng,B=99,fixed=0):
    log = Counter()
    table = []
    for i in range(B+1):
        packet = shuffle(rows,rng,fixed,log) if i else rows
        v = events(packet)
        assert v == replay(packet)
        table.append(v)
    out = dict(log=log,sha=hashlib.sha256(bytes(sum(rows,[]))).hexdigest())
    for z,label in [(0,'full'),(10,'masked')]:
        obs = table[0][z:z+10]
        null = list(map(sum,zip(*(v[z:z+10] for v in table[1:]))))
        delta = [y-B*x for x,y in zip(obs,null)]
        def weight(v):
            return sum(a*b for a,b in zip(v,W*2))
        halves = [weight(delta[:5]),weight(delta[5:])]
        vals = [weight(v[z:z+10]) for v in table]
        assert sum(halves)==sum(vals[1:])-B*vals[0]
        out[label] = dict(obs=obs,null=null,halves=halves,S=sum(halves),
                          rank=sum(v<=vals[0] for v in vals))
    return out


def freeze(records,view):
    return max(sorted(t[a][view]['S'] for t in records)[30] for a in 'AD')


def save(name,obj):
    (OUT/(name+'.json')).write_text(json.dumps(obj,separators=(',',':'))+'\n')


def run():
    start = time.perf_counter()
    sources = {lang:plants.source(lang) for lang in plants.BOOK}
    target = eye()
    bars = {}
    ok = True
    for stage in ['train','test']:
        for lang,(meta,src) in sources.items():
            phase = stage+lang
            res = []
            for i in range(32):
                data,record = triple(src,meta['top'],phase,i)
                for a,x in data.items():
                    record[a] = score(x,stream(phase+'N'+a,i))
                res.append(record)
            save(phase,res)
            if stage=='train':
                bars[lang] = {view:freeze(res,view) for view in ('full','masked')}
            for view,bar in bars[lang].items():
                a,d,v = [sum(t[k][view]['S']>bar for t in res) for k in ARMS]
                print(phase,view,bar,a,d,v,time.perf_counter()-start,flush=True)
                if view=='full' and stage=='test':
                    ok &= a<=3 and d<=3 and v>=24
        if stage=='train':
            save('thresholds',bars)
    if ok:
        result = score(target,stream('eyeN',0),999,1)
        save('eye',result)
        print(result)
    print('eligible',ok,time.perf_counter()-start)


if __name__=='__main__':
    run()
