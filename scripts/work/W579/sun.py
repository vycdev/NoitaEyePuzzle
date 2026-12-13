"""W579 literal Sun Quest schedule. Run with python -B from repository root."""
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import sys
import time
import unicodedata

import numpy as np

sys.path.extend(['scripts/work/W556', 'scripts/work/W060'])
from guide import load, NAMES, L
from solver import ALPHABET as ABC

OUT = Path('results/work/W579')
SEG = ('PAHASILMÄ','FUNGALALTAR','RAINBOWMUSHROOM','TRIPPING','BOOK')
ORDERS = [SEG] + sorted(set(itertools.permutations(SEG)) - {SEG})
T = max(L)-1
C = np.concatenate([np.arange(n-1) for n in L])
START = np.cumsum([0]+[n-1 for n in L[:-1]])
CUT = np.arange(len(C))+1


def rng(arm,i):
    return random.Random(int(hashlib.sha256(f'W579|{arm}|{i}'.encode()).hexdigest(),16))


def books():
    for lang,book in [('EN','english_pg5186'),('FI','finnish_pg7000')]:
        v = Path(f'data/reference_texts/kalevala_{book}.txt').read_text(encoding='utf-8-sig')
        if lang == 'EN':
            parts = re.split(r'(?m)^RUNE [IVXL]+\.[ \t]*$',v.split('\nEPILOGUE\n')[0])[1:]
            parts = [x.lstrip().split('\n',1)[1] for x in parts]
        else:
            parts = re.split(r'(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*$',
                             v.split('\n*** END OF THE PROJECT GUTENBERG')[0])[1:]
        assert len(parts)==50
        yield [bytes(ABC.index(c) for c in unicodedata.normalize('NFC',p).upper()
                     if c in ABC[:29]) for p in parts]


def locations(words):
    pos = list(range(83))
    j = 0
    out = np.empty((2,T,83),dtype=np.uint8)
    for t,ch in zip(range(T),itertools.cycle(''.join(words))):
        out[1,t] = pos
        j = (j+1+ABC.index(ch))%83
        a,b = pos.index(j),pos.index(t%83)
        pos[a],pos[b] = pos[b],pos[a]
        out[0,t] = pos
    return out


def forward(words):
    steps = [ABC.find(c)+1 for w in words for c in w]
    deck = list(range(83))
    seq = [deck.copy()]
    for i,k in enumerate(itertools.accumulate(steps*T)):
        a,b = i%83,k%83
        deck[a],deck[b] = deck[b],deck[a]
        seq.append(deck.copy())
        if len(seq)==T+1:
            break
    return np.array([seq[1:],seq[:-1]],dtype=np.uint8)


def shuffle(rows,arm,i):
    r = rng(arm,i)
    packet = []
    for row in rows:
        while True:
            x = list(row[1:])
            r.shuffle(x)
            if all(a!=b for a,b in zip([row[0]]+x,x)):
                packet.append([row[0]]+x)
                break
    return packet


def payload(rows):
    return np.array([x for row in rows for x in row[1:]],dtype=np.uint8)


def score(dec):
    # Last non-letter position, one-based. Reset just before every payload.
    stop = np.where(dec<30,0,CUT)
    stop[...,START] = np.maximum(stop[...,START],START)
    return (CUT-np.maximum.accumulate(stop,axis=-1)).max(axis=-1)


def trial(rows,arm,inv,detail=False):
    x = payload(rows)
    dec = inv[:,C,x]
    a = score(dec).reshape(-1,2)
    s = int(a[0].max())
    null = np.stack([payload(shuffle(rows,arm,i)) for i in range(199)])
    b = score(inv[:2,C,null]).T
    p = [(1+int((v.max(axis=1)>=s).sum()))/(1+len(v)) for v in (a[1:],b)]
    result = dict(score=s,p=p,pass_both=min(p)<=.025 and max(p)<=.05)
    if detail:
        idx = 2+int(a[1:].argmax())
        j,k = np.unravel_index(b.argmax(),b.shape)
        result.update(orders=a.tolist(),N1=b.tolist(),order_control=idx,
                      wire_control=[int(j),int(k)])
        def render(v):
            return [''.join(ABC[z] for z in v[i:i+n-1]) for i,n in zip(START,L)]
        result['texts'] = [render(v) for v in (dec[0],dec[1],dec[idx],inv[k,C,null[j]])]
    return result


def plant(rows,book,f,i):
    r = rng('plant',i)
    packet = []
    for row in rows:
        v = [row[0]]
        for x in book[r.randrange(len(book)-2*T):]:
            c = int(f[len(v)-1,x])
            if c!=v[-1]:
                v.append(c)
            if len(v)==len(row):
                break
        assert len(v)==len(row)
        packet.append(v)
    return packet


def run():
    start = time.monotonic()
    K = list(books())
    inv = np.concatenate(list(map(locations,ORDERS)))
    enc = np.concatenate(list(map(forward,ORDERS)))
    assert np.all(np.take_along_axis(enc,inv,axis=2)==np.arange(83))
    for book in K:
        for i in range(len(inv)):
            v = np.frombuffer(book[i%50][:T],np.uint8)
            c = enc[i,np.arange(T),v]
            assert np.array_equal(inv[i,np.arange(T),c],v)
            c[i%T] = (int(c[i%T])+1)%83
            assert np.flatnonzero(inv[i,np.arange(T),c]!=v).tolist()==[i%T]
    rows = list(load().values())
    pos,neg = [],[]
    for i in range(24):
        p = plant(rows,K[(i//2)%2][i],enc[i%2],i)
        pos.append(trial(p,f'plant-{i}',inv))
        neg.append(trial(shuffle(rows,'negative',i),f'negative-{i}',inv))
    print([sum(x['pass_both'] for x in group) for group in (pos,neg)])
    eye = trial(rows,'E',inv,True)
    x = payload(rows)
    for i in range(len(inv)):
        d = inv[i,C,x]
        assert np.array_equal(enc[i,C,d],x)
        assert int(score(d))==max(len(z) for y in np.split(d,START[1:])
                                  for z in re.findall('[A-ZÅÄÖ ]*',''.join(ABC[q] for q in y)))
    result = dict(seconds=time.monotonic()-start,alphabet=ABC,head=rows[0][0],
                  orders=[' '.join(w) for w in ORDERS],positive=pos,negative=neg,eye=eye)
    (OUT/'trial.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
    print(result['seconds'],ABC,rows[0][0],eye['score'],eye['p'])
    for txt in eye['texts']:
        print(*txt,sep='\n',end='\n\n')


if __name__=='__main__':
    run()
