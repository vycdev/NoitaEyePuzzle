"""Use W805's W785 imports with all writes redirected. Run from repository root with -B."""
import ctypes as ct
import hashlib
import json
from pathlib import Path
import random
import sys
import types
from functools import lru_cache

HERE = Path(__file__).resolve().parent
TMP = Path('generated/work_W819')
OUT = Path('results/work/W819')
src = HERE.parent/'W805/common.py'
C = types.ModuleType("w805")
C.__file__ = str(src)
code = src.read_text().replace('work_W805', 'work_W819').replace('results/work/W805', 'results/work/W819')
exec(compile(code, str(src), 'exec'), C.__dict__)
assert C.I.TMP == TMP.resolve() and C.I.OUT == OUT.resolve()
I, W, V, L, X = C.I, C.W, C.V, C.L, C.X
sys.path.insert(0,str(HERE.parent/'W783'))
import core as K
import controls as CC
import source_replay as SR
D = bytes(W.D)
SIZES = bytes(L)
N = max(L)
TOTAL = sum(L)
assert K.DECKS[82] == K.DECKS[83] == W.D
M, BASE = 2147483647, 234899046
MENU = [(82,0),(82,1),(83,0),(83,1)]
dll = ct.CDLL(str(TMP/'cards.dylib'))
dll.orders.argtypes = [ct.c_longlong,ct.c_int,ct.c_int,ct.c_void_p]
dll.orders.restype = None
dll.convert.argtypes = [ct.c_char_p,ct.c_char_p,ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p]

def rng(*items):
    return random.Random(':'.join(map(str,('W819',)+items)))

def save(name, item):
    raw = json.dumps(item, separators=(',',':'), ensure_ascii=False, allow_nan=False).encode()+b'\n'
    assert len(raw) < 2**20
    (OUT/name).write_bytes(raw)

def cut(data):
    i=0
    rows=[]
    for n in L:
        rows.append(data[i:i+n])
        i+=n
    assert len(data)==i
    return rows

@lru_cache(maxsize=12)
def masks(state,stop):
    arr=ct.create_string_buffer(82*N)
    dll.orders(state,stop,N,arr)
    # Independent jump, W783 fresh masks or W720 draws from an unrelated state.
    if state==BASE and stop in (82,83):
        ref=list(K.mask_rows(stop,0,82,0,N))
    else:
        s=state*pow(16807,stop,M)%M
        ref=[]
        for _ in range(N):
            row=list(range(82))
            for i in range(81,0,-1):
                s,j=K.l.draw(s,i+1)
                row[i],row[j]=row[j],row[i]
            ref.append(row)
    q=[bytes(x) for x in ref]
    assert b''.join(q)==arr.raw
    return arr.raw,q

@lru_cache(maxsize=4)
def lists(d):
    assert len(d)==len(set(d))==83
    return [d.replace(bytes([c]),b'') for c in range(83)]

def literal(rows,d,q,back):
    # Physical deletion in two separate decks. Search for ranks by value.
    decks=lists(d)
    result=[]
    for row in rows:
        a=b=d[0]
        dest=bytearray()
        for g,perm in zip(row,q):
            rank=decks[a].index(g)
            k=perm.index(rank) if back else perm[rank]
            a,b=g,decks[b][k]
            dest.append(b)
        result.append(bytes(dest))
    return result

def convert(rows,d,state,setting,undo=False):
    stop,inverse=setting
    raw,q=masks(state,stop)
    src=b''.join(rows)
    assert list(map(len,rows))==L
    buf=ct.create_string_buffer(TOTAL)
    back=inverse^undo
    ok=dll.convert(d,raw,back,SIZES,src,buf)
    if not ok:
        assert any(row[0]==d[0] for row in rows)
        return None
    out=cut(buf.raw)
    assert out==literal(rows,d,q,back)
    assert literal(out,d,q,not back)==rows
    return out

def find(rows):
    hits=C.scan(rows) # sliding and canonical 25-card starts, compare full lists
    count=len({(p,q,b-a) for p,a,q,b,n,r in hits})
    assert count==X.metrics(hits)[0]
    return count,sorted(hits)

def search(rows,d=D,state=BASE,extra=False):
    out=[]
    for setting in MENU:
        u=convert(rows,d,state,setting,True)
        count,hits=find(u) if u else (-1,[])
        if extra and u:
            assert hits==sorted(X.scan(u,True))
        out.append((count,hits))
    return out

def check():
    info=I.check_inputs()
    assert K.inputs()==I.E and list(D)==info['D']
    assert all(len(t)==N for t in [masks(BASE,s)[1] for s in (82,83)])
    info['scan']=X.controls()
    # Direct W783 functions, independent of both SD implementations.
    for j,(s,inv) in enumerate(MENU):
        r=rng('test',j)
        z=[]
        for n in L:
            row=[D[0]]
            for _ in range(n):
                row.append(r.choice(lists(D)[row[-1]]))
            z.append(row[1:])
        masks783=list(K.mask_rows(s,0,82,inv,N))
        g=CC.print_cards(W.D,1,z,82,masks783)
        assert not CC.stats(z,1,D[0])[1]
        assert CC.undo(W.D,1,g,82,masks783)==z
        wire=convert(list(map(bytes,z)),D,BASE,(s,inv))
        assert wire==list(map(bytes,g))
        assert convert(wire,D,BASE,(s,inv),True)==list(map(bytes,z))
        assert convert(wire,bytes([wire[0][0]])+D.replace(wire[0][:1],b''),BASE,(s,inv),True) is None
    return info
