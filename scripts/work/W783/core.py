"""Public inputs, practice cases and separate literal implementations for W783."""
import ctypes as ct
import hashlib
import itertools as it
import json
from pathlib import Path
import random
import sys
import types
from functools import lru_cache

HERE = Path(__file__).resolve().parent
OUT = Path('results/work/W783')
TMP = Path('generated/work_W783')
for num in (766, 767):
    sys.path.insert(0, str(HERE.parent / ('W%d' % num)))
import w766lib as v
import w767lib as nc

# System Python lacks NumPy. Load only the standard-library portions, without
# editing the original libraries or replacing any computation with a stub.
def stdlib(num, stop, extra=None):
    path = HERE.parent / f'W{num}/w{num}lib.py'
    source = path.read_text().split(stop)[0].replace('import numpy as np', '')
    m = types.ModuleType(path.stem)
    m.__file__ = str(path)
    if extra:
        m.__dict__.update(extra)
    exec(compile(source, str(path), 'exec'), m.__dict__)
    return m

w = stdlib(721, 'def enc_machine')
l = stdlib(720, '@lru_cache(maxsize=None)')
# Use W735's actual first_prev, sd_trace and sd_encode functions.
s = types.ModuleType('w735')
source = (HERE.parent/'W735/w735lib.py').read_text()
exec('def first_prev' + source.split('def first_prev')[1].split('def unmask')[0], s.__dict__)
STOPS = [9,82,83]
STATES = [l.STOP9,l.STOP82,l.SINGLE]
TYPES = ['W','I','C','CI']
MODES = ['SD','direct']
FAMILIES = list(it.product(STOPS,(1,3),(82,83),range(4)))
TIES = json.loads(Path('results/schedprice_2027_20261128/TIES.json').read_text())
NAMES = v.SHORT

def rng(*args):
    return random.Random('783/' + '/'.join(map(str,args)))

def dump(name, item):
    b = (json.dumps(item, separators=(',',':'), ensure_ascii=False)+'\n').encode()
    assert len(b) < 2**20
    (OUT/name).write_bytes(b)

def geometry():
    e = {(p,q,b-a,a+1) for (p,a),(q,b) in TIES['trim_edges']}
    assert len(e) == len(TIES['trim_edges']) == 246
    assert len(TIES['trim_windows']) == 18
    spans = []
    for p,q,k,a in sorted(e):
        if (p,q,k,a-1) in e:
            continue
        n = 1
        while (p,q,k,a+n) in e:
            n += 1
        spans.append((p,a,q,a+k,n))
    # Independent merge by closed intervals on the second panel.
    merged = []
    windows = sorted((p,q,b-a,b,b+n-1) for p,a,q,b,n in TIES['trim_windows'])
    assert {(p,q,k,j-k+1) for p,q,k,b,h in windows for j in range(b,h+1)} == e
    for (p,q,k), rows in it.groupby(windows, lambda r:r[:3]):
        runs = []
        for *_,b,h in rows:
            if not runs or runs[-1][1]+1 < b:
                runs.append([b,h])
            else:
                runs[-1][1] = max(runs[-1][1],h)
        merged.extend((p,b+1-k,q,b+1,h-b+1) for b,h in runs)
    assert spans == merged and sum(r[4] for r in spans) == 246
    return spans

SPANS = geometry()

