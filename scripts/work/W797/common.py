"""Public inputs, interval conventions and W783-compatible phase scans."""
from pathlib import Path
import array
import ctypes as ct
import hashlib
import itertools as it
import json
import random
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'W783'))
import fresh as f

OUT = Path('results/work/W797')
TMP = Path('generated/work_W797')
L = (1<<26)+2594
N = 2147483646
P = N+1
WIDTH = 1<<24
SMALL = 1<<20
CELLS = ('D9.W','D9.I','D.W','D.I')
ROUTES = ('forward','reverse')
BLOCK = (81*1024,81*1024-137)
CHUNKS = [(x,min(x+WIDTH,N)) for x in range(L,N,WIDTH)]
SEQ = f.SEQ
ORDER = [j+1 for j in f.ORDER]

def rng(*s):
    return random.Random('/'.join(map(str,('797',)+s)))

def utc():
    return subprocess.check_output(['date','-u','+%Y-%m-%dT%H:%M:%SZ'],text=True).strip()

def dump(name,d):
    raw = (json.dumps(d,separators=(',',':'))+'\n').encode()
    assert len(raw)<2**20
    (OUT/(name+'.json')).write_bytes(raw)

def read(name):
    return json.loads((OUT/(name+'.json')).read_bytes())

def state(h):
    return 234899046*pow(16807,h,P)%P

def aliases(cell,h):
    for stop,start in it.product(([9] if cell<2 else [82,83]),(1,3)):
        d=(h-stop-(32-start)*81)%N
        assert state(h)==state(stop)*pow(16807,d+(32-start)*81,P)%P
        yield stop,start,d

def pair_ranks(rows,decks,which):
    return [(f.rank if which==0 else f.physical_rank)(decks[stop],rows)
            for stop in (9,82)]

def signature(x):
    return hashlib.sha256(x).hexdigest()

def encode(words):
    a=array.array('Q',sorted(words))
    assert a.itemsize==8
    if sys.byteorder!='little':
        a.byteswap()
    return a.tobytes()

def decode(raw):
    a=array.array('Q')
    a.frombytes(raw)
    if sys.byteorder!='little':
        a.byteswap()
    return a

def totals(buf):
    return [list(buf[i:i+32]) for i in range(0,128,32)]

class Scanner:
    def __init__(self,which):
        self.which=which
        self.lib=ct.CDLL(str(TMP/(ROUTES[which]+'.dylib')))
        self.lib.load.argtypes=[ct.c_char_p]*3+[ct.c_int]
        self.lib.sweep.argtypes=[ct.c_int64,ct.c_int,ct.c_void_p,ct.c_void_p]
        self.buf=(ct.c_uint64*(4*max(BLOCK)))()

    def load(self,packets):
        assert len(packets)==2
        data=b''.join(f.flat(rows) for rows in packets)
        assert self.lib.load(data,bytes(map(len,packets[0])),f.flat(SEQ),2)==2

    def scan(self,left,right,deadline=float('inf')):
        assert 0<right-left<=WIDTH
        counts=(ct.c_uint64*128)()
        hits=[]
        a,b=left,right
        while a<b:
            if time.monotonic()>=deadline:
                raise TimeoutError('Incomplete chunk')
            n=min(b-a,BLOCK[self.which])
            if self.which:
                b-=n
                pos=b
            else:
                pos=a
                a+=n
            nh=self.lib.sweep(pos,n,counts,self.buf)
            assert 0<=nh<=4*n
            hits.extend(self.buf[:nh])
        rows=totals(counts)
        for q in rows:
            assert q[0]==right-left
            assert q[16]==sum_interval(left,right)
            assert all(i>=j for i,j in zip(q[:15],q[1:16]))
        return rows,encode(hits)

def sum_interval(a,b):
    if b>N:
        return sum_interval(a,N)+sum_interval(0,b-N)
    return (a+b-1)*(b-a)//2

def physical(B,start,wire,masks):
    """Literal omission on both sides, then print again without rank algebra."""
    bar=B[0] if start==1 else 5
    table={x:[u for u in B if u!=x] for x in B}
    cards=[]
    for row in wire:
        x=y=bar
        z=[]
        for m,g in zip(masks,row[start:]):
            y=table[y][m.index(table[x].index(g))]
            z.append(y)
            x=g
        assert len(z)==len(row)-start
        x=y=bar
        for m,g,v in zip(masks,row[start:],z):
            x=table[x][m[table[y].index(v)]]
            assert x==g
            y=v
        cards.append(z)
    return cards

def allowed(xs,ys):
    return all((a==c)==(b==d) for (a,b),(c,d) in it.combinations(zip(xs,ys),2))

def full_maps(z,start):
    return [allowed(z[p][a-start:a-start+n],z[q][b-start:b-start+n])
            for p,a,q,b,n in SEQ]

def local_maps(yy,h,mode):
    # W783's slow masks start at a deal stop, with a delay to reach c32.
    slots,passed=f.local(yy,h,mode)
    flags=[]
    for p,a,q,b,n in SEQ:
        z=[(x,y) for x,y in zip(slots[p][a:a+n],slots[q][b:b+n])
           if x is not None and y is not None]
        flags.append(allowed([x for x,y in z],[y for x,y in z]))
    assert (flags+[False]).index(False)==passed
    return slots,flags

def flags_word(h,cell,flags):
    return h*32+cell*8+sum(int(x)<<i for i,x in enumerate(flags[:3]))
