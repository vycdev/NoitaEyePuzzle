"""Public inputs, rank events and C++ interface. Run with python3 -B."""
import array
import csv
import ctypes as C
import functools
import hashlib
import json
import re
import sys
import time
import unicodedata
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / 'results/work/W742'
TMP = ROOT / 'generated/work_W742'
if '--checked' in sys.argv:
    TMP /= 'checked'
sys.path.insert(0,str(HERE.parent/'W709'))
import w709lib as W
import indep
sys.path.insert(0,str(HERE))
P = 2147483647
M = 82
WORDS = W.KEYWORDS
I,V = C.c_int,C.c_void_p
lib = C.CDLL(str(TMP/'screen.so'))
lib.screen.argtypes = [I,I,I,I,V,I,V,V,V,V,I,V,V,V,C.c_double]
lib.screen.restype = I
assert __debug__ and array.array('i').itemsize == 4


def digest(b):
    return hashlib.sha256(b).hexdigest()


def save(file, obj):
    data=(json.dumps(obj,ensure_ascii=False,indent=1)+'\n').encode()
    assert len(data)<1048576
    (OUT/file).write_bytes(data)


def inputs():
    receipt={}
    for file in ('messages.json','trigrams.csv','W671_deck.json','kalevala_english_pg5186.txt','kalevala_finnish_pg7000.txt'):
        path=ROOT/W.REPO_PATHS[file]
        assert W.dpath(file)==path
        receipt[str(path.relative_to(ROOT))]=digest(path.read_bytes())
    wires=W.load_wires()
    copy=[[] for _ in range(9)]
    with W.dpath('trigrams.csv').open() as f:
        for row in csv.DictReader(f):
            a,b,c=map(int,row['digits_base5'])
            copy[W.NAMES.index(row['message'])].append(25*a+5*b+c)
    assert wires==copy
    ref=json.loads(W.dpath('W671_deck.json').read_text())
    assert (ref['p'],ref['initial_state'],ref['multiplier'])==(P,234899046,16807)
    b=list(range(83))
    for j in range(1,84):
        s=234899046*pow(16807,j,P)%P
        i=83-j
        target=indep.rounded(s,i+1)
        if i:
            assert ref['raw_draws'][j-1]==s and ref['j'][j-1]==target
        b[i],b[target]=b[target],b[i]
        if j in (9,82,83):
            assert b[74:]==[w[0] for w in wires]==ref['c0_by_id']
            assert s=={9:W.STOP9,82:W.STOP82,83:W.SINGLE}[j]
            assert tuple(b)==W.decks()['D9' if j==9 else 'D']
    assert b==ref['deck'] and all(w[1:3]==[66,5] for w in wires)
    for i,t in [(0,24),(6,20)]:
        assert len({tuple(w[1:t+1]) for w in wires[i:i+3]})==1
        assert len({w[t+1] for w in wires[i:i+3]})==3
    return (wires[0],wires[6]),receipt


@functools.lru_cache(None)
def source(lang):
    alphabet=W.ALPHA[lang]
    raw=W.dpath(('kalevala_english_pg5186.txt','kalevala_finnish_pg7000.txt')[lang]).read_text(encoding='utf-8')
    text=W.normalize_text(raw,alphabet)
    assert re.sub('[^'+alphabet[:-1]+']+',' ',unicodedata.normalize('NFC',raw).upper()).strip()==text
    data=bytes(map(alphabet.index,text))
    starts=array.array('i',(i for i in range(len(text)-63) if i==0 or data[i-1]==len(alphabet)-1))
    assert list(starts)==[m.start() for m in re.finditer(r'\S+',text) if m.start()+64<=len(data)]
    return data,starts,dict(characters=len(data),starts=len(starts),last=starts[-1],
                            normalized=digest(text.encode()))


def settings():
    for lang in (0,1):
        for d,stop in (('D9',W.STOP9),('D',W.STOP82),('D',W.SINGLE),('D9',None),('D',None)):
            for frame in (1,3):
                for word in WORDS:
                    yield W.Setting(d,stop,frame,lang,'group',word,'rank','key' if stop is None else 'draw')


