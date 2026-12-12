"""From repository root, python3 -B scripts/work/W542/grille.py"""
import csv
import hashlib
import itertools
import json
import random
import re
import sys
import time
import unicodedata
from collections import Counter
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, 'scripts/work/W060')
from solver import ALPHABET, HEAD, LENGTHS

OUT = Path('results/work/W542')
TITLES = dict(A='VÄINÄMÖINEN', B='ILMARINENJALEMMINKÄINEN', C='THEKANTELEOFVÄINÄMÖINEN')
MENU = [''.join(p)+s for p in itertools.permutations('ABC') for s in '+-']
KEY = list(map(ALPHABET.index, 'KALEVALA'))
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
assert len(HEAD) == 30 and len(set(ALPHABET)) == 83


def packet():
    messages = json.loads(Path('data/derived/messages.json').read_text())['messages']
    with open('data/derived/trigrams.csv') as f:
        csv_rows = list(csv.DictReader(f))
    full = []
    for name, size in zip(NAMES, LENGTHS):
        msg = messages[name]
        rows = msg['rows']
        assert rows == [list(map(int, line)) for line in msg['rendered_stream'][:-1].split('5')]
        values = []
        for pair, (a, b) in enumerate(zip(rows[::2], rows[1::2])):
            # Interleave columns into groups of six then read the lower edge first.
            stream = []
            for x, y in itertools.zip_longest(a, b):
                stream.extend([x, y])
            for i in range(0, len(stream), 6):
                g = stream[i:i+6]
                for kind, digs in [('up', [g[0],g[2],g[1]]), ('down',[g[5],g[3],g[4]] if len(g)==6 else [])]:
                    if not any(d is not None for d in digs):
                        continue
                    assert len(digs) == 3 and None not in digs
                    j = len(values)
                    digits = ''.join(map(str,digs))
                    val = int(digits,5)
                    assert msg['trigrams'][j]['digits'] == digs
                    row = csv_rows.pop(0)
                    assert list(row.values()) == [name,str(j),str(pair),kind,digits,str(val)]
                    values.append(val)
        assert len(values)*3 == sum(map(len,rows))
        assert values == msg['values'] and len(values)==size+1 and values[1]==66
        full.append(values)
    chart = sorted({v for row in full for v in row[1:]})
    assert not csv_rows and len(chart)==83
    bodies = [[chart.index(v) for v in row[2:]] for row in full]
    assert all(legal(row,chart.index(66)) for row in bodies)
    return full, chart, bodies


def legal(row, head):
    return all(x!=y for x,y in zip([head]+row,row))


def rotate(i, steps):
    for _ in range(steps % 4):
        i = 6*(i%6)+5-i//6
    return i


BASE = [x for x in range(36) if min(rotate(x,k) for k in range(4))==x]
assert len(BASE)==9


@lru_cache(None)
def path(setting, block, n):
    title = ''.join(TITLES[c] for c in setting[:3])
    sign = 1 if setting[3]=='+' else -1
    direction = 1 if setting[-1]=='+' else -1
    turns = [ALPHABET.index(title[(9*block+j)%len(title)]) for j in range(9)]
    order = []
    for k in range(4):
        holes = sorted(rotate(x,sign*t+direction*k) for x,t in zip(BASE,turns))
        order.extend(x for x in holes if x<n)
    assert sorted(order)==list(range(n))
    return order


@lru_cache(None)
def matrix(setting, block, n):
    # Independent board. Label every location by its pass, scanning unseen orbits.
    grid = [list(range(i,i+6)) for i in range(0,36,6)]
    boards = [grid]
    for _ in range(3):
        last = boards[-1]
        boards.append(list(zip(*last))[::-1] if setting[-1]=='+' else list(zip(*last[::-1])))
    key = itertools.cycle(''.join(map(TITLES.get, setting[:3])))
    for _ in range(block*9):
        next(key)
    passes = {}
    for r,c in itertools.product(range(6),repeat=2):
        if grid[r][c] in passes:
            continue
        ch = next(key)
        t = {'Ä':27,'Ö':28}.get(ch,ord(ch)-65)
        for k,board in enumerate(boards):
            passes[board[r][c]] = (k-t if setting[3]==setting[-1] else k+t)%4
    indices = sorted(range(n),key=passes.get)
    # P[wire,plain] is one exactly at the write position of that character.
    return tuple(bytes(int(i==j) for j in indices) for i in range(n))


