from pathlib import Path
import unicodedata, sys, re, ctypes as c, json, random
from itertools import accumulate
from hashlib import sha256
from collections import Counter
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'scripts/work/W117'))
from screen import read_eyes, BOOKS, PANELS
OUT=ROOT/'results/work/W602'
TMP=ROOT/'generated/work_W602'
W=(97,101,116,100,135,122,117,118,112)

def rng(arm,i):
    return random.Random(int.from_bytes(sha256(f'W602|{arm}|{i}'.encode()).digest(),'big'))

def save(name,obj):
    data=json.dumps(obj,separators=(',',':'))+'\n'
    assert len(data)<1048576
    (OUT/name).write_text(data)

def eyes():
    a,b,pins=read_eyes()
    assert a==b
    ranks=sorted(set().union(*a.values()))
    assert len(ranks)==83
    assert all(a[p][0]==66 for p in PANELS)
    head=ranks.index(66)
    y=[bytes(ranks.index(x) for x in a[p][1:]) for p in PANELS]
    assert tuple(map(len,y))==W and all(legal(head,z) for z in y)
    return head,y,pins

def legal(head,z):
    return head!=z[0] and all(x!=y for x,y in zip(z,z[1:]))

def verse(lang):
    lines=BOOKS[lang].read_text(encoding='utf-8-sig').splitlines()
    en=lang=='EN'
    end=lines.index('EPILOGUE') if en else next(i for i,s in enumerate(lines) if s.startswith('*** END OF THE PROJECT GUTENBERG'))
    pat=r'RUNE [IVXL]+\.' if en else r' {2,4}[A-ZÄÖÅ][a-zäöå]+ runo'
    heads=[i for i,s in enumerate(lines[:end]) if re.fullmatch(pat,s.rstrip())]
    assert len(heads)==50
    result=[]
    for a,b in zip(heads,heads[1:]+[end]):
        raw=' '.join(lines[a+1+en:b])
        result.append(''.join(x if x.isalpha() else ' ' for x in unicodedata.normalize('NFC',raw).upper()).split())
    return result

def ids(words):
    d={}
    return [d.setdefault(x,len(d)) for x in words]

def ints(x):
    return (c.c_int*len(x))(*x)

class Book:
    def __init__(self,runs):
        self.runs=runs
        self.ends=list(accumulate(map(len,runs)))
        self.n=self.ends[-1]
        self.words=sum(runs,[])
        self.lengths=list(map(len,self.words))
        self.keys=[ids(self.words),ids([''.join(sorted(x)) for x in self.words])]
        self.out=(c.c_int*(54*self.n))()
        self.first=(c.c_int*(18*self.n))()
        self.fn=c.CDLL(str(TMP/'qualify.dylib')).qualify

    def windows(self,shuffle=None):
        order=list(range(self.n))
        if shuffle:
            for a,b in zip([0]+self.ends,self.ends):
                sl=order[a:b]
                shuffle.shuffle(sl)
                order[a:b]=sl
        sizes=[self.lengths[i] for i in order]
        keys=[[col[i] for i in order] for col in self.keys]
        totals=ints([0]*18)
        k=self.fn(self.n,ints(self.ends),len(self.ends),ints(sizes),*map(ints,keys),ints(W),totals,self.out,self.first)
        assert totals[:9]==totals[9:]
        out=[[] for _ in range(18)]
        for t in range(0,k,3):
            cell,i,j=self.out[t:t+3]
            out[cell].append((i,j,self.first[t//3]))
        return totals[:9],sizes,keys,out
