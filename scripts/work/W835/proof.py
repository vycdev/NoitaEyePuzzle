"""A short standalone W835 rejection check. From repo root use python3 -B.
Reads only the public CSV and two public books. No compiler or packages.
"""
from collections import Counter
import csv
import json
from pathlib import Path
import re
import time
import unicodedata

P = 2147483647
L = 22

def moves(cards, state, first, last, count):
    for i in range(last, last-count, -1):
        state = 16807*state % P
        j = first + (2*(i-first)*state+P)//(2*P)
        cards[i], cards[j] = cards[j], cards[i]
    return state

def prefixes(text):
    # Base 32 is injective here at fixed length. Canonicalize by discovery order.
    names = {}
    code = 0
    for ch in text:
        code = 32*code + names.setdefault(ch, len(names))
        yield code

def possible(deck, seed, extra, wire, library, reached):
    visits = 0
    def step(cards, state, labels, code, t):
        nonlocal visits
        if t == len(wire):
            return
        r = cards.index(wire[t])
        if not r:
            return
        name = labels.get(r, (len(labels), None))[0]
        code = 32*code+name
        if code not in library[t]:
            return
        reached[t].add(code)
        cards[0], cards[r] = cards[r], cards[0]
        for end in ([labels[r][1]] if r in labels else [0,1]):
            visits += 1
            assert visits <= 50_000_000
            d = cards.copy()
            first, last = (r,82) if end else (1,r)
            s = moves(d, state, first, last, last-first+extra)
            step(d, s, {**labels, r:(name,end)}, code, t+1)
    step(deck.copy(), seed, {}, 0, 0)
    return visits

def check():
    # Repeated letters, both singleton intervals and a terminal introduction.
    for extra in [0,1]:
        word = 'NO ON NO A'
        key = {'N':(1,0),'O':(82,1),' ':(32,0),'A':(57,1)}
        deck, state, wire = list(range(83)), 234899046, []
        for c in word:
            r,e = key[c]
            wire.append(deck[r])
            deck[r],deck[0] = deck[0],deck[r]
            lo,hi = (r,83) if e else (1,r+1)
            part = deck[lo:hi]
            for j in range(len(part)-1,-1 if extra else 0,-1):
                state = 16807*state % P
                k = round(j*state/P)
                part[j],part[k] = part[k],part[j]
            deck[lo:hi] = part
        library = [{v} for v in prefixes(word)]
        found = [set() for _ in word]
        possible(list(range(83)),234899046,extra,wire,library,found)
        assert found == library

def run(lang, file, rows):
    raw = Path('data/reference_texts/kalevala_'+file+'.txt').read_text(encoding='utf-8')
    chars = 'A-ZÅÄÖ' if lang=='FI' else 'A-Z'
    text = re.sub('[^'+chars+']+', ' ', unicodedata.normalize('NFC',raw).upper()).strip()
    starts = [i for i in range(len(text)-63) if i==0 or text[i-1]==' ']
    library = [set() for _ in range(L)]
    for i in starts:
        for t,code in enumerate(prefixes(text[i:i+L])):
            library[t].add(code)
    out = {}
    for panel in ['east1','east4']:
        union = [set() for _ in range(L)]
        individual = {}
        for tag,num in [('D9',9),('D',82),('D1',83)]:
            for start in [1,3]:
                for extra in [0,1]:
                    d = list(range(83))
                    s = moves(d,234899046,0,82,num)
                    assert d[74:] == [50,80,36,76,63,34,27,77,33]
                    if start==3:
                        i = d.index(5)
                        d[0],d[i] = d[i],d[0]
                    found = [set() for _ in range(L)]
                    paths = possible(d,s,extra,rows[panel][start:start+L],library,found)
                    last = sum(bool(v) for v in found)
                    assert last < L
                    individual[f'{tag}.{start}.{extra}'] = [last,paths]
                    for u,v in zip(union,found):
                        u.update(v)
        hist = Counter()
        for i in starts:
            for t,code in enumerate(prefixes(text[i:i+L])):
                if code not in union[t]:
                    hist[t] += 1
                    break
        assert sum(hist.values())==len(starts)
        print(lang,panel,len(starts),'starts, all rejected by',max(hist)+1,flush=True)
        out[panel] = dict(hist=hist,individual=individual)
    return out

if __name__=='__main__':
    check()
    begin = time.perf_counter()
    rows = {'east1':[], 'east4':[]}
    with open('data/derived/trigrams.csv',newline='') as f:
        for row in csv.DictReader(f):
            if row['message'] in rows:
                a = rows[row['message']]
                assert int(row['index'])==len(a)
                a.append(int(row['digits_base5'],5))
    assert all(v[1:3]==[66,5] for v in rows.values())
    result = {lang:run(lang,file,rows) for lang,file in [('EN','english_pg5186'),('FI','finnish_pg7000')]}
    result['seconds'] = time.perf_counter()-begin
    out = Path('results/work/W835')
    out.mkdir(exist_ok=True,parents=True)
    (out/'proof.json').write_text(json.dumps(result)+'\n')