def label(st):
    return st.label().replace('/group','').replace('/rank','')


class Packet(NamedTuple):
    n:int
    A:int
    k:bytes
    y:bytes
    q:bytes
    reset:int=0

    def head(self,t):
        assert not self.reset and 0<t<=len(self.k)
        return Packet(self.n,self.A,self.k[:t],self.y[:t],self.q[:t*(self.n+1)])

    def pair(self,other):
        assert self[:2]==other[:2] and not self.reset and not other.reset
        return Packet(self.n,self.A,self.k+other.k,self.y+other.y,self.q+other.q,len(self.k))

    def events(self,s):
        assert len(s)==len(self.k)
        ans=[]
        for i,(x,k,y) in enumerate(zip(s,self.k,self.y)):
            a=(k+(s[i-1] if i and i!=self.reset else 0))%self.n
            b=(a+y)%self.n
            ans.append((x,a,b,self.q[i*(self.n+1):(i+1)*(self.n+1)]))
        return ans


def packet(st,glyphs,replay=False):
    pos={x:i for i,x in enumerate(st.B)}
    prev=st.initial_prev()
    s=st.stop
    keys=[];ys=[];rows=[]
    for i,g in enumerate(glyphs):
        assert g!=prev
        if replay:
            k=ord(st.word[i%len(st.word)])%82
            y=[v for v in st.B if v!=prev].index(g)
            if st.sel=='draw':
                s=indep.pm_next(s)
                row=[indep.rounded(s,m) for m in range(1,83)]
            else:
                row=[k%m for m in range(1,83)]
        else:
            k=st.k[i%len(st.k)]
            y=pos[g]-(pos[g]>pos[prev])
            if st.sel=='draw':
                s=W.draw_round(s,1)[0]
                row=[((m-1)*s+P//2)//P for m in range(1,83)]
            else:
                row=[k%m for m in range(1,83)]
        assert st.B[y+(y>=pos[prev])]==g
        keys.append(k);ys.append(y);rows.extend([0]+row)
        prev=g
    return Packet(82,len(st.alpha),bytes(keys),bytes(ys),bytes(rows))


def screen(p,data,starts=(0,),replay=False,full=False,remaining=1500):
    if not isinstance(starts,array.array):
        starts=array.array('i',starts)
    n,A,k,y,q,reset=p
    assert len(k)==len(y)<=128 and len(q)==len(k)*(n+1)
    l=len(starts)
    status=C.create_string_buffer(l)
    bad=C.create_string_buffer(l)
    opts=C.create_string_buffer(l*A*(n+1)) if full else None
    if lib.screen(n,A,len(k),reset,data,l,starts.buffer_info()[0],k,y,q,int(replay),
                  status,bad,opts,remaining)!=l:
        raise TimeoutError
    return status.raw,bad.raw,opts.raw if full else None


def domains(p,s,replay=False):
    assert len(s)==len(p.k) and max(s)<p.A
    status,_,raw=screen(p,s,replay=replay,full=True)
    return status[0],[tuple(m for m in range(1,p.n+1) if raw[x*(p.n+1)+m]) for x in range(p.A)]


def forward(st,book,s,glyphs):
    # W709 forward list simulation and independent circular walk.
    assert sorted(set(book))==list(range(len(st.alpha)))
    st.book=''.join(st.alpha[x] for x in book)
    txt=''.join(st.alpha[x] for x in s)
    assert W.encode(st,txt)==list(glyphs)
    fail,letters=indep.forward_check(st.B,st.book,st.alpha,st.word,'rank',st.sel,
                                     st.stop,st.initial_prev(),glyphs)
    assert fail is None and letters==txt
    p=packet(st,glyphs,True)
    check(p,s,book)


def check(p,s,book):
    assert len(book)==p.n and set(book)==set(range(p.A))
    for x,a,b,q in p.events(s):
        assert book[b]==x
        assert sum(book[(a+d)%p.n]==x for d in range((b-a)%p.n))==q[book.count(x)]
