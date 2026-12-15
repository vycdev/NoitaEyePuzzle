"""Inputs, checks and bindings for W798. Run from the repository root with -B."""
import ctypes as C
import functools
import itertools
import json
import random
import sys
import types
from pathlib import Path
from typing import NamedTuple

BASE = Path(__file__).resolve().parents[3]
OUT = BASE/'results/work/W798'
TMP = BASE/'generated/work_W798'
WORK = BASE/'scripts/work'
sys.path[:0] = [str(WORK/w) for w in ('W714','W709','W767')]
import inputs as I
from search import Budget, Cap
import w709lib as K
import w767lib as edits

# W777 creates directories and populates other inputs on import. Reuse
# only the self-contained cycle counter and sampler without those effects.
bank_file = WORK/'W777/model.py'
bank_code = bank_file.read_text()
bank_api = types.ModuleType('bank_api')
bank_api.lru_cache = functools.lru_cache
exec(compile(bank_code[bank_code.index('def cycles('):bank_code.index('def exhaust(')],
             str(bank_file),'exec'),vars(bank_api))
banks = functools.lru_cache(None)(bank_api.Banks)
ROOT = random.Random(798).getrandbits(128)

def rng(tag):
    return random.Random(f'W798/{ROOT}/{tag}')

def save(name,data):
    raw = json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()+b'\n'
    assert len(raw)<1<<20
    (OUT/name).write_bytes(raw)

@functools.lru_cache(None)
def books():
    out = {}
    for q,(lang,text,starts,meta) in enumerate(I.books()):
        alpha = K.ALPHA[q]
        raw = (BASE/K.REPO_PATHS[('kalevala_english_pg5186.txt','kalevala_finnish_pg7000.txt')[q]]).read_text()
        assert bytes(map(alpha.index,K.normalize_text(raw,alpha)))==text
        assert starts==[i for i in range(len(text)-63) if i==0 or text[i-1]==len(alpha)-1]
        meta.pop('restricted_last')
        meta['null_last']=starts[999]
        out[len(alpha)] = (text,starts,meta)
    return out

@functools.lru_cache(None)
def orders(a):
    alphabet = K.ALPHA[int(a==30)]
    assert len(alphabet)==a
    rows=[]
    for key in ('',)+K.KEYWORDS:
        u=''.join(dict.fromkeys(c for c in key+alphabet if c in alphabet))
        assert u==''.join(sorted(alphabet,key=(key+alphabet).index))
        rows.append(u)
    return rows

class Model(NamedTuple):
    b: bytes
    s: bytes
    x: bytes
    y: bytes

    def pack(self,wire):
        n,a=len(self.b),len(self.x)
        assert len(wire)==2 and len(self.y)==a and len(self.s)==n
        assert max(map(len,wire))<=64
        return bytes((n,a))+b''.join(self)+b''.join(w.ljust(64,b'\0') for w in wire)

@functools.lru_cache(None)
def menu(a):
    settings={}
    alpha=orders(a)[0]
    for name,b in I.decks().items():
        fresh,s=K.deal(I.STOPS[name])
        assert bytes(fresh)==b and b==bytes(K.decks()['D9' if name=='D9' else 'D'])
        S,t=I.screen.fy(s)
        Q,u=I.screen.fy(t)
        assert S==bytes(I.replay.shuffled(s)) and Q==bytes(I.replay.shuffled(t))
        assert u==s*pow(K.G,164,K.P)%K.P
        for sign,g in [('+',S),('-',I.inv(S))]:
            for j,order in enumerate(orders(a)):
                x=bytes(Q[order.index(c)] for c in alpha)
                y=bytes(Q[order.index(c)+a] for c in alpha)
                assert len(set(x+y))==2*a
                assert [(x[alpha.index(c)],y[alpha.index(c)]) for c in order]==list(zip(Q[:a],Q[a:2*a]))
                settings[f'{name}{sign}.{j}']=Model(b,g,x,y)
    assert len(settings)==54
    return settings

def messages():
    pair,meta=I.panels()
    rows=list(map(bytes,K.load_wires()))
    assert pair==(rows[0],rows[6])
    for i,j in itertools.combinations(range(9),2):
        lcp=common(rows[i][1:],rows[j][1:])
        assert lcp==(24 if j<=2 else 20 if i>=6 else 9 if i==4 and j>=6 else 5 if i>=3 else 2)
    return rows,meta

def common(x,y):
    return next((t for t,(a,b) in enumerate(zip(x,y)) if a!=b),min(len(x),len(y)))

def packets(rows):
    for arm,n in [('labels',83),('head',74)]:
        for i in range(8):
            rand=rng(f'{arm}/{i}')
            order=bytes(rand.sample(range(n),n))
            head=None
            rr=rows
            if arm=='labels':
                rr=[r[:1]+bytes(order[v] for v in r[1:]) for r in rows]
            else:
                head=order
            assert [r[0] for r in rr]==[r[0] for r in rows]
            assert all(common(r[1:],s[1:])==common(x[1:],y[1:])
                       for (r,x),(s,y) in itertools.combinations(zip(rr,rows),2))
            yield arm+str(i),rr,head
    yield 'restricted',rows,None
    yield 'full',rows,None

def remap(m,head):
    if head is None:
        return m
    d=bytes(m.b[i] for i in head)+m.b[74:]
    assert sorted(d)==list(range(83)) and d[74:]==m.b[74:]
    return m._replace(b=d)

dll=C.CDLL(str(TMP/'search.dylib'))
ptr=C.c_char_p
integer=C.c_int
dll.trial.argtypes=[ptr,ptr,ptr,integer,integer,integer,integer]
dll.trial.restype=integer
dll.split.argtypes=[ptr,ptr,integer,integer,integer]
dll.split.restype=C.c_bool
dll.local.argtypes=[ptr,ptr,C.POINTER(integer),integer,integer,integer,integer,C.c_void_p]
dll.local.restype=None
dll.count_bank.argtypes=[ptr,integer,integer,ptr,C.POINTER(C.c_uint64)]
dll.count_bank.restype=None

def count(s,a,marks=None):
    data=(C.c_uint64*2)()
    dll.count_bank(s,len(s),a,marks or bytes(len(s)),data)
    return data[0]+(data[1]<<64)

def test(spec,x,y,engine,off=False):
    return dll.trial(spec,x,y,len(x),len(y),engine,off)==len(x)+len(y)+1

def screen(spec,book,offsets,side,n,engine):
    result=C.create_string_buffer(len(offsets))
    dll.local(spec,book,offsets,len(offsets),side,n,engine,result)
    return result.raw

TIERS=((24,20),(40,40),(64,64))

def join(spec,wire,text,lists,engine,limit=2_000_000):
    budget=Budget(joins=limit)
    shared=common(*wire)
    pairs=[set() for _ in TIERS]
    split_reject=0
    for i,j in itertools.product(*lists):
        budget.join()
        x,y=text[i:i+64],text[j:j+64]
        if not engine and not dll.split(x,y,24,20,shared):
            split_reject+=1
            continue
        for t,(u,v) in enumerate(TIERS):
            if not test(spec,x[:u],y[:v],engine):
                break
            pairs[t].add((i,j))
    return pairs,budget.joins,split_reject
