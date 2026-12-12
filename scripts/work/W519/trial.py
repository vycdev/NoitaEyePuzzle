"""From repository root, python3 -B scripts/work/W519/trial.py."""
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import sys
import time
import unicodedata
from functools import cache

sys.path.insert(0, 'scripts')
import corpus
from work.W486.trial import inputs
from work.W060.solver import ALPHABET as ABC, LENGTHS

OUT = Path('results/work/W519')
NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
KEYS = dict(L='LABORATORY', B='BASE')
CLOCK = 'ENTERTHELABORATORYENTERTHEBASE'
MENU = [a+x+b+y for a,b in ['LB','BL'] for x,y in itertools.product('DZ', repeat=2)]
MENU += [a+x for a in 'LB' for x in 'DZ']
SIZES = [n-1 for n in LENGTHS]


def read():
    frames, chart, packets, _, _ = inputs()
    assert [x[0].upper()+x[-1] for x in corpus.NAMES]==NAMES and list(map(len, packets))==SIZES
    for name, head, row in zip(corpus.NAMES, frames, packets):
        rows = corpus.load()[name]['rows']
        raw = []
        for u,v in zip(rows[::2],rows[1::2]):
            # Flatten paired rows in physical triangle order.
            digits = []
            for j in range(max(len(u),len(v))):
                if j%3==0:
                    digits += [u[j],u[j+1],v[j]]
                elif j%3==2:
                    digits += [v[j],v[j-1],u[j]]
            raw += [int(''.join(map(str,digits[k:k+3])),5) for k in range(0,len(digits),3)]
        assert raw==head+[chart[x] for x in row]
        assert all(a!=b for a,b in zip(raw[1:],raw[2:]))
    return frames,chart,packets


def book(lang):
    file, first, last = (('english_pg5186',1242,1515) if lang=='EN' else ('finnish_pg7000',98,446))
    lines = Path('data/reference_texts/kalevala_'+file+'.txt').read_text().splitlines()
    s = unicodedata.normalize('NFC',''.join(lines[first-1:last])).upper()
    return [ABC.index(c) for c in s if c.isalpha()]


def undo(row, word, mode):
    n,w = len(row), len(word)
    original = [None]*n
    start = 0
    for t,c in enumerate(sorted(range(w),key=word.__getitem__)):
        length = n//w + (c<n%w)
        chunk = row[start:start+length]
        if mode=='Z' and t%2:
            chunk = chunk[::-1]
        original[c::w] = chunk
        start += length
    assert start==n
    return original


def decode(row, arm):
    for i in reversed(range(0,len(arm),2)):
        row = undo(row,KEYS[arm[i]],arm[i+1])
    return [(v-ABC.index(CLOCK[j%len(CLOCK)]))%83 for j,v in enumerate(row)]


@cache
def route(n,arm):
    # Independent forward composition using fixed original column numbers.
    idx = list(range(n))
    for k,m in zip(arm[::2],arm[1::2]):
        order = [1,5,2,0,3,7,4,8,6,9] if k=='L' else [1,0,3,2]
        w = len(order)
        buckets = [[] for _ in order]
        for j,v in enumerate(idx):
            buckets[j%w].append(v)
        idx = []
        for t,j in enumerate(order):
            if m=='Z' and t&1:
                buckets[j].reverse()
            idx.extend(buckets[j])
    return tuple(idx)


def encode(row,arm):
    shifts = itertools.cycle(ord(c)-65 for c in 'ENTER THE LABORATORY ENTER THE BASE' if c!=' ')
    wire = [(v+next(shifts))%83 for v in row]
    return [wire[j] for j in route(len(row),arm)]


def controls():
    changes = 0
    for arm in MENU:
        for n in range(1,137):
            perm = route(n,arm)
            assert sorted(perm)==list(range(n))
            row = [i%83 for i in range(n)]
            assert decode(encode(row,arm),arm)==row
            inv = list(range(n))
            for k,m in reversed(list(zip(arm[::2],arm[1::2]))):
                inv = undo(inv,KEYS[k],m)
            assert [perm[i] for i in inv]==list(range(n))
        for lang in ['EN','FI']:
            s = book(lang)
            assert len(s)>=sum(SIZES)
            for n in SIZES:
                row,s = s[:n],s[n:]
                c = encode(row,arm)
                assert decode(c,arm)==row
                for j,i in enumerate(route(n,arm)):
                    d = c.copy()
                    d[j] = (d[j]+1)%83
                    expected = row.copy()
                    expected[i] = (expected[i]+1)%83
                    assert decode(d,arm)==expected and encode(expected,arm)==d and d!=c
                    changes += 1
    return changes


def shuffled(packet,marker,i,arm='N'):
    rng = random.Random(int.from_bytes(hashlib.sha256(f'W519|{arm}|{i}'.encode()).digest(),'big'))
    out = []
    for row in packet:
        while True:
            x = row.copy()
            rng.shuffle(x)
            if marker!=x[0] and all(a!=b for a,b in zip(x,x[1:])):
                out.append(x)
                break
    return out


def evaluate(packet,frames,chart):
    table, texts = {},{}
    for arm in MENU:
        scores, lines = [],[]
        for head,c in zip(frames,packet):
            p = decode(c,arm)
            assert [head[0],66]+[chart[j] for j in encode(p,arm)]==head+[chart[j] for j in c]
            line = ''.join(ABC[x] for x in p)
            size = max(map(len,re.findall('[A-ZÅÄÖ ]+',line)),default=0)
            assert size==max((sum(1 for _ in g) for k,g in itertools.groupby(p,lambda v:v<30) if k),default=0)
            scores.append(size)
            lines.append(line)
        table[arm] = scores
        texts[arm] = lines
    high = max(map(max,table.values()))
    ties = [(a,NAMES[i],m.start(),m.group()) for a in MENU for i,l in enumerate(texts[a])
            for m in re.finditer('[A-ZÅÄÖ ]+',l) if len(m.group())==high]
    return high,ties,table,texts


def main():
    start = time.perf_counter()
    changes = controls()
    frames,chart,packet = read()
    marker = chart.index(66)
    score,ties,table,texts = evaluate(packet,frames,chart)
    maxima = []
    best = -1
    for i in range(199):
        null = shuffled(packet,marker,i)
        h,t,b,lines = evaluate(null,frames,chart)
        maxima.append([max(b[a]) for a in MENU])
        if h>best:
            best = h
            top = dict(case=i,ties=t,scores=b,lines={a:lines[a] for a in MENU if max(b[a])==h})
    hits = sum(max(x)>=score for x in maxima)
    result = dict(arms=MENU,frames=frames,marker=marker,changes=changes,score=score,ties=ties,
                  scores=table,hits=hits,p=(1+hits)/200,best=best,top=top,maxima=maxima,texts=texts,
                  seconds=time.perf_counter()-start)
    (OUT/'trial.json').write_text(json.dumps(result,ensure_ascii=False)+'\n')
    print({k:v for k,v in result.items() if k not in ['top','texts','maxima']})
    print(top['case'],top['ties'])


if __name__=='__main__':
    main()
