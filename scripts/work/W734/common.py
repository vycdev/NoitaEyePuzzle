"""Shared driver for W734. Run python3 -B from the repository root."""
from collections import Counter
import hashlib
from itertools import combinations, product
import json
from math import comb
import os
from pathlib import Path
from random import Random
import re
import subprocess
import sys
from time import perf_counter
import unicodedata

HERE = Path(__file__).resolve().parent
# W704's core imports W672/replay.py and prepends W672 to sys.path.
# Restore the path afterwards so local modules such as audit resolve here.
previous_paths=sys.path[:]
try:
    sys.path.insert(0,str(HERE.parent/'W704'))
    import core
    from controls import partitions
finally:
    sys.path[:]=previous_paths

ROOT = core.ROOT
TMP = ROOT/'generated/work_W734'
OUT = TMP/'verification' if os.environ.get('W734_REPLAY')=='1' else ROOT/'results/work/W734'
CAP = 30_000_000
LENS = (99,103,118,102,137,124,119,120,114)
FRAMES = (1,3)
MASK = (1<<64)-1


def build(name):
    TMP.mkdir(exist_ok=True,parents=True)
    env = dict(os.environ,TMPDIR=str(TMP),CLANG_MODULE_CACHE_PATH=str(TMP/'modules'))
    subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra',str(HERE/(name+'.cpp')),
                    '-o',str(TMP/name)],check=True,env=env)


def save(name,d):
    OUT.mkdir(exist_ok=True,parents=True)
    data = json.dumps(d,ensure_ascii=False,indent=1)+'\n'
    assert len(data.encode()) < 2**20
    (OUT/(name+'.json')).write_text(data)


def eyes():
    rows = core.packet()
    assert tuple(map(len,rows)) == LENS
    for i,j in combinations(range(9),2):
        a,b = rows[i][1:],rows[j][1:]
        lcp = next(k for k,(x,y) in enumerate(zip(a,b)) if x!=y)
        assert lcp == (24 if j<3 else 2 if i<3 else 20 if i>=6 else
                       9 if i in (4,6,7,8) and j in (4,6,7,8) else 5)
    for c in FRAMES:
        body,p = core.frame(rows,c)
        for r,q in zip(rows,body):
            assert r[:c]+q==r and all(x!=y for x,y in zip([p]+q,q))
    return rows


def corpus(fi):
    alpha = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if fi else '')+' '
    fname = ('english_pg5186','finnish_pg7000')[fi]
    data = (ROOT/'data/reference_texts'/('kalevala_'+fname+'.txt')).read_text()
    clean = re.sub('[^'+alpha[:-1]+']+', ' ', unicodedata.normalize('NFC',data).upper()).strip()
    return alpha,clean


def pack(rows,p):
    return [len(rows),-1 if p is None else p], [x for r in rows for x in [len(r)]+r]


def line(xs):
    return ' '.join(map(str,xs))+'\n'


def request(mode,n,framed,state,hi=None,cap=CAP,budget=4096,groups=None):
    front,wire = pack(*framed)
    if mode==4:
        cap = len(groups)
        for g in groups:
            v = core.mask(g)
            assert v>0
            wire.extend([v&MASK,v>>64])
    return line([mode,n]+front+[state,hi or n,cap,budget]+wire)


def run(text,name='check'):
    return subprocess.check_output([str(TMP/name)],input=text,text=True).splitlines()


def digest(values):
    return hashlib.sha256(line(values).encode()).hexdigest()


def nonzero(a):
    return {str(k):x for k,x in enumerate(a,1) if x}


def parse(lines,n,length,search=False):
    itr = iter(lines)
    def get():
        return list(map(int,next(itr).split()))
    d = {}
    if search:
        cap,nodes,prunes,mass,empty,*sizes = get()
        d.update(capped=bool(cap),nodes=nodes,pruned=prunes,mass=mass,empty=empty)
        assert cap or (mass==2**n and empty==1)
    tested,*free = get()
    assert len(free)==n
    if search:
        assert sizes==free and sum(free)==tested
    d.update(tested=tested,free=nonzero(free))
    for label in ('reset','offset'):
        caps,worst,retries,*a = get()
        assert len(a)==n+length
        passed,fail = a[:n],a[n:]
        assert sum(passed)+caps+sum(fail)==tested
        assert all(x<=y for x,y in zip(passed,free))
        indices = [i for i,f in enumerate(fail) if f]
        d[label] = dict(caps=caps,passes=nonzero(passed),max_draws=worst,
                        retries=retries,first=indices[0] if indices else None,
                        first_count=fail[indices[0]] if indices else 0,
                        last=indices[-1] if indices else None,
                        hist_sha256=digest(fail))
    return d


def census(mode,n,framed,state,**kwargs):
    start=perf_counter()
    d=parse(run(request(mode,n,framed,state,**kwargs)),n,sum(map(len,framed[0])),mode<2)
    d['seconds']=round(perf_counter()-start,6)
    return d


def encode(groups,state,off,sources,prev,stats,budget=4096):
    # Interleaved generation in slot space by W672, no pool projection.
    rows=[]
    for src in sources:
        streams = [core.draws(state,min(g) if off else 0) for g in groups]
        r=[]
        last=prev
        for a in src:
            g=groups[a]
            if len(g)==1 and g[0]==last:
                stats['blocked']+=1
                return None
            for j in range(budget):
                z=g[streams[a](len(g))]
                if z!=last:
                    break
                stats['rejected']+=1
                stats['at_frame' if not r else 'at_repeat']+=1
            else:
                raise TimeoutError
            stats['max_draws']=max(stats['max_draws'],j+1)
            last=z
            r.append(last)
        rows.append(r)
    return rows


def plants(rng):
    for fi in (0,1):
        alpha,text=corpus(fi)
        for stop,c,off,scatter in product(core.STOPS,FRAMES,(0,1),(0,1)):
            b,s=core.decks()[stop]
            sizes=[2]*len(alpha)
            for _ in range(83-sum(sizes)):
                sizes[rng.choice([i for i,w in enumerate(sizes) if w<4])]+=1
            slots=list(range(83))
            if scatter:
                rng.shuffle(slots)
            groups=[]
            for w in sizes:
                groups.append(tuple(sorted(slots[:w])))
                slots=slots[w:]
            src=[]
            for length in LENS:
                j=rng.randrange(len(text)-length)
                src.append([alpha.index(x) for x in text[j:j+length-c]])
            p=b.index(5) if c==3 else None
            yield fi,b,s,c,off,scatter,groups,src,p
