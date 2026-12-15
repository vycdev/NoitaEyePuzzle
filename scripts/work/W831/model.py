"""Shared interfaces to the W818 decision, plus independent draw arithmetic."""
import ctypes as C
from collections import Counter
import hashlib
from functools import lru_cache
import itertools as it
import json
from pathlib import Path
import random
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'W818'))
import decision as d
import practice as pr
import timing as tm
import counts
import holes
import tracks

c,w=d.c,d.w
TMP=Path('generated/work_W831')
OUT=Path('results/work/W831')
for module in (c,tm,counts,holes):
    module.TMP=TMP
RULES=list(it.product((1,82),'RF',(4,5,6)))
STREAMS=list(it.product(d.CELLS,RULES))
P=2147483647
FIELDS='nodes bar map skipped_required forbidden_start repeated_clash interior exits prefixes tables codes'.split()

def rng(*args):
    return random.Random('831/'+'/'.join(map(str,args)))

def save(name,data):
    b=(json.dumps(data,separators=(',',':'))+'\n').encode()
    assert len(b)<2**20
    (OUT/(name+'.json')).write_bytes(b)

def read(name):
    return json.loads((OUT/(name+'.json')).read_text())

def digest(obj):
    return hashlib.sha256(json.dumps(obj,separators=(',',':')).encode()).hexdigest()

def name(rule):
    j,m,q=rule
    return str(j)+m+str(q)

@lru_cache(None)
def bins(stop,h,rule,n=83):
    # A. Follow the generator through every call including unused shuffles.
    j,m,q=rule
    assert 1<=j<n and m in 'RF'
    x=234899046
    for _ in range(stop):x=(16807*x)%P
    out=[]
    for t in range(h):
        for i in range(1,n):
            x=(16807*x)%P
            if i==j:
                out.append(((q-1)*x+P//2)//P if m=='R' else (q*x)//P)
    return bytes(out)

@lru_cache(None)
def bins2(stop,h,rule,n=83):
    # B. Jump straight to each requested state. Find the interval by
    # comparing products, avoiding the first implementation's rounding.
    j,m,q=rule
    vals=[]
    for t in range(h):
        s=pow(16807,stop+(n-1)*t+j,P)*234899046%P
        if m=='F':
            v=sum(q*s>=k*P for k in range(1,q))
        else:
            v=sum(2*(q-1)*s>=(2*k-1)*P for k in range(1,q))
        vals.append(v)
    return bytes(vals)

def calendar(tab,b):
    tr=[]
    while len(tr)<len(b):
        pos=len(tr)
        length=tab[b[pos]]
        assert 2<=length<=16
        tr.extend([pos]*length)
    return tr[:len(b)],len(tr)-len(b)

def partial(tab,b,tr):
    return sum((tab[k]-1)<<(4*k) for k in {b[s] for s in tr})

def decode(code,q):
    return [1+((code>>(4*k))&15) if (code>>(4*k))&15 else 0 for k in range(q)]

def pack(g,spans,cell,blocked,n=83):
    stop,frame,inv=cell
    return len(g),bytes(map(len,g)),w.flat(g),len(spans),w.flat(spans),n,stop,inv,blocked

@lru_cache(None)
def native():
    a=tm.lib('calendar')
    i=C.c_int
    p=C.c_char_p
    a.tables.argtypes=[i,i,p,p,i,p,i,i,i,i,i,p,i,p,p,C.c_double,C.c_void_p]
    a.export_codes.argtypes=[C.c_void_p]
    return a

def solve(data,b,q,route,proj=None,cap=16,budget=30):
    assert route in (0,1,2) and len(b)==max(data[1]) and max(b)<q<=16
    assert (cap-1)**q<2**64
    allowed=bytearray([1]*len(b))
    required=bytearray(len(b))
    if proj is not None:
        for i in range(proj['first'],proj['last']+1):
            allowed[i]=i in proj['possible']
        for i in proj['mandatory']:required[i]=1
    out=(C.c_uint64*len(FIELDS))()
    status=native().tables(route,*data,q,b,cap,bytes(allowed),bytes(required),budget,out)
    assert status==0,(route,status)
    res=dict(zip(FIELDS,out))
    buf=(C.c_uint64*res['codes'])()
    native().export_codes(buf)
    codes=sorted(buf)
    assert len(set(codes))==len(codes)
    assert sum((cap-1)**decode(code,q).count(0) for code in codes)==res['tables']
    return res,codes

def verify(wire,decks,cell,tr,expected=None,exceptions=True):
    stop,frame,inv=cell
    rec=d.replay(wire,decks,cell,tr,2,expected)
    z=d.undo(wire,cell,tr)
    assert rec and tracks.extend(z,frame)
    if exceptions:
        groups,_=holes.locations(frame)
        spans=d.runs(frame,1)
        hits=[]
        for i,coords in enumerate(groups):
            group=set(coords)
            if holes.ok(z,spans,group):
                assert d.check_slots(z,d.edges(frame),1,holes=group)
                hits.append(i)
        rec['single']=hits
    return rec

def controls(rows):
    for i in range(8):
        f=rng('labels',i).sample(range(83),83)
        yield 'labels'+str(i),[[r[0]]+[f[x] for x in r[1:]] for r in rows],w.DECKS
    for i in range(8):
        f=rng('heads',i).sample(range(74),74)+list(range(74,83))
        yield 'heads'+str(i),rows,{k:[a[i] for i in f] for k,a in w.DECKS.items()}

def preflight():
    rows=d.inputs()
    for frame in (1,3):
        d.check_prefix(rows,frame)
        assert len(tracks.basis(frame))==5 and len(d.runs(frame,2))==9
        assert len(holes.locations(frame)[0])==85
        assert all(rows[p][1:n+1]==rows[q][1:n+1] for p,q,n in w.TIES['opening_pairs'])
    for stop,frame,inv in d.CELLS:
        h=max(map(len,rows))-frame
        assert c.masks(stop,inv,h)==c.generic(stop,inv,h,83,82)
        for rule in RULES:
            assert bins(stop,h,rule)==bins2(stop,h,rule)
    return rows
