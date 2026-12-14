"""Shared public inputs, forward checks and controls for W779. Run at repo root."""
import ast
import ctypes as ct
import json
import random
import sys
import time
from collections import defaultdict, Counter
from itertools import product, permutations
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GEN = ROOT/'generated/work_W779'
OUT = ROOT/'results/work/W779'
for name in ['W709', 'W721', 'W735']:
    sys.path.insert(0, str(HERE.parent/name))
import w709lib as K
import w721lib as M
import w735lib as S

assert __debug__
H = 136
WORDS = K.KEYWORDS
STOPS = dict(S.STOPS)
RULES = dict((frame, (kind, frame)) for kind, frame in M.YRULES)
LIB = ct.CDLL(str(GEN/'held.dylib'))
B8 = np.ctypeslib.ndpointer(np.uint8,flags='C_CONTIGUOUS')
I32 = np.ctypeslib.ndpointer(np.int32,flags='C_CONTIGUOUS')
I = ct.c_int
LIB.check.argtypes = [I,I,I,B8,B8,B8,B8,I,B8,I,I,B8,I32]
LIB.forks.argtypes = [I,I,I,B8,B8,B8,B8,B8,B8]
LIB.forks.restype = None


def rng(label):
    return random.Random(f'779/{label}')


def save(name, value):
    data = json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n'
    assert len(data.encode()) < 2**20
    (OUT/name).write_text(data)


def arr(a):
    return np.ascontiguousarray(a,dtype='u1')


def books():
    return [K.normalize_text((ROOT/'data/reference_texts'/n).read_text(),K.ALPHA[i])
            for i,n in enumerate(['kalevala_english_pg5186.txt','kalevala_finnish_pg7000.txt'])]


def init():
    wires = K.load_wires()
    assert wires==M.load_trigrams(str(ROOT/'data/derived/trigrams.csv'))
    assert all(w[1:3]==[66,5] for w in wires)
    tree=prefix_tree(wires)
    assert Counter(tree.values())=={2:18,5:9,9:3,20:3,24:3}
    for (i,j),n in tree.items():
        assert n==(24 if j<3 else 2 if i<3 else 20 if i>=6 else
                   9 if i==4 and j>=6 else 5)
    assert [len(w) for w in wires]==[99,103,118,102,137,124,119,120,114]
    decks=M.decks()
    assert decks=={k:list(v) for k,v in K.decks().items()}
    ref=json.loads((ROOT/'results/work/W671/deck.json').read_text())
    for i in range(82):
        state=pow(K.G,i+1,K.P)*K.S0%K.P
        assert state==ref['raw_draws'][i]
        assert ref['j'][i]==(2*(82-i)*state+K.P)//(2*K.P)
    return wires,decks


def prefix_tree(wires):
    return {(i,j):next(c-1 for c in range(1,min(len(wires[i]),len(wires[j])))
                       if wires[i][c]!=wires[j][c]) for i in range(9) for j in range(i+1,9)}


def masks():
    out={}
    for name,state in STOPS.items():
        m=S.maps(state,H)
        f=S.shuffles_independent(state,H)
        assert np.array_equal(f,m['W'][0])
        for orient in ('W','I'):
            a,b=map(arr,m[orient])
            assert (np.take_along_axis(a,b,axis=1)==np.arange(82)).all()
            out[name,orient]=(a,b)
    return out


