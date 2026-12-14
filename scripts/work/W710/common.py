"""Shared input checks and bindings. Run from repository root with python3 -B."""
import csv
import ctypes as C
from hashlib import sha256
import json
import os
from pathlib import Path
import random
import re
import sys
import time

BASE = Path(__file__).resolve().parents[3]
OUT = BASE / 'results/work/W710'
GEN = BASE / 'generated/work_W710/run5'
if os.environ.get('W710_CHECKED') == '1':
    GEN = GEN/'checked'
sys.path.insert(0, str(BASE / 'scripts/work/W692'))
import w692_main as main
import w692_indep as indep

ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
BOOKS = {'EN': ('english_pg5186', ABC), 'FI': ('finnish_pg7000', ABC + 'ÅÄÖ')}
ORDER = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
I, P, S, H = C.c_int, C.c_void_p, C.c_char_p, C.c_int64

def bind(lib, name, args, restype=None):
    f = getattr(lib, name)
    f.argtypes, f.restype = args, restype
    return f

lib = C.CDLL(str(GEN/'stride.dylib'))
check_one = bind(lib, 'check', [I,S,I,I,S,S,S,S,C.POINTER(I)], I)
build = bind(lib, 'build', [S,I], P)
release = bind(lib, 'release', [P])
scan = bind(lib, 'scan', [P,S,I,S,S,H,C.POINTER(H)])

def digest(raw):
    return sha256(raw).hexdigest()

def write(name,obj):
    data = json.dumps(obj,ensure_ascii=False,indent=1).encode()+b'\n'
    assert len(data)<2**20
    (OUT/name).write_bytes(data)

def decks():
    rec=json.loads((BASE/'results/work/W671/deck.json').read_text())
    p=2147483647
    assert (rec['p'],rec['initial_state'],rec['multiplier'])==(p,234899046,16807)
    cards=list(range(83))
    answer={}
    for t,i in enumerate(range(82,0,-1),1):
        s=(234899046*pow(16807,t,p))%p
        j=(2*i*s+p)//(2*p)
        assert rec['i']=='82 down to 1' and [s,j]==[rec[k][t-1] for k in ('raw_draws','j')]
        cards[i],cards[j]=cards[j],cards[i]
        if t in (9,82):
            name='D9' if t==9 else 'D'
            d,st=main.base_deck(name)
            di,_,si=indep.build_rows(name,'I',0)
            assert cards==d==di and s==st.s==si==(1465118639 if t==9 else 278659395)
            assert d[-9:]==main.C0==rec['c0_by_id']
            answer[name]=bytes(d)
    assert cards==rec['deck'] and s==rec['state_after_shuffle']
    assert 16807*s%p==1914101305
    return answer

def packets():
    d=decks()
    rng=random.Random(710)
    yield d
    for _ in range(199):
        priority=list(range(74))
        rng.shuffle(priority)
        out={}
        for name,base in d.items():
            eligible=[j for j in range(74) if base[j] not in (66,5)]
            order=[j for j in priority if j in eligible]
            target=bytearray(base)
            for i,j in zip(eligible,order):
                target[i]=base[j]
            assert sorted(target)==list(range(83))
            assert all(target[i]==base[i] for i in range(83) if i not in eligible)
            out[name]=bytes(target)
        yield out

def book(lang):
    stem,chars=BOOKS[lang]
    path=BASE/f'data/reference_texts/kalevala_{stem}.txt'
    raw=path.read_bytes()
    src=raw.decode().upper()
    text=re.sub('[^'+chars+']+', ' ',src).lstrip()
    codes=bytes((chars+' ').index(x) for x in text)
    # Independent state machine including the W692 terminal separator.
    out=bytearray()
    for c in src:
        if c in chars:
            out.append(chars.index(c))
        elif out and out[-1]!=len(chars):
            out.append(len(chars))
    assert codes==out and len(chars)+1==(27 if lang=='EN' else 30)
    return codes,dict(raw=digest(raw),codes=digest(codes),length=len(text),offsets=len(text)-63)

def panels():
    js=BASE/'data/derived/messages.json'
    tab=BASE/'data/derived/trigrams.csv'
    m=json.loads(js.read_bytes())['messages']
    seq=[bytes(m[k]['values']) for k in ORDER]
    rows={k:{} for k in ORDER}
    with tab.open() as f:
        for r in csv.DictReader(f):
            v=rows[r['message']]
            i=int(r['index'])
            assert i not in v and int(r['digits_base5'],5)==int(r['value'])
            v[i]=int(r['value'])
    assert seq==[bytes(v[i] for i in range(len(v))) for v in rows.values()]
    assert [s[0] for s in seq]==main.C0 and all(s[1:3]==bytes([66,5]) for s in seq)
    return {f:(seq[0][f:f+64],seq[6][f:f+64]) for f in (1,3)},dict(
        json=digest(js.read_bytes()),csv=digest(tab.read_bytes()),lengths=list(map(len,seq)))

def check(deck,prev,w,z,a,b):
    reason=I()
    assert len(a)==len(w)==len(z)<=64 and (b is None or len(b)==len(a))
    depth=check_one(len(deck),deck,prev,len(w),w,z,a,b,C.byref(reason))
    return depth,reason.value

class Index:
    def __init__(self,codes):
        assert min(codes)>=0 and max(codes)<32 and len(codes)>=64
        self.n=len(codes)-63
        self.ptr=build(codes,len(codes))
    def __enter__(self):
        return self
    def __exit__(self,*args):
        release(self.ptr)
    def run(self,deck,prev,w,z,cap=2000000):
        assert len(w)==len(z)==64 and len(deck)==83
        s=(H*(132+5+256))()
        scan(self.ptr,deck,prev,w,z,cap,s)
        local=[]
        for i in (0,66):
            a=s[i:i+66]
            assert sum(a[:65])==self.n
            hist=[x+y for x,y in zip(a[:32],a[32:64])]+[a[64]]
            local.append(dict(domain=a[:32],matching=a[32:64],kept=a[64],
                              longest=max(j for j,k in enumerate(hist) if k),nodes=a[65]))
        assert s[132]==local[0]['kept']*local[1]['kept']
        joint=s[134:137]
        failure=[s[i:i+64] for i in range(137,len(s),64)]
        for t,k in zip((32,48,64),joint):
            assert k+sum(sum(a[:t]) for a in failure)==s[133]
        return dict(local=local,possible=s[132],examined=s[133],cap=s[132]!=s[133],joint=joint,
                    joint_fail=failure if s[133] else [])
