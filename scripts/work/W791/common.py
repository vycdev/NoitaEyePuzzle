"""Public inputs, physical exchanges, and a second construction by suffix transport."""
import hashlib
import json
from itertools import combinations
from operator import itemgetter
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESULT = ROOT / 'results/work/W791'
TMP = ROOT / 'generated/work_W791'
for mod in ('W709','W766','W767'):
    sys.path.insert(0,str(HERE.parent/mod))
import w709lib as K
import w766lib as F
import w767lib as W

def stream(label):
    return random.Random(int.from_bytes(hashlib.sha256(('791/'+label).encode()).digest(),'big'))

def deal():
    ref = json.loads((ROOT/'results/work/W671/deck.json').read_text())
    d = list(range(83))
    state = 234899046
    log = []
    for t,i in enumerate(range(82,0,-1)):
        state = (state*16807) % 2147483647
        q,rem = divmod(state*i,2147483647)
        j = q + (2*rem > 2147483647)
        assert j == ref['j'][t] and state == ref['raw_draws'][t]
        log.append((i,j))
        d[i],d[j] = d[j],d[i]
        if i == 74:
            assert state == 1465118639 and tuple(d)==K.decks()['D9']
    assert state == 278659395 and K.draw_round(state,1)==(1914101305,0)
    assert d == ref['deck'] == list(K.decks()['D']) == F.replay_deck()
    assert d[74:] == K.C0
    return d,log

D, LOG = deal()
LENS = [98,102,117,101,136,123,118,119,113]

def load_eyes():
    w = K.load_wires()
    assert w == F.load_trigrams(ROOT/'data/derived/trigrams.csv')
    assert all(row[1:3] == [66,5] for row in w)
    assert [row[0] for row in w] == D[74:]
    assert [len(row)-1 for row in w] == LENS
    tree = {}
    for i,j in combinations(range(9),2):
        l = next(k for k,(u,v) in enumerate(zip(w[i][1:],w[j][1:])) if u!=v)
        tree[str(i)+str(j)] = l
        if j<3 or i>=6:
            assert l==(24 if j<3 else 20)
    assert set(tree.values())=={2,5,9,20,24}
    return w,tree

def packets(w):
    for k in range(8):
        p = list(range(83))
        stream(f'glyph{k}').shuffle(p)
        yield f'G{k}',D,[[row[0]]+[p[x] for x in row[1:]] for row in w]
    for k in range(8):
        h = D[:74]
        stream(f'head{k}').shuffle(h)
        yield f'H{k}',h+D[74:],w
    yield 'eye',D,w

def books():
    for lang,num in enumerate(['english_pg5186','finnish_pg7000']):
        path = ROOT/('data/reference_texts/kalevala_'+num+'.txt')
        text,alpha = F.normalise(path,lang)
        assert alpha == K.ALPHA[lang]
        assert ''.join(map(alpha.__getitem__,text)) == K.normalize_text(path.read_text(),alpha)
        yield text,alpha

def swapped(deck,log,omit):
    out = list(deck)
    for i,j in log:
        if i!=omit:
            out[i],out[j] = out[j],out[i]
    return out

def inverse(u):
    v=[0]*len(u)
    for d,s in enumerate(u):
        v[s]=d
    return v

def moves(log):
    """First construction by literal omission. Second by moving both endpoints."""
    n=len(log)+1
    direct=[swapped(range(n),log,k) for k in range(n)]
    pos=[inverse(u) for u in direct]
    full=list(range(n))
    for k in range(n):
        for i,j in reversed(log):
            if full[k] in (i,j):
                full[k] ^= i ^ j
    trans=[None]*n
    trans[0]=full
    ends=[()] * n
    for t,(i,j) in enumerate(log):
        x,y=i,j
        for a,b in log[t+1:]:
            if x in (a,b): x ^= a ^ b
            if y in (a,b): y ^= a ^ b
        ends[i]=() if x==y else (x,y)
        u=full.copy()
        u[x],u[y]=u[y],u[x]
        trans[i]=u
    assert trans==direct
    return pos, trans, ends

def laws(n):
    for a in (1,-1):
        for b in range(n):
            yield a,b,[(r*a+b)%n for r in range(n)]

def bank(order,mark,off,pos):
    slots=[]
    banned=set()
    for r in order:
        to=pos[off[r] if mark[len(slots)] else 0][r]
        if r==to or r in banned or to in slots:
            continue
        slots.append(r)
        banned.add(to)
        if len(slots)==len(mark):
            break
    return slots

def literal_parameters(lang,word,odd):
    alpha=K.ALPHA[lang]
    order=''.join(dict.fromkeys(x for x in word+alpha if x in alpha))
    return order,[bool(i%2) if odd else x in word for i,x in enumerate(order)]

def encode(text,slots,omits,trans,d=D):
    key={'slots':slots,'U':[itemgetter(*trans[k]) for k in omits]}
    return W.encode('NC50',key,text,d,None,None)[0]

def save(name,obj):
    (RESULT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=1)+'\n')
