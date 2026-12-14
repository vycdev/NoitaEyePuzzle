"""W702 primary test. Run from repository root after compiling triples.cpp."""
import csv
import ctypes as ct
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
import re
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'W678'))
import decks
from w678_links import ORDER, NAMES, load

OUT = Path('results/work/W702')
BULK = Path('generated/work_W702')
REF = [Path('data/reference_texts/kalevala_'+s+'.txt')
       for s in ('english_pg5186', 'finnish_pg7000')]
RAW = [Path('data/derived/'+s) for s in ('messages.json', 'trigrams.csv')]
RECEIPT = Path('results/work/W671/deck.json')
LENS = [n-25 for n in (98,102,117,101,136,123,118,119,113)]
PAIRS = list(combinations(range(9),2))
PAIR_NAMES = ['-'.join((NAMES[i],NAMES[j])) for i,j in PAIRS]
INC = np.array([[p in pair for pair in PAIRS] for p in range(9)],np.int32)
CELLS = [(a,rule) for a in (27,30) for rule in ('block','mod')]
ALPHA = {a:'ABCDEFGHIJKLMNOPQRSTUVWXYZ'+ext+' ' for a,ext in [(27,''),(30,'ÅÄÖ')]}
SLOT = np.arange(83,dtype=np.int32)
LIB = ct.CDLL(str((BULK/'triples.so').resolve()))
LIB.score.argtypes = [ct.c_int]+[ct.c_void_p]*4+[ct.c_int]
LIB.score.restype = ct.c_int


def digest(data):
    return sha256(data).hexdigest()


def write(name,data):
    (OUT/name).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')