def check_deal():
    ref = json.loads(Path('results/work/W671/deck.json').read_text())
    states = [v.S0*pow(16807,k,v.P31)%v.P31 for k in range(1,84)]
    js = [(2*i*a+v.P31)//(2*v.P31) for i,a in zip(range(82,-1,-1),states)]
    assert states[:-1] == ref['raw_draws'] and js[:-1] == ref['j']
    assert [states[n-1] for n in STOPS] == STATES
    d = w.decks()
    assert d['D'] == ref['deck'] == v.replay_deck()
    for n,key in [(9,'D9'),(82,'D')]:
        assert l.deal(n) == (d[key],states[n-1])
        assert d[key][74:] == ref['c0_by_id']
    return {9:d['D9'],82:d['D'],83:d['D']}

DECKS = check_deal()

def openings(rows,start):
    return [[p,q,next(i+start-1 for i,(a,b) in enumerate(zip(rows[p][start:],rows[q][start:])) if a!=b)]
            for p,q in it.combinations(range(9),2)]

def inputs():
    rows = v.load_messages('data/derived/messages.json')
    assert rows == v.load_trigrams('data/derived/trigrams.csv')
    assert sum(map(len,rows)) == 1036
    assert [row[0] for row in rows] == DECKS[9][74:]
    assert all(row[1:3] == [66,5] and all(0<=g<83 for g in row) for row in rows)
    assert openings(rows,1) == TIES['opening_pairs']
    for depth,groups in TIES['opening_tree']:
        prefix = {tuple(rows[i][1:depth+1]) for group in groups for i in group}
        assert len(prefix)==1
        after = [set(rows[i][depth+1] for i in group) for group in groups]
        assert all(len(a)==1 for a in after) and len(set.union(*after))==len(groups)
    for p,a,q,b,n in SPANS:
        assert 3<=a<=len(rows[p])-n and 3<=b<=len(rows[q])-n
    for B in DECKS.values():
        for start,row in it.product([1,3],rows):
            y = s.sd_trace(B,row[start:],s.first_prev(B,start))
            assert w.y_sd(B,row,start) == (y,None)
            assert w.enc_sd(B,y,start,row[:start])==row
    return rows

@lru_cache(None)
def book(lang):
    file = 'english_pg5186' if lang=='EN' else 'finnish_pg7000'
    return v.normalise('data/reference_texts/kalevala_'+file+'.txt',lang=='FI')

def packet(lang,start,lengths,r):
    # Work in body coordinates with a dummy c0, irrespective of frame.
    src,alpha = book(lang)
    parent = {(p,i):(p,i) for p,n in enumerate(lengths) for i in range(1,n)}
    def root(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for key in ('prefix_edges','trim_edges'):
        for (p,i),(q,j) in TIES[key]:
            u,vv = root((p,i+1)),root((q,j+1))
            parent[max(u,vv)] = min(u,vv)
    for p,q,n in TIES['opening_pairs']:
        assert all(root((p,i))==root((q,i)) for i in range(1,n+1))
        assert root((p,n+1)) != root((q,n+1))
    for tries in range(1,10001):
        vals = {}
        plain = []
        for p,n in enumerate(lengths):
            a = r.randrange(len(src)-(n-1)+1)
            plain.append([None]+[vals.setdefault(root((p,i)),src[a+i-1]) for i in range(1,n)])
        if openings(plain,1)==TIES['opening_pairs']:
            break
    else:
        raise RuntimeError('opening differences')
    for p,a,q,b,n in SPANS:
        assert plain[p][a:a+n]==plain[q][b:b+n]
    return [t[start:] for t in plain],tries

def internal(texts,lang,B,start,r):
    for tries in range(1,1001):
        key = nc.make_key('NC100',len(book(lang)[1]),r)
        if all(B[key['slots'][t[0]]] != s.first_prev(B,start) for t in texts):
            break
    else:
        raise RuntimeError('first bar')
    cards = [nc.encode('NC100',key,t,list(B),B,{})[0] for t in texts]
    assert all(not nc.has_double(z) for z in cards)
    return cards,tries,key

def mask_rows(stop,delay,width,typ,n):
    # Slow independent implementation from the matched stop, no absolute cache.
    state = STATES[STOPS.index(stop)] * pow(l.G,delay,l.P) % l.P
    m = list(range(width))
    for _ in range(n):
        q = list(range(width))
        for i in range(width-1,0,-1):
            state,j = l.draw(state,i+1)
            q[i],q[j] = q[j],q[i]
        m = [q[x] for x in m] if typ>=2 else q
        yield [m.index(x) for x in range(width)] if typ%2 else m

def print_cards(B,start,cards,width,masks):
    bar = s.first_prev(B,start)
    if width==83:
        return [[m[g] for m,g in zip(masks,z)] for z in cards]
    return [s.sd_encode(B,[m[y] for m,y in zip(masks,s.sd_trace(B,z,bar))],bar) for z in cards]

def undo(B,start,prints,width,masks):
    bar = s.first_prev(B,start)
    traces = prints if width==83 else [s.sd_trace(B,g,bar) for g in prints]
    rows = [[m.index(x) for m,x in zip(masks,z)] for z in traces]
    return rows if width==83 else [s.sd_encode(B,z,bar) for z in rows]

def conflicts(z,start,spans=SPANS):
    counts = []
    for p,a,q,b,n in spans:
        x = z[p][a-start:a-start+n]
        y = z[q][b-start:b-start+n]
        assert len(x)==len(y)==n
        left = right = 0
        for i,j in it.combinations(range(n),2):
            left += x[i]==x[j] and y[i]!=y[j]
            right += x[i]!=x[j] and y[i]==y[j]
        assert (left+right==0)==(v.sigma_extent(x,y,0)['L']==n)==(v.iso_extent(x,y,0)[0]==n)
        counts.extend((left,right))
    return counts

def nulls(rows):
    for i in range(8):
        perm = rng('labels',i).sample(range(83),83)
        yield 'labels'+str(i),[[g[0]]+[perm[x] for x in g[1:]] for g in rows],DECKS
    for i in range(8):
        # One shared permutation of the 74 slots, applied separately to each B.
        perm = rng('heads',i).sample(range(74),74) + list(range(74,83))
        yield 'heads'+str(i),rows,{k:[B[j] for j in perm] for k,B in DECKS.items()}

def flat(rows):
    return bytes(it.chain.from_iterable(rows))

def native(name='clock'):
    a = ct.CDLL(str(TMP/(name+'.dylib')))
    a.init.argtypes = [ct.c_char_p,ct.c_int,ct.c_int]
    a.init(flat(SPANS),len(SPANS),len(FAMILIES))
    a.scan.argtypes = [ct.c_int]*6+[ct.c_char_p,ct.c_char_p,ct.c_char_p,ct.c_void_p,ct.c_void_p]
    a.fork.argtypes = [ct.c_int]*5+[ct.c_char_p]*2+[ct.c_void_p]
    return a