def chart(lang,word,spread):
    alpha=K.ALPHA[lang]
    order=''.join(dict.fromkeys(c for c in word+alpha if c in alpha))
    return {c:82*i//len(order) if spread else i for i,c in enumerate(order)}


def stream(word,n=H):
    return arr([ord(word[i%len(word)])%82 for i in range(n)])


def keybank():
    return arr([stream(w) for w in WORDS]+[np.arange(H)*d%82 for d in range(82)])


def start(frame):
    return M.start_of(*RULES[frame])


def physical(deck,frame,head,ys):
    # Independent forward replay via a fixed slot comparison or a circular queue.
    slot={g:i for i,g in enumerate(deck)}
    top=head[2] if len(head)==3 else deck[0]
    tail=deck[1:]
    if top!=deck[0]:
        tail[slot[top]-1]=deck[0]
    pos=0
    out=list(head)
    for rank in ys:
        y=int(rank)
        if frame.startswith('c'):
            top=deck[y+(slot[top]<=y)]
        else:
            index=(pos+y)%82
            top,tail[index]=tail[index],top
            if frame.endswith('U1'):
                pos=(index+1)%82
        out.append(top)
    return out


def ranks(text,chart,digits,F):
    b=0
    out=[]
    for t,c in enumerate(text):
        out.append(int(F[b,(chart[c]+int(digits[t-b]))%82]))
        if c==' ':
            b=t+1
    return out


def trace(deck,frame,wires):
    # W721 y_sd raises on a first read of the deleted glyph.
    if start(frame)==1 and any(w[1]==deck[0] for w in wires):
        assert all(w[1]==deck[0] for w in wires)
        return None
    rows,fails=M.y_streams(deck,wires,RULES[frame])
    for w,row,bad in zip(wires,rows,fails):
        assert physical(deck,frame,w[:start(frame)],row)==w[:start(frame)+len(row)]
        if bad is not None:
            assert bad==0 and w[1]==deck[0] and start(frame)==1
    return rows if all(x is None for x in fails) else None


def packets(wires,decks,mask):
    for stop in STOPS:
        deck=decks['D9' if stop=='s9' else 'D']
        for frame in RULES:
            rows=trace(deck,frame,wires)
            for o in ('W','I'):
                yield f'{stop}/{frame}/{o}',deck,frame,rows,mask[stop,o]


def support(rows,maps,keys,cap=37,s=-1,truth=None):
    f,inv=maps
    h,m=f.shape
    lens=arr(list(map(len,rows)))
    assert max(map(len,rows))<=h and keys.shape[1]==h and keys.max()<m
    y=arr([list(row)+[0]*(h-len(row)) for row in rows])
    assert y.max()<m
    flags=np.zeros_like(y)
    if s>=0:
        for i,row in enumerate(truth):
            flags[i,:len(row)]=row
    out=np.empty((len(keys),m,2),'i4')
    err=LIB.check(m,h,len(rows),lens,y,f,inv,len(keys),keys,cap,s,flags,out)
    assert err==0,err
    return out


def literal(row,F,inv,X,key):
    # Compare inverse arithmetic and explicit forward translation, including the first fault.
    text=[]
    cbyx={x:c for c,x in X.items()}
    b=0
    for t,y in enumerate(row):
        z=(int(inv[b,y])-int(key[t-b]))%82
        if z not in cbyx:
            break
        c=cbyx[z]
        text.append(c)
        if c==' ':
            b=t+1
    out=''
    for y in row:
        at=out.rfind(' ')+1
        j=len(out)-at
        valid={int(F[at,(v+int(key[j]))%82]):c for c,v in X.items()}
        if y not in valid:
            break
        out+=valid[y]
    assert out==''.join(text)
    return out


def nulls(wires,decks):
    for i in range(8):
        rel=rng(f'relabel/{i}').sample(range(83),83)
        yield f'R{i}',[[w[0]]+[rel[g] for g in w[1:]] for w in wires],decks
    for i in range(8):
        d={k:rng(f'heads/{i}/{k}').sample(b[:74],74)+b[74:] for k,b in decks.items()}
        yield f'H{i}',wires,d
    # W773 imports an unrelated atlas at module scope. Isolate the exact function.
    path=HERE.parent/'W773/w773lib.py'
    fn=next(x for x in ast.parse(path.read_text()).body if isinstance(x,ast.FunctionDef)
            and x.name=='n3_packet')
    ns=dict(SPRE=prefix_tree(wires),EYES=wires,LENS=list(map(len,wires)),defaultdict=defaultdict)
    exec(compile(ast.Module([fn],type_ignores=[]),str(path),'exec'),ns)
    for i in range(99):
        alt=ns['n3_packet'](rng(f'N3/{i}'))
        for a,w in zip(alt,wires):
            a[0]=w[0]
        assert prefix_tree(alt)==ns['SPRE']
        for p,q,n in [(0,1,49),(6,8,31)]:
            assert all((alt[p][t]==alt[q][t])==(wires[p][t]==wires[q][t]) for t in range(1,n+1))
        yield f'N{i}',alt,decks