def decks_checked():
    ref = json.loads(RECEIPT.read_text())
    p = 2147483647
    assert (ref['p'],ref['initial_state'],ref['multiplier']) == (p,234899046,16807)
    draws = [234899046*pow(16807,k,p)%p for k in range(1,84)]
    js = [(2*i*s+p)//(2*p) for i,s in zip(range(82,-1,-1),draws)]
    assert draws[:82] == ref['raw_draws'] and js[:82] == ref['j']
    def build(n):
        d = list(range(83))
        for i,j in zip(range(82,82-n,-1),js):
            d[i],d[j] = d[j],d[i]
        return d
    d9,d = build(9),build(82)
    assert (d,draws[81]) == decks.deck_from(decks.SEED,'round')
    assert d == ref['deck'] == build(83) and ref['state_after_shuffle']==draws[81]
    assert [draws[i-1] for i in [9,82,83]] == [1465118639,278659395,1914101305]
    assert d[74:] == d9[74:] == ref['c0_by_id']
    return d,d9


def eye(d):
    rows = {name:[] for name in ORDER}
    with RAW[1].open() as f:
        for r in csv.DictReader(f):
            v = int(r['digits_base5'],5)
            msg = rows[r['message']]
            assert int(r['index'])==len(msg) and v == int(r['value'])
            msg.append(v)
    msgs = load(RAW[0])
    assert msgs == list(rows.values())
    assert [x[0] for x in msgs] == d[74:]
    wire = [x[26:] for x in msgs]
    assert list(map(len,wire))==LENS
    return wire


def books():
    return {a:re.sub('[^'+ALPHA[a][:-1]+']+', ' ', p.read_text().upper())
            for a,p in zip(ALPHA,REF)}


def group(cell):
    a, rule = cell
    assert rule in ('block','mod')
    return (SLOT*a//83 if rule=='block' else SLOT%a).astype(np.uint8)


def head(rng,d):
    result = d[:74]
    rng.shuffle(result)
    return result+d[74:]


def nulls(rng,d,n):
    return inverse([head(rng,d) for _ in range(n)])


def inverse(rows):
    x = np.asarray(rows,np.uint8)
    out = np.empty_like(x)
    out[np.arange(len(x))[:,None],x] = SLOT
    return out


def score(wire,maps,verify=True):
    lengths = np.array(list(map(len,wire)),dtype=np.int32)
    assert lengths.shape==(9,) and lengths.min() >= 0 and lengths.sum()<=2048
    w = np.concatenate(wire)
    assert w.min()>=0 and w.max()<83 and w.ndim==1
    w = np.ascontiguousarray(w,dtype=np.uint8)
    assert maps.shape[1:]==(83,) and maps.max()<30 and maps.min()>=0
    m = np.ascontiguousarray(maps,dtype=np.uint8)
    result = np.empty((len(m),36),dtype=np.int32)
    error = LIB.score(len(m), w.ctypes.data, lengths.ctypes.data, m.ctypes.data,
                      result.ctypes.data, int(verify))
    assert error==-1, error
    return result


def generate(rng,book,cell):
    a,_ = cell
    starts = [rng.randrange(len(book)+1-n) for n in LENS]
    perm = list(range(a))
    rng.shuffle(perm)
    names = dict(zip(ALPHA[a],perm))
    g = group(cell)
    pools = [np.flatnonzero(g==i).tolist() for i in range(a)]
    slotpaths = []
    for k,n in zip(starts,LENS):
        path = []
        for ch in book[k:k+n]:
            options = pools[names[ch]]
            if path and path[-1] in options:
                options = [v for v in options if v!=path[-1]]
            path.append(rng.choice(options))
        slotpaths.append(path)
    return slotpaths, starts, perm


def emit(d,paths):
    return [[d[i] for i in path] for path in paths]


def tail(x):
    return (1+int(np.count_nonzero(x[1:]>=x[0])))/len(x)


def holm(ps):
    idx = np.argsort(ps)
    corr = np.minimum(1,np.maximum.accumulate(np.array(ps)[idx]*np.arange(len(ps),0,-1)))
    return corr[np.argsort(idx)].tolist()


def matching(counts):
    links = [ij for ij,x in zip(PAIRS,counts) if x>0]
    def solve(avail):
        if not avail:
            return []
        a = min(avail)
        best = solve(avail-{a})
        for i,j in links:
            if i==a and j in avail:
                alt = [(i,j)]+solve(avail-{i,j})
                if len(alt)>len(best):
                    best = alt
        return best
    return [PAIR_NAMES[PAIRS.index(ij)] for ij in solve(set(range(9)))]


def calibrate(rng,d):
    texts = books()
    out = {}
    t = time.perf_counter()
    for cell in CELLS:
        g = group(cell)
        sample = []
        for _ in range(32):
            paths,starts,names = generate(rng,texts[cell[0]],cell)
            sham = head(rng,d)
            m = g[np.vstack((inverse([d]),nulls(rng,d,999)))]
            row = dict(starts=starts,names=names)
            for tag,b in [('plant',d),('control',sham)]:
                w = emit(b,paths)
                counts = score(w,m)
                x = counts.sum(axis=1)
                row[tag] = dict(count=int(x[0]), p=tail(x),null_mean=float(x[1:].mean()),
                                wire=digest(bytes(sum(w,[]))),pairs_hash=digest(counts.tobytes()))
            sample.append(row)
        flags = [sum(v[key]['p']<=.0025 for v in sample) for key in ('plant','control')]
        tag = '%s_%s'%cell
        out[tag] = dict(flags=flags,qualified=flags[0]>=24 and flags[1]<=2,packets=sample)
        print(tag,flags,round(time.perf_counter()-t,3),flush=True)
    write('calibration.json',out)
    return out


def describe(counts):
    total = counts.sum(axis=1)
    panels = counts@INC.T
    drop = total[:,None]-panels
    keep = total[:,None]-counts
    def stats(x):
        return dict(n=int(x[0]),mean=float(x[1:].mean()),sd=float(x[1:].std(ddof=1)),
                    quantiles=np.quantile(x[1:],[.025,.5,.975,.999],method='inverted_cdf').tolist(),
                    gt=int((x[1:]>x[0]).sum()),eq=int((x[1:]==x[0]).sum()),p=tail(x))
    return dict(total=stats(total),pairs=counts[0].tolist(),matching=matching(counts[0]),
                largest_panel=NAMES[panels[0].argmax()],largest_pair=PAIR_NAMES[counts[0].argmax()],
                drop_panel=stats(drop.min(axis=1)),drop_pair=stats(keep.min(axis=1)),
                delete_one=[stats(x) for x in drop.T],hash=digest(counts.tobytes()))


def evaluate(rng,d,d9,cal):
    wire = eye(d)
    m = np.vstack([inverse([d,d9]),nulls(rng,d,9999)])
    scores = {}
    partitions = set()
    for cell in CELLS:
        maps = group(cell)[m]
        counts = score(wire,maps)
        for k,b in enumerate(['D','D9']):
            key = b+'_%s_%s'%cell
            partitions.add((maps[k][:,None]==maps[k]).tobytes())
            x = np.vstack((counts[k],counts[2:]))
            scores[key] = describe(x)
    assert len(partitions)==8
    for part in ('total','drop_panel','drop_pair'):
        for data,p in zip(scores.values(),holm([s[part]['p'] for s in scores.values()])):
            data[part]['holm8'] = p
    for key,s in scores.items():
        cell = key.split('_',1)[1]
        s['qualified'] = cal[cell]['qualified']
        s['credit_D'] = bool(key.startswith('D_') and s['qualified'] and
                             s['total']['holm8']<=.01 and len(s['matching'])>=3 and
                             s['total']['n']>scores['D9_'+cell]['total']['n'])
        print(key,s['total'],s['matching'],s['credit_D'])
    write('eyes.json',dict(lengths=LENS,pairs=PAIR_NAMES,panels=NAMES,settings=scores,
                           maps_hash=digest(m.tobytes())))


def main():
    t = time.perf_counter()
    d,d9 = decks_checked()
    rng = Random(702)
    cal = calibrate(rng,d)
    t1 = time.perf_counter()
    evaluate(rng,d,d9,cal)
    write('audit.json',dict(d=d,d9=d9,python=sys.version,numpy=np.__version__,
                            sha256={str(p):digest(p.read_bytes()) for p in REF+RAW+[RECEIPT]},
                            seconds=[t1-t,time.perf_counter()-t1]))


if __name__=='__main__':
    main()