def encode(text, setting):
    result = []
    for i in range(0,len(text),36):
        part = text[i:i+36]
        for row in matrix(setting,i//36,len(part)):
            dot = sum(map(int.__mul__,row,part))
            result.append((dot+HEAD.index('KALEVALA'[len(result)%8]))%83)
    return result


def decode(wire, setting):
    x = [(c-KEY[i%8])%83 for i,c in enumerate(wire)]
    return [x[i+j] for i in range(0,len(x),36)
            for j in path(setting,i//36,min(36,len(x)-i))]


def verse():
    for book,start in [('english_pg5186','In primeval times, a maiden'),
                       ('finnish_pg7000','Mieleni minun tekevi')]:
        raw = Path('data/reference_texts/kalevala_'+book+'.txt').read_text()
        sample = unicodedata.normalize('NFC', raw[raw.index(start):]).upper()
        yield [HEAD.index(c) for c in ''.join(filter(str.isalpha,sample))[:3000]]


def checks(head,menu=MENU):
    plants = {}
    for s in menu:
        for b,n in itertools.product(range(4),range(1,37)):
            m = matrix(s,b,n)
            assert all(sum(r)==1 for r in m)
            assert [col.index(1) for col in zip(*m)] == path(s,b,n)
        for k in range(83):
            v = [(i+k)%83 for i in range(144)]
            assert decode(encode(v,s),s)==v
        plants[s] = []
        for sample in verse():
            for i in range(len(sample)-134):
                v = sample[i:i+135]
                w = encode(v,s)
                if legal(w,head):
                    break
            else:
                raise RuntimeError(s)
            plants[s].append(i)
            assert decode(w,s)==v
            for j in range(len(w)):
                damaged = w.copy()
                damaged[j] = (damaged[j]+1)%83
                diff = [(a-b)%83 for a,b in zip(decode(damaged,s),v)]
                assert diff.count(1)==1 and sum(diff)==1 and encode(v,s)!=damaged
    return plants


def score(text):
    longest = current = 0
    for v in text:
        current = current+1 if v<30 else 0
        longest = max(longest,current)
    string = ''.join(ALPHABET[v] for v in text)
    assert longest == max(map(len,re.findall('[A-ZÅÄÖ ]*',string)))
    return longest


def shuffle(bodies, head, case):
    rng = random.Random(int.from_bytes(hashlib.sha256(f'W542|N1|{case}'.encode()).digest(),'big'))
    result = []
    for row in bodies:
        v = row.copy()
        while True:
            rng.shuffle(v)
            if legal(v,head):
                break
        assert sorted(row)==sorted(v)
        result.append(v)
    return result


def display(s,rows):
    print(s)
    for name,row in zip(NAMES,rows):
        print(name[0].upper()+name[-1],''.join(ALPHABET[v] for v in row))


def run():
    t = time.perf_counter()
    full,chart,bodies = packet()
    head = chart.index(66)
    plants = checks(head)
    maxima = []
    best = -1
    actual = {}
    for case in range(200):
        wires = shuffle(bodies,head,case) if case else bodies
        scores = {}
        for s in MENU:
            rows = [decode(w,s) for w in wires]
            for raw,w,row in zip(full,wires,rows):
                frame = [raw[0],chart[head]]
                restored = frame+[chart[x] for x in encode(row,s)]
                assert restored == (raw[:2]+[chart[x] for x in w] if case else raw)
            scores[s] = list(map(score,rows))
            if not case:
                actual[s] = rows
            elif max(scores[s])>best:
                best = max(scores[s])
                strongest = case,s,rows
        maxima.append(max(map(max,scores.values())))
        if not case:
            eye = scores
    assert len({str(x) for x in actual.values()})==12
    a = [(s,max(v)) for s,v in eye.items()]
    result = dict(eye=eye,peaks=a,null=maxima[1:],p=sum(x>=maxima[0] for x in maxima)/200,
                  strongest=strongest[:2],plants_EN_FI=plants,base=BASE,
                  counts=[sum(x<30 for x in row) for row in actual['ABC+']],
                  seconds=time.perf_counter()-t)
    (OUT/'trial.json').write_text(json.dumps(result,indent=2)+'\n')
    print(a,Counter(maxima[1:]),result['p'],result['seconds'])
    for s,rows in actual.items():
        display(s,rows)
    print('N1',strongest[0])
    display(*strongest[1:])


if __name__=='__main__':
    run()
