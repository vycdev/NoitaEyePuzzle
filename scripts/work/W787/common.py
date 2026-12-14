"""Public inputs, physical replay and interfaces to the two decision methods."""
import ctypes as C
import itertools as it
import json
from pathlib import Path
import random
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
assert Path.cwd() == HERE.parents[2] and __debug__
sys.path[:0] = [str(HERE.parent/f'W{n}') for n in (725,733,763)]
import model as M
import shared as S
import w763lib as V

OUT = Path('results/work/W787')
TMP = Path('generated/work_W787')
CELLS = list(M.cells([3]))
CLASSES = {lang: (V.VOWELS[lang+str(len(a))],)+M.KEYWORDS
           for lang,a in zip(('EN','FI'), M.ALPHA.values())}
CAP = 2_000_000


def rng(arm):
    return random.Random('787:'+arm)


def save(name, value):
    data = json.dumps(value, separators=(',',':'), ensure_ascii=False).encode()+b'\n'
    assert len(data) < 1<<20
    (OUT/(name+'.json')).write_bytes(data)
    print(name,len(data),round(time.process_time(),3),flush=True)


def books():
    out = {}
    check = list(M.books())
    for i,(lang,(text,alpha,idx)) in enumerate(S.sources().items()):
        assert (i,text)==check[i][:2] and alpha==V.L.ALPHA[lang+str(len(alpha))]
        starts = np.array([j for j in range(len(text)-63)
                           if not j or text[j-1]==' '],dtype=np.int32)
        assert np.array_equal(starts,idx)
        codes = text.translate(str.maketrans({c:j for j,c in enumerate(alpha)})).encode('ascii')
        classes = [bytes(int(c in key) for c in alpha) for key in CLASSES[lang]]
        assert all(not m[-1] for m in classes) and len(set(classes))==9
        out[lang]=(codes,idx,classes)
    return out


def reconstruct(cell):
    # Independent random access draws, no cursor shared with W725.
    p=2147483647
    def draw(n,j):
        s=234899046*pow(16807,j,p)%p
        return (2*s*(n-1)+p)//(2*p)
    stop=M.STOPS[cell.stop]
    B=list(range(83))
    for j in range(1,stop+1):
        i=83-j
        a=draw(i+1,j)
        B[i],B[a]=B[a],B[i]
    assert bytes(B)==cell.B
    rows=[]
    for b in range(2):
        r=list(range(82))
        for i in range(81,0,-1):
            a=draw(i+1,stop+81*b+82-i)
            r[i],r[a]=r[a],r[i]
        rows.append(bytes(r))
    assert tuple(r if cell.direction=='g' else bytes(map(r.index,range(82))) for r in rows)==cell.rows
    s=234899046*pow(16807,stop+162,p)%p
    tape=bytearray()
    for j in range(64):
        s,b=M.draw_round(s,2)
        assert b==draw(2,stop+163+j)
        tape.append(b)
    return rows, bytes(tape)


ROWS={c.name:reconstruct(c) for c in CELLS}


def physical(c,head,text,member,columns,bits):
    # Rebuild from unmodified forward shuffles, move the actual cards.
    raw=ROWS[c._replace(width=3).name][0]
    prev=c.B[0] if c.start==1 else head[-1]
    out=bytearray(head)
    history=[]
    for t,x in enumerate(text):
        row=list(c.B)
        row.remove(prev)
        for old in history:
            p=raw[old ^ bits[t]]
            if c.direction=='g':
                row=[row[i] for i in p]
            else:
                new=[None]*82
                for i,v in enumerate(row):
                    new[p[i]]=v
                row=new
        prev=row[columns[x]]
        out.append(prev)
        history=(history+[member[x]])[-c.width:] if c.width else []
    return bytes(out)


def tables(c,wire):
    # A: W725 inverse permutations on W721 stable ranks.
    typ=('SD',f'c{c.start}')
    y=S.w21.y_sd(list(c.B),list(wire),c.start)[0]
    assert S.w21.enc_sd(list(c.B),y,c.start,list(wire[:c.start]))==list(wire)
    maps=M.tables(c)
    a=bytearray(32*len(y))
    # B: compute the position of each observed card, then trace that
    # position through successive physical row operations.
    raw=ROWS[c.name][0]
    step=[bytes(map(p.index,range(82))) if c.direction=='g' else p for p in raw]
    pos=list(map(c.B.index,range(83)))
    prev=c.B[0] if c.start==1 else wire[2]
    b=bytearray(16*len(y))
    for t,g in enumerate(wire[c.start:]):
        z=pos[g]-int(pos[g]>pos[prev])
        assert z==y[t] and prev!=g
        prev=g
        depth=min(t,3)
        for hist in it.product(range(2),repeat=depth):
            back=sum(v<<(3-depth+i) for i,v in enumerate(hist))
            for switch in (0,1):
                h=1
                r=z
                for v in hist:
                    h=h*2+v
                    r=step[v^switch][r]
                ah=h^(((1<<depth)-1)*switch)
                a[t*32+h*2+switch]=maps[ah][y[t]]
                b[t*16+back*2+switch]=r
                assert r==maps[ah][y[t]]
    if wire[2]==5 or c.start==1:
        assert S.inverse(list(c.B),typ,list(wire))==y==list(M.slots(c,wire))
    return bytes(a),bytes(b)


def events(arm,text,member,tab):
    e=bytearray()
    for t,x in enumerate(text):
        hist=[member[y] for y in text[max(t-3,0):t]]
        if arm=='clauses':
            h=1
            for b in hist:
                h=h*2+b
            i=t*32+h*2
        else:
            i=t*16+sum(b<<(3-j) for j,b in enumerate(reversed(hist)))
        e.extend((x,t,tab[i],tab[i+1]))
    return bytes(e)


def evaluate(e,tape):
    columns={}
    assigned={}
    for x,t,a,b in zip(e[::4],e[1::4],e[2::4],e[3::4]):
        z=b if tape[t] else a
        if columns.setdefault(x,z)!=z or assigned.setdefault(z,x)!=x:
            return None
    return columns


def replay(c,wires,texts,member,e,tape):
    cols=evaluate(e,tape)
    assert cols is not None
    for wire,text in zip(wires,texts,strict=True):
        assert physical(c,wire[:c.start],text,member,cols,tape)==wire[:c.start+len(text)]


class Engine:
    def __init__(self,name):
        self.name=name
        self.j=int(name=='domains')
        self.lib=C.CDLL(str(TMP/(name+'.dylib')))
        self.lib.scan.argtypes=[C.c_char_p,C.c_void_p,C.c_int,C.c_char_p,
                                C.c_char_p,C.c_char_p,C.c_void_p]
        self.lib.scan.restype=None
        self.lib.decide.argtypes=[C.c_char_p,C.c_int,C.c_int,C.POINTER(C.c_uint64)]
        self.lib.decide.restype=C.c_int

    def scan(self,book,starts,m,tab,tape):
        assert starts.dtype==np.int32 and starts.flags.c_contiguous
        assert len(tape)==64 and len(tab)==(1024 if self.j else 2048)
        out=np.empty((len(starts),2),np.uint8)
        self.lib.scan(book,starts.ctypes.data,len(starts),m,tab,tape,out.ctypes.data)
        return out

    def decide(self,e,n):
        bits=C.c_uint64()
        if self.lib.decide(e,len(e)//4,n,C.byref(bits)):
            sol=bytes((bits.value>>i)&1 for i in range(n))
            assert evaluate(e,sol) is not None
            return sol
        return None
